# -*- coding: utf-8 -*-
"""
钉钉消息模板配置 curd
"""
from typing import Optional, List, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from deploy.curd.base_curd import BaseCurd
from deploy.schema.dao.salary_dtalk import SalaryDtalkTemplateModel
from deploy.utils.exception import SQLDBHandleException


class SalaryDtalkTemplateCurd(BaseCurd):

    @staticmethod
    async def new_model() -> SalaryDtalkTemplateModel:
        return SalaryDtalkTemplateModel()

    @staticmethod
    def _not_deleted():
        return SalaryDtalkTemplateModel.status != True

    @classmethod
    async def one(cls, db: AsyncSession, rtx_id: str) -> Optional[SalaryDtalkTemplateModel]:
        try:
            stmt = select(SalaryDtalkTemplateModel).where(
                cls._not_deleted(),
                SalaryDtalkTemplateModel.create_rtx == rtx_id
            ).order_by(SalaryDtalkTemplateModel.id.asc()).limit(1)
            result = await db.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*查询One]{e}")

    @classmethod
    async def add(cls, db: AsyncSession, model: SalaryDtalkTemplateModel) -> None:
        try:
            db.add(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*新增]{e}")

    @classmethod
    async def update(cls, db: AsyncSession, model: SalaryDtalkTemplateModel) -> None:
        try:
            await db.merge(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*更新]{e}")

    @classmethod
    async def count(cls, db: AsyncSession) -> int:
        ...

    @classmethod
    async def pagination(
        cls, db: AsyncSession, offset: int = 0, limit: int = 15
    ) -> Optional[List]:
        ...

    @classmethod
    async def download(
        cls, db: AsyncSession, params: dict
    ) -> Optional[List]:
        ...

    @classmethod
    async def delete(
            cls, db: AsyncSession, model: Any
    ) -> None:
        ...
