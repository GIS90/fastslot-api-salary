# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe:
    salary_email_robot curd

base_info:
    __author__ = PyGo
    __time__ = 2026/11/18 10:00
    __version__ = v.1.0.0
    __mail__ = gaoming971366@163.com
    __blog__ = www.pygo.space
    __project__ = fastslot-api-salary
    __file_name__ = salary_email_robot.py

usage:
    
design:

reference urls:

python version:
    python3


Enjoy the good life every day！！!
Life is short, I use python.

------------------------------------------------
"""
from typing import Optional, List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, asc, and_, func
from sqlalchemy.sql import Select

from deploy.curd.base_curd import BaseCurd
from deploy.schema.dao.salary_email import SalaryEmailRobotModel
from deploy.utils.exception import SQLDBHandleException


class SalaryEmailRobotCurd(BaseCurd):

    @staticmethod
    async def new_model() -> SalaryEmailRobotModel:
        return SalaryEmailRobotModel()
    
    @staticmethod
    def _not_deleted():
        return SalaryEmailRobotModel.status != True

    @classmethod
    def _base_query(
        cls,
        rtx_id: Optional[str] = None,
        md5_list: Optional[List] = None,
    ) -> Select:
        stmt = select(SalaryEmailRobotModel).where(cls._not_deleted())
        if rtx_id:
            stmt = stmt.where(SalaryEmailRobotModel.create_rtx == rtx_id)
        if md5_list:
            stmt = stmt.where(SalaryEmailRobotModel.md5.in_(md5_list))
        return stmt

    @classmethod
    async def get_by_md5(
            cls, db: AsyncSession, md5: str, rtx_id: Optional[str] = None
    ) -> Optional[SalaryEmailRobotModel]:
        try:
            stmt = select(SalaryEmailRobotModel).where(SalaryEmailRobotModel.md5 == md5)
            if rtx_id:
                stmt = stmt.where(SalaryEmailRobotModel.create_rtx == rtx_id)
            result = await db.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*查询One]{e}")

    @classmethod
    async def get_by_key_secret(
            cls, db: AsyncSession, key: str, secret: str, rtx_id: str, agent_id: str = ""
    ) -> Optional[SalaryEmailRobotModel]:
        try:
            conditions = [
                SalaryEmailRobotModel.key == key,
                SalaryEmailRobotModel.secret == secret,
                SalaryEmailRobotModel.create_rtx == rtx_id,
                cls._not_deleted()
            ]
            if agent_id:
                conditions.append(SalaryEmailRobotModel.agent_id == agent_id)
            stmt = select(SalaryEmailRobotModel).where(and_(*conditions))
            result = await db.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*查询One]{e}")

    @classmethod
    async def count(cls, db: AsyncSession, rtx_id: Optional[str] = None) -> int:
        try:
            stmt = select(func.count(SalaryEmailRobotModel.id)).where(
                cls._not_deleted()
            )
            if rtx_id:
                stmt = stmt.where(SalaryEmailRobotModel.create_rtx == rtx_id)
            result = await db.execute(stmt)
            return result.scalar()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*总数]{e}")

    @classmethod
    async def pagination(
            cls, db: AsyncSession, offset: int = 0, limit: int = 15,
            *args, rtx_id: Optional[str] = None, **kwargs
    ) -> Optional[List[SalaryEmailRobotModel]]:
        try:
            stmt = cls._base_query(rtx_id=rtx_id)
            stmt = stmt.order_by(asc(SalaryEmailRobotModel.create_time)).offset(offset).limit(limit)
            result = await db.execute(stmt)
            return result.scalars().all()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*查询All]{e}")

    @classmethod
    async def download(
            cls, db: AsyncSession, params: Dict, *args, rtx_id: Optional[str] = None, **kwargs
    ) -> Optional[List]:
        return await cls.option(db=db, rtx_id=rtx_id)

    @classmethod
    async def option(
            cls, db: AsyncSession, rtx_id: Optional[str] = None
    ) -> Optional[List[SalaryEmailRobotModel]]:
        try:
            stmt = cls._base_query(rtx_id=rtx_id)
            stmt = stmt.order_by(asc(SalaryEmailRobotModel.create_time))
            result = await db.execute(stmt)
            return result.scalars().all()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*查询All]{e}")

    @classmethod
    async def clear_select(cls, db: AsyncSession, rtx_id: str) -> None:
        try:
            stmt = update(SalaryEmailRobotModel).where(
                and_(
                    SalaryEmailRobotModel.select.is_(True),
                    SalaryEmailRobotModel.create_rtx == rtx_id,
                )
            ).values(select=False)
            await db.execute(stmt)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*批量更新]{e}")

    @classmethod
    async def add(cls, db: AsyncSession, model: SalaryEmailRobotModel) -> None:
        try:
            db.add(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*新增]{e}")

    @classmethod
    async def update(cls, db: AsyncSession, model: SalaryEmailRobotModel) -> None:
        try:
            await db.merge(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*更新]{e}")

    @classmethod
    async def delete(cls, db: AsyncSession, model: SalaryEmailRobotModel) -> None:
        try:
            await db.delete(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*删除]{e}")

    @classmethod
    async def batch_soft_delete(cls, db: AsyncSession, md5_list: List[str], rtx_id: str) -> None:
        try:
            stmt = update(SalaryEmailRobotModel).where(
                and_(
                    SalaryEmailRobotModel.md5.in_(md5_list),
                    cls._not_deleted()
                )
            ).values(status=True, delete_rtx=rtx_id, delete_time=func.now())
            await db.execute(stmt)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*批量更新]{e}")
