from typing import (
    Any,
    Callable,
    Dict,
    List,
    Tuple,
    Type,
    TypeVar,
    TypeVarTuple,
)

from pydantic import BaseModel
from sqlalchemy import Select, Update
from sqlalchemy.orm import DeclarativeBase, joinedload, load_only, mapperlib

from .types import IDelete, ISelect, IUpdate

T = TypeVarTuple('T')
Q = TypeVar('Q', bound=Select[Any] | Update[Any])
M = TypeVar('M')


def create_col_filter(where: Any) -> Any:
    def callback(q: ISelect | IUpdate | IDelete) -> ISelect | IUpdate | IDelete:
        return q.where(where)

    return callback


def create_factory_filter(
    callback: Callable[[ISelect], ISelect],
) -> Any:
    return callback


def apply_filters(query: Q, filters: List[Any]) -> Q:
    for f in filters:
        query = f(query)
    return query


def load_relations_with_schema(
    query: Q, schema: Type[BaseModel], model: Type[DeclarativeBase]
) -> Q:
    entity_map = __to_entity_map(schema)
    return dynamic_load(query, entity_map, model)  # type: ignore


def __to_entity_map(entity: Type[BaseModel]) -> Dict[str, Any]:
    """Gets entity type, and transfer them to map of fields and relations

    Args:
        entity (Type[Any]): _description_

    Returns:
        Dict[str, Any]: _description_
    """
    entity_schema = entity.model_json_schema()
    return __pydantic_parse_entity(entity_schema, entity_schema)


def __pydantic_parse_entity(
    global_schema: Dict[str, Any], local_schema: Dict[str, Any]
) -> Dict[str, Any]:
    """Entity mapper for pydantic

    Args:
        global_schema (Dict[str, Any]): reference to global schema (immutable)
        local_schema (Dict[str, Any]): reference to local schema, scoped for each sub entity

    Raises:
        ValueError: No properties found in schema

    Returns:
        Dict[str, Any]: Map of fields in domain schema and their names in data layer
    """
    local_map: Dict[str, Any] = {}
    props: Dict[str, Any] | None = local_schema.get('properties')

    if props is None:
        raise ValueError('No properties found in schema')

    for key, body in props.items():
        ref_one = body.get('$ref')
        ref_many = body.get('items', {}).get('$ref')

        if ref_one:
            global_key = ref_one.split('/')[-1]
            loc_schema = global_schema['$defs'][global_key]

            if loc_schema.get('enum') is not None:
                local_map[key] = None
                continue

            local_map[key] = {
                '$rel': __pydantic_parse_entity(global_schema, loc_schema),
            }
            continue

        if ref_many:
            global_key = ref_many.split('/')[-1]

            loc_schema = global_schema['$defs'][global_key]

            if loc_schema.get('enum') is not None:
                local_map[key] = None
                continue

            local_map[key] = {
                '$rel': __pydantic_parse_entity(global_schema, loc_schema),
            }
            continue

        local_map[key] = None

    return local_map


def __get_prop_by_name(model: Type[DeclarativeBase], ref_name: str) -> Any:
    """Get model property by its name

    Args:
        model (Type[DeclarativeBase]): Model from data layer
        ref_name (str): Name of property

    Returns:
        MapperProperty[Any]: Property of model by name

    Example:
    class UserModel(DeclarativeBase):
        __tablename__ = "example_app"
        id = Column(Integer, primary_key=True)
        email = Column(String, unique=True)

        spots = relationship("SpotModel", back_populates="user")

    prop = get_prop_by_name(UserModel, "spots") # UserModel.spots
    """
    return mapperlib.inspection.inspect(model).get_property(ref_name)


def __get_model_by_ref_name(
    model: Type[DeclarativeBase], ref_name: str
) -> Type[DeclarativeBase]:
    """Get model by its property name from another model

    Args:
        model (Type[DeclarativeBase]): Root model
        ref_name (str): Model property name

    Returns:
        Type[DeclarativeBase]: Model class

    Example:
    class UserModel(DeclarativeBase):
        __tablename__ = "example_app"
        id = Column(Integer, primary_key=True)
        email = Column(String, unique=True)

        spots = relationship("SpotModel", back_populates="user")

    model = get_model_by_ref_name(UserModel, "spots") # SpotModel
    """
    return mapperlib.inspection.inspect(model).get_property(ref_name).mapper.class_


def dynamic_load(query: Any, entity_map: Dict[str, Any], model: Any) -> Select[Any]:
    cols: List[str] = []
    rels: List[Tuple[str, Dict[str, Any]]] = []

    for key, value in entity_map.items():
        if value is None:
            cols.append(key)
            continue

        rels.append((key, value))

    props: Any = []
    for col in cols:
        if hasattr(model, col):
            props.append(getattr(model, col))

    query = query.options(load_only(*props))  # type: ignore

    for name, body in rels:
        prop = __get_prop_by_name(model, name)
        sub_model = __get_model_by_ref_name(model, name)
        sub_load = dynamic_load(joinedload(prop), body['$rel'], model=sub_model)  # type: ignore

        query = query.options(sub_load)  # type: ignore

    return query  # type: ignore
