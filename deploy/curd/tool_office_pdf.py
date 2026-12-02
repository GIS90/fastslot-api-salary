# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe: 
    tool_office_pdf curd

base_info:
    __author__ = PyGo
    __time__ = 2026/8/8 15:20
    __version__ = v.1.0.0
    __mail__ = gaoming971366@163.com
    __blog__ = www.pygo2.top
    __project__ = fastslot-api-salary
    __file_name__ = tool_office_pdf.py

usage:
    
design:

reference urls:

python version:
    python3


Enjoy the good life every day！！！
Life is short, I use python.

------------------------------------------------
"""
from typing import Optional, List, Any, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, asc, desc, or_, func
from sqlalchemy.sql import Select
from sqlalchemy.orm.attributes import InstrumentedAttribute

from deploy.curd.base_curd import BaseCurd
from deploy.schema.dao.tool_office_pdf import ToolOfficePdfModel
from deploy.utils.exception import SQLDBHandleException


class ToolOfficePdfCurd(BaseCurd):

    @staticmethod
    async def new_model() -> ToolOfficePdfModel:
        return ToolOfficePdfModel()

    @classmethod
    def _base_query(
        cls,
        rtx_id: Optional[str] = None,
        include_deleted: bool = False,
        content: Optional[str] = None,
    ) -> Select:
        stmt = select(ToolOfficePdfModel)
        if not include_deleted:
            stmt = stmt.where(ToolOfficePdfModel.status != 1)
        if rtx_id:
            stmt = stmt.where(ToolOfficePdfModel.create_rtx == rtx_id)
        if content:
            stmt = stmt.where(or_(
                ToolOfficePdfModel.name.like(content),
                ToolOfficePdfModel.store_name.like(content),
                ToolOfficePdfModel.transfer_name.like(content),
            ))
        return stmt

    async def get_by_id(
            self,
            db: AsyncSession,
            _id: int,
            rtx_id: Optional[str] = None,
            include_deleted: bool = False,
    ) -> Optional[ToolOfficePdfModel]:
        try:
            stmt = self._base_query(rtx_id=rtx_id, include_deleted=include_deleted).where(
                ToolOfficePdfModel.id == _id)
            result = await db.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{self.__class__.__name__}*查询One]{e}")

    async def get_by_md5(
            self,
            db: AsyncSession,
            md5: str,
            rtx_id: Optional[str] = None,
            include_deleted: bool = False,
    ) -> Optional[ToolOfficePdfModel]:
        try:
            stmt = self._base_query(rtx_id=rtx_id, include_deleted=include_deleted).where(
                ToolOfficePdfModel.md5 == md5)
            result = await db.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{self.__class__.__name__}*查询One]{e}")

    @classmethod
    async def count(
        cls,
        db: AsyncSession,
        rtx_id: Optional[str] = None,
        content: Optional[str] = None,
    ) -> int:
        try:
            stmt = select(func.count(ToolOfficePdfModel.id)).where(ToolOfficePdfModel.status != 1)
            if rtx_id:
                stmt = stmt.where(ToolOfficePdfModel.create_rtx == rtx_id)
            if content:
                stmt = stmt.where(or_(
                    ToolOfficePdfModel.name.like(content),
                    ToolOfficePdfModel.store_name.like(content),
                    ToolOfficePdfModel.transfer_name.like(content),
                ))
            result = await db.execute(stmt)
            return result.scalar() or 0
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*总数]{e}")

    @classmethod
    async def pagination(
        cls,
        db: AsyncSession,
        offset: int = 0,
        limit: int = 15,
        rtx_id: Optional[str] = None,
        content: Optional[str] = None,
        *args,
        **kwargs,
    ) -> Optional[List]:
        try:
            stmt = cls._base_query(rtx_id=rtx_id, content=content)
            stmt = stmt.order_by(desc(ToolOfficePdfModel.create_time)).offset(offset).limit(limit)
            result = await db.execute(stmt)
            return result.scalars().all()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*查询All]{e}")

    @classmethod
    async def download(
            cls,
            db: AsyncSession,
            params: Dict,
            rtx_id: Optional[str] = None,
            *args,
            **kwargs,
    ) -> Optional[List]:
        try:
            stmt = cls._base_query(rtx_id=rtx_id)
            if params.get("md5_list"):
                stmt = stmt.where(ToolOfficePdfModel.md5.in_(params.get("md5_list")))
            stmt = stmt.order_by(asc(ToolOfficePdfModel.create_time))
            result = await db.execute(stmt)
            return result.scalars().all()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*下载]{e}")

    @classmethod
    async def count_by_md5_list(
        cls,
        db: AsyncSession,
        md5_list: List[str],
        rtx_id: Optional[str] = None,
    ) -> int:
        try:
            stmt = select(func.count(ToolOfficePdfModel.id)).where(
                ToolOfficePdfModel.status != 1,
                ToolOfficePdfModel.md5.in_(md5_list),
            )
            if rtx_id:
                stmt = stmt.where(ToolOfficePdfModel.create_rtx == rtx_id)
            result = await db.execute(stmt)
            return result.scalar() or 0
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*总数]{e}")

    @classmethod
    async def add(
            cls, db: AsyncSession, model: ToolOfficePdfModel
    ) -> None:
        try:
            db.add(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*新增]{e}")

    @classmethod
    async def update(
            cls, db: AsyncSession, model: ToolOfficePdfModel
    ) -> None:
        try:
            await db.merge(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*更新]{e}")

    @classmethod
    async def delete(
            cls, db: AsyncSession, model: ToolOfficePdfModel
    ) -> None:
        try:
            await db.delete(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*删除]{e}")

    @classmethod
    async def batch_delete(
            cls, db: AsyncSession, md5_list: List[str], rtx_id: Optional[str] = None
    ) -> None:
        try:
            stmt = delete(ToolOfficePdfModel).where(ToolOfficePdfModel.md5.in_(md5_list))
            if rtx_id:
                stmt = stmt.where(ToolOfficePdfModel.create_rtx == rtx_id)
            await db.execute(stmt)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*批量删除]{e}")

    @classmethod
    async def batch_soft_delete_update(
            cls, db: AsyncSession, md5_list: List[str], rtx_id: str,
            owner_rtx: Optional[str] = None,
    ) -> None:
        try:
            stmt = update(ToolOfficePdfModel).where(ToolOfficePdfModel.md5.in_(md5_list)).values(
                status=True,
                delete_rtx=rtx_id,
                delete_time=func.now(),
            )
            if owner_rtx:
                stmt = stmt.where(ToolOfficePdfModel.create_rtx == owner_rtx)
            await db.execute(stmt)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*批量更新]{e}")
