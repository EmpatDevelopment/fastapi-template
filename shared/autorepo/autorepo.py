import copy
from typing import (
    Any,
    Callable,
    Generic,
    List,
    Optional,
    Self,
    Tuple,
    Type,
    TypeVar,
)
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import Result as SA_Result
from sqlalchemy import and_, delete, insert, or_, select, update
from sqlalchemy.exc import IntegrityError, NoForeignKeysError, NoResultFound
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase

from shared.enums import PaginationDir
from shared.errors import DataIntegrityError, ExpError, NotFoundError
from shared.schemas import Page
from shared.types import Error, Ok, Result

from .types import FilterableQuery, Query
from .utils import dynamic_load, to_entity_map, to_model_args

S = TypeVar('S', bound=BaseModel)
ID = TypeVar('ID')


class FieldSelector:
    def __getattr__(self, name: str) -> Any:
        return name


col_selector: Any = FieldSelector()


class AutoRepo(Generic[ID]):
    __model__: Type[DeclarativeBase]

    def __init__(self, session: AsyncSession) -> None:
        self.__session = session
        self.__query: Query | None = None
        self.__is_transaction = False

    def begin_transaction(self) -> None:
        self.__is_transaction = True

    async def commit(self) -> Optional[ExpError]:
        self.__is_transaction = False
        await self.__session.commit()
        return None

    async def rollback(self) -> None:
        self.__is_transaction = False
        await self.__session.rollback()

    def set_query(self, query: Query | None) -> Self:
        new = copy.copy(self)
        new.__query = query
        return new

    def get_query(self) -> Query:
        assert self.__query is not None
        return self.__query

    def get(self) -> Self:
        assert self.__query is None
        return self.set_query(select(self.__model__))

    def create(self, *params: BaseModel) -> Self:
        assert self.__query is None
        return self.set_query(
            insert(self.__model__).values([to_model_args(p) for p in params])
        )

    def update(self, params: BaseModel) -> Self:
        assert self.__query is None
        return self.set_query(update(self.__model__).values(to_model_args(params)))

    def delete(self) -> Self:
        assert self.__query is None
        return self.set_query(delete(self.__model__))

    def add_filter(
        self, filter_factory: Callable[[FilterableQuery], FilterableQuery]
    ) -> Self:
        """Deprecated use filter instead"""
        assert self.__query is not None
        return self.set_query(filter_factory(self.__query))  # type: ignore

    def filter(self, where: Any) -> Self:
        return self.add_filter(lambda q: q.where(where))

    def sort(self, args: Any) -> Self:
        return self.add_filter(lambda q: q.order_by(args))

    def limit(self, limit: int) -> Self:
        return self.add_filter(lambda q: q.limit(limit))

    async def get_result(self, query: Query) -> Result[SA_Result[Tuple[Any]], ExpErr]:
        try:
            query_result: SA_Result[Tuple[Any]] = await self.__session.execute(query)  # type: ignore
        except IntegrityError as e:
            return Error(
                DataIntegrityError(
                    message='Invalid data',
                    origin=e,
                )
            )
        except NoForeignKeysError as e:
            return Error(
                DataIntegrityError(
                    message='Invalid data',
                    origin=e,
                )
            )
        except NoResultFound as e:
            return Error(
                NotFoundError(
                    message='No result found',
                    origin=e,
                )
            )

        return Ok(query_result)  # type: ignore

    async def return_mapped_one(self, schema: Type[S]) -> Result[S, ExpError]:
        assert self.__query is not None
        assert self.__query.is_select

        entity_map = to_entity_map(schema)
        query = dynamic_load(self.__query, entity_map, self.__model__)

        res, err = await self.get_result(query)

        if err:
            return err.as_res()

        result = res.unique().scalars().one_or_none()

        if result is None:
            return Error(
                NotFoundError(
                    message='No result found',
                    origin=AssertionError('Result is None'),
                )
            )

        return Ok(schema.model_validate(result))

    async def return_mapped_all(self, schema: Type[S]) -> Result[List[S], ExpError]:
        assert self.__query is not None
        assert self.__query.is_select

        entity_map = to_entity_map(schema)
        query = dynamic_load(self.__query, entity_map, self.__model__)

        res, err = await self.get_result(query)

        if err:
            return err.as_res()

        result = res.unique().scalars().all()

        return Ok([schema.model_validate(r) for r in result])

    async def return_id(self) -> Result[ID, ExpError]:
        assert self.__query is not None

        if self.__query.is_select:
            cte = self.__query.cte('sub_q')  # type: ignore
            query = select(cte.c.id)  # type: ignore
        else:
            query = self.__query.returning(self.__model__.id)  # type: ignore

        res, err = await self.get_result(query)  # type: ignore

        if err:
            return err.as_res()

        result = res.unique().scalars().one_or_none()

        if result is None:
            return Error(
                NotFoundError(
                    message='No result found',
                    origin=AssertionError('Result is None'),
                )
            )

        if not self.__is_transaction and not self.__query.is_select:
            await self.__session.commit()

        return Ok(result)

    async def return_ids(self) -> Result[List[ID], ExpError]:
        assert self.__query is not None

        if self.__query.is_select:
            cte = self.__query.cte('sub_q')  # type: ignore
            query = select(cte.c.id)  # type: ignore
        else:
            query = self.__query.returning(self.__model__.id)  # type: ignore

        res, err = await self.get_result(query)  # type: ignore

        if err:
            return err.as_res()

        result = res.unique().scalars().all()

        if not self.__is_transaction and not self.__query.is_select:
            await self.__session.commit()

        return Ok(list(result))

    async def return_is_exist(self) -> bool:
        assert self.__query is not None
        assert self.__query.is_select
        assert isinstance(self.__query, FilterableQuery)

        res, err = await self.get_result(
            select(self.__query.with_only_columns(self.__model__.id).exists())  # type: ignore
        )

        if err:
            raise err.as_server_side('Error while checking if data exist')

        result = res.unique().scalars().one()

        return result

    async def exec(self) -> Optional[ExpError]:
        assert self.__query is not None
        assert not self.__query.is_select

        res, err = await self.get_result(self.__query)

        if err:
            return err

        if res.rowcount == 0:  # type: ignore
            return NotFoundError(
                message='No result found',
                origin=AssertionError('Result is None'),
            )

        if not self.__is_transaction:
            await self.__session.commit()

        return None

    def filter_by_id(self, id: ID) -> Self:
        assert hasattr(self.__model__, 'id')

        return self.add_filter(lambda q: q.where(self.__model__.id == id))  # type: ignore

    def filter_by_ids(self, ids: List[ID]) -> Self:
        return self.filter(self.__model__.id.in_(ids))  # type: ignore

    def join(self, model: Any, exp: Any) -> Self:
        return self.add_filter(lambda q: q.join(model, exp))

    async def return_page(
        self,
        schema: Type[S],
        field_selector: Callable[[S], Any],
        dir: PaginationDir,
        cursor: Tuple[int | str | UUID, Any] | None = None,
    ) -> Result[Page[S], ExpError]:
        if dir == PaginationDir.NEXT:
            return await self.return_next_page(schema, field_selector, cursor)
        else:
            return await self.return_prev_page(schema, field_selector, cursor)

    async def return_next_page(
        self,
        schema: Type[S],
        field_selector: Callable[[S], Any],
        cursor: Tuple[int | str | UUID, Any] | None = None,
    ) -> Result[Page[S], ExpError]:
        assert self.__query is not None
        assert self.__query.is_select

        col_name: str = field_selector(col_selector)  # type: ignore
        query = self.__query.order_by(
            getattr(self.__model__, col_name).desc()
        ).order_by(self.__model__.id.desc())  # type: ignore

        if cursor is not None:
            id_, value = cursor
            query = query.where(  # type: ignore
                or_(
                    getattr(self.__model__, col_name) < value,
                    and_(
                        getattr(self.__model__, col_name) == value,
                        self.__model__.id < id_,
                    ),  # type: ignore
                )
            )

        entity_map = to_entity_map(schema)
        query = dynamic_load(query, entity_map, self.__model__)  # type: ignore

        res, err = await self.get_result(query)  # type: ignore

        if err:
            return err.as_res()

        result = res.unique().scalars().all()

        if len(result) == 0:
            return Page(  # type: ignore
                items=list(result),
                next=None,
                prev=None,
            ).as_res()

        top_item = result[0]
        bottom_item = result[-1]

        return Page(
            items=[schema.model_validate(r) for r in result],
            next=(bottom_item.id, getattr(bottom_item, col_name)),  # type: ignore
            prev=(top_item.id, getattr(top_item, col_name)),  # type: ignore
        ).as_res()

    async def return_prev_page(
        self,
        schema: Type[S],
        field_selector: Callable[[S], Any],
        cursor: Tuple[int | str | UUID, Any] | None = None,
    ) -> Result[Page[S], ExpError]:
        assert self.__query is not None
        assert self.__query.is_select

        col_name: str = field_selector(field_selector)  # type: ignore

        query = self.__query.order_by(getattr(self.__model__, col_name).asc()).order_by(
            self.__model__.id.asc()
        )  # type: ignore

        if cursor is not None:
            id_, value = cursor
            query = query.where(  # type: ignore
                or_(
                    getattr(self.__model__, col_name) > value,
                    and_(
                        getattr(self.__model__, col_name) == value,
                        self.__model__.id > id_,
                    ),  # type: ignore
                )
            )

        res, err = await self.get_result(query)  # type: ignore

        if err:
            return err.as_res()

        result = res.unique().scalars().all()

        if len(result) == 0:
            return Page(  # type: ignore
                items=list(result),
                next=None,
                prev=None,
            )

        top_item = result[0]
        bottom_item = result[-1]

        return Page(
            items=[schema.model_validate(r) for r in result],
            next=(bottom_item.id, getattr(bottom_item, col_name)),  # type: ignore
            prev=(top_item.id, getattr(top_item, col_name)),  # type: ignore
        )
