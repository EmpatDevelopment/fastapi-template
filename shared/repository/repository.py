from typing import Any, List, Optional, Tuple, TypeVar, TypeVarTuple

from sqlalchemy import Select, Exists
from sqlalchemy import Result as SaResult
from sqlalchemy.exc import IntegrityError, NoResultFound, NoForeignKeysError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.dml import ReturningInsert, ReturningUpdate

from shared.errors import (
    ExpError,
    NotFoundError,
    DataIntegrityError,
)
from shared.types import Ok, Result

T = TypeVarTuple('T')
Q = TypeVar('Q', bound=Select[Any])
M = TypeVar('M')
F = TypeVar('F')

class Repository:
    def __init__(self, session: AsyncSession) -> None:
        self.__session = session
        self.is_transaction = False

    def begin_transaction(self):
        self.is_transaction = True

    async def commit(self) -> Optional[ExpError]:
        await self.__session.commit()
        return None

    async def rollback(self) -> Optional[ExpError]:
        await self.__session.rollback()
        return None

    async def _get_scalar_one(
        self,
        query: Select[Tuple[M]] | ReturningInsert[Tuple[M]] | ReturningUpdate[Tuple[M]],
    ) -> Result[M, ExpError]:
        res, err = await self._get_result(query)

        if err:
            return err.as_result()

        result = res.scalars().unique().one_or_none()

        if result is None:
            return NotFoundError(
                AssertionError('No result found'),
                message='No result found',
            ).as_result()

        return Ok(result)

    async def _get_scalar_all(self, query: Select[Tuple[M]]) -> Result[List[M], ExpError]:
        res, err = await self._get_result(query)

        if err:
            return err.as_result()

        result = res.scalars().unique().all()

        return Ok(list(result))

    async def _get_row_one(self, query: Select[Tuple[*T]]) -> Result[Tuple[*T], ExpError]:
        res, err = await self._get_result(query)

        if err:
            return err.as_res()

        result = res.one_or_none()

        if not result:
            return NotFoundError(
                AssertionError('No result found'),
                message='No result found',
            ).as_result()

        return Ok(result.tuple())  # type: ignore

    async def _get_row_all(
        self, query: Select[Tuple[*T]]
    ) -> Result[List[Tuple[*T]], ExpError]:
        res, err = await self._get_result(query)

        if err:
            return err.as_result()

        result = res.all()

        return Ok([r.tuple() for r in result])  # type: ignore

    async def _get_exists(self, query: Exists) -> bool:
        res, err = await self._get_result(query)

        if err:
            return False

        return res.scalar()  # type: ignore

    async def exec(self, q: Any) -> Optional[ExpError]:
        res, err = await self._get_result(q)

        if err:
            return err

        if res.rowcount == 0:  # type: ignore
            return NotFoundError(
                message='No result found',
                origin=AssertionError('Result is None'),
            )

        if not self.is_transaction:
            await self.__session.commit()

        return None

    async def _get_result(self, query: Any) -> Result[SaResult[Tuple[Any]], ExpError]:
        try:
            query_result: SA_Result[Tuple[Any]] = await self.__session.execute(query)  # type: ignore
        except IntegrityError as e:
            return DataIntegrityError(
                message='Invalid data',
                origin=e,
            ).as_result()
        except NoForeignKeysError as e:
            return NotFoundError(
                message='Invalid data',
                origin=e,
            ).as_result()
        except NoResultFound as e:
            return NotFoundError(
                message='No result found',
                origin=e,
            ).as_result()

        if not self.is_transaction and not query.is_select:
            err = await self.commit()

            if err:
                return err.as_result()

        return Ok(query_result)  # type: ignore

    def filter_if(self, exp: bool, *filters: Any) -> Any:
        def _(q: Any):
            for f in filters:
                q = f(q)
            return q

        if exp:
            return _

        return lambda q: q  # type: ignore
