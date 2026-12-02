# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe:
    salary_qywx_message curd

base_info:
    __author__ = PyGo
    __time__ = 2026/11/19 10:00
    __version__ = v.1.0.0
    __project__ = fastslot-api-salary
    __file_name__ = salary_qywx_message.py

python version:
    python3

------------------------------------------------
"""
from typing import Optional, List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, and_, desc, func
from sqlalchemy.sql import Select

from deploy.curd.base_curd import BaseCurd
from deploy.schema.dao.salary_qywx import SalaryQywxMessageModel
from deploy.utils.exception import SQLDBHandleException


class SalaryQywxMessageCurd(BaseCurd):

    @staticmethod
    async def new_model() -> SalaryQywxMessageModel:
        return SalaryQywxMessageModel()

    @staticmethod
    def _not_deleted():
        return SalaryQywxMessageModel.status != True

    @classmethod
    def _base_query(
        cls,
        rtx_id: Optional[str] = None,
        md5_list: Optional[List] = None,
    ) -> Select:
        stmt = select(SalaryQywxMessageModel).where(cls._not_deleted())
        if rtx_id:
            stmt = stmt.where(SalaryQywxMessageModel.create_rtx == rtx_id)
        if md5_list:
            stmt = stmt.where(SalaryQywxMessageModel.md5.in_(md5_list))
        return stmt

    @classmethod
    async def get_by_md5(
            cls, db: AsyncSession, md5: str, rtx_id: Optional[str] = None
    ) -> Optional[SalaryQywxMessageModel]:
        try:
            stmt = select(SalaryQywxMessageModel).where(SalaryQywxMessageModel.md5 == md5)
            if rtx_id:
                stmt = stmt.where(SalaryQywxMessageModel.create_rtx == rtx_id)
            result = await db.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*查询One]{e}")

    @classmethod
    async def count(cls, db: AsyncSession, rtx_id: Optional[str] = None) -> int:
        try:
            stmt = select(func.count(SalaryQywxMessageModel.id)).where(
                cls._not_deleted()
            )
            if rtx_id:
                stmt = stmt.where(SalaryQywxMessageModel.create_rtx == rtx_id)
            result = await db.execute(stmt)
            return result.scalar()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*总数]{e}")

    @classmethod
    async def pagination(
            cls, db: AsyncSession, offset: int = 0, limit: int = 15,
            rtx_id: Optional[str] = None, *args, **kwargs
    ) -> Optional[List[SalaryQywxMessageModel]]:
        try:
            stmt = cls._base_query(rtx_id=rtx_id)
            stmt = stmt.order_by(desc(SalaryQywxMessageModel.create_time)).offset(offset).limit(limit)
            result = await db.execute(stmt)
            return result.scalars().all()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*查询All]{e}")

    @classmethod
    async def download(
            cls, db: AsyncSession, params: Dict, *args, rtx_id: Optional[str] = None, **kwargs
    ) -> Optional[List]:
        return await cls.list_all(
            db=db, md5_list=(params or {}).get("list"), rtx_id=rtx_id)

    @classmethod
    async def list_all(
            cls, db: AsyncSession, md5_list: Optional[List] = None, rtx_id: Optional[str] = None
    ) -> Optional[List[SalaryQywxMessageModel]]:
        try:
            stmt = cls._base_query(rtx_id=rtx_id, md5_list=md5_list)
            stmt = stmt.order_by(desc(SalaryQywxMessageModel.create_time))
            result = await db.execute(stmt)
            return result.scalars().all()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*查询All]{e}")

    @classmethod
    async def add(cls, db: AsyncSession, model: SalaryQywxMessageModel) -> None:
        try:
            db.add(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*新增]{e}")

    @classmethod
    async def update(cls, db: AsyncSession, model: SalaryQywxMessageModel) -> None:
        try:
            await db.merge(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*更新]{e}")

    @classmethod
    async def delete(cls, db: AsyncSession, model: SalaryQywxMessageModel) -> None:
        try:
            await db.delete(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*删除]{e}")

    @classmethod
    async def batch_soft_delete(cls, db: AsyncSession, md5_list: List[str], rtx_id: str) -> None:
        try:
            stmt = update(SalaryQywxMessageModel).where(
                and_(
                    SalaryQywxMessageModel.md5.in_(md5_list),
                    cls._not_deleted()
                )
            ).values(status=True, delete_rtx=rtx_id, delete_time=func.now())
            await db.execute(stmt)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*批量更新]{e}")
