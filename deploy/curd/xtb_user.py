# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe:
    xtb_user curd

base_info:
    __author__ = PyGo
    __time__ = 2025/12/9 22:39
    __version__ = v.1.0.0
    __mail__ = gaoming971366@163.com
    __blog__ = www.pygo.space
    __project__ = fastslot-api-salary
    __file_name__ = xtb_user.py

usage:
    
design:

reference urls:

python version:
    python3


Enjoy the good life every day！！!
Life is short, I use python.

------------------------------------------------
"""
from typing import Optional, List, Any, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, insert, asc, or_, desc, and_, func
from sqlalchemy.sql import Select
from sqlalchemy.orm.attributes import InstrumentedAttribute

from deploy.curd.base_curd import BaseCurd
from deploy.schema.dao.xtb_user import XtbUserModel
from deploy.schema.dao.csb_enum_value import CsbEnumValueModel
from deploy.schema.dao.xtb_department import XtbDepartmentModel
from deploy.utils.exception import SQLDBHandleException
from deploy.utils.enumeration import CsbEnumKEY


class XtbUserCurd(BaseCurd):

    @staticmethod
    async def new_model() -> XtbUserModel:
        return XtbUserModel()

    async def _get_model_by_field(
        self,
        db: AsyncSession,
        field: str | InstrumentedAttribute,
        value: Any
    ) -> Optional[XtbUserModel]:
        try:
            if isinstance(field, str):
                if not hasattr(XtbUserModel, field):
                    return None
                _field = getattr(XtbUserModel, field)
            else:
                _field = field

            result = await db.execute(select(XtbUserModel).where(_field == value))
            return result.scalar_one_or_none()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{self.__class__.__name__}*查询One]{e}")

    async def get_by_id(self, db: AsyncSession, _id: int) -> XtbUserModel | None:
        return await self._get_model_by_field(db, XtbUserModel.id, _id)

    async def get_by_rtx_id(self, db: AsyncSession, rtx_id: str) -> XtbUserModel | None:
        return await self._get_model_by_field(db, XtbUserModel.rtx_id, rtx_id)

    async def get_by_md5(self, db: AsyncSession, md5: str) -> XtbUserModel | None:
        return await self._get_model_by_field(db, XtbUserModel.md5, md5)

    async def get_by_name(self, db: AsyncSession, name: str) -> XtbUserModel | None:
        return await self._get_model_by_field(db, XtbUserModel.name, name)

    async def get_by_email(self, db: AsyncSession, email: str) -> XtbUserModel | None:
        return await self._get_model_by_field(db, XtbUserModel.email, email)

    async def get_by_phone(self, db: AsyncSession, phone: str) -> XtbUserModel | None:
        return await self._get_model_by_field(db, XtbUserModel.phone, phone)

    @classmethod
    def _base_query(
        cls,
        content: Optional[str] = None,
    ) -> Select:
        stmt = select(
            *XtbUserModel.__table__.columns,
            CsbEnumValueModel.value.label("sex__text"),
            XtbDepartmentModel.name.label("department__text")
        ).outerjoin(
            CsbEnumValueModel,
            and_(
                XtbUserModel.sex == CsbEnumValueModel.key,
                CsbEnumValueModel.name == CsbEnumKEY.SEX_TYPE.value
            )
        ).outerjoin(
            XtbDepartmentModel,
            XtbUserModel.department == XtbDepartmentModel.md5
        )
        if content:
            stmt = stmt.where(
                or_(
                    XtbUserModel.rtx_id.like(content),
                    XtbUserModel.name.like(content),
                    XtbUserModel.phone.like(content),
                    XtbUserModel.email.like(content),
                    XtbUserModel.introduction.like(content)
                )
            )
        return stmt

    @classmethod
    async def count(cls, db: AsyncSession) -> int:
        try:
            result = await db.execute(
                select(func.count(XtbUserModel.id))
            )
            return result.scalar()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*总数]{e}")

    @classmethod
    async def pagination(
        cls, db: AsyncSession, offset: int = 0, limit: int = 15, content: str = None, *args, **kwargs
    ) -> Optional[List]:
        try:
            stmt = cls._base_query(content=content)
            stmt = stmt.order_by(desc(XtbUserModel.create_time)).offset(offset).limit(limit)
            result = await db.execute(stmt)
            return result.mappings().all()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*查询All]{e}")

    @classmethod
    async def profile(
        cls, db: AsyncSession, rtx_id: str
    ) -> Optional[Any]:
        try:
            stmt = select(
                *XtbUserModel.__table__.columns,
                XtbDepartmentModel.dept_path.label("department__text")
            ).outerjoin(
                XtbDepartmentModel,
                XtbUserModel.department == XtbDepartmentModel.md5
            ).where(XtbUserModel.rtx_id == rtx_id)
            result = await db.execute(stmt)
            return result.first()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*查询All]{e}")

    @classmethod
    async def download(
        cls, db: AsyncSession, params: Dict, *args, **kwargs
    ) -> Optional[List]:
        try:
            stmt = cls._base_query()
            stmt = stmt.where(CsbEnumValueModel.name == CsbEnumKEY.SEX_TYPE.value)
            if params.get("list"):
                stmt = stmt.where(XtbUserModel.md5.in_(params.get("list")))
            stmt = stmt.order_by(asc(XtbUserModel.create_time))
            result = await db.execute(stmt)
            return result.mappings().all()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*下载]{e}")

    @classmethod
    async def option(
        cls, db: AsyncSession, status: bool = False
    ) -> Optional[List]:
        try:
            stmt = select(XtbUserModel)
            if status:
                stmt = stmt.where(XtbUserModel.status != status)
            stmt = stmt.order_by(asc(XtbUserModel.create_time))
            result = await db.execute(stmt)
            return result.scalars().all()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*下载]{e}")

    @classmethod
    async def get_rtx_by_md5_list(
        cls, db: AsyncSession, md5_list: List
    ) -> Optional[List]:
        try:
            stmt = select(XtbUserModel.rtx_id).where(XtbUserModel.md5.in_(md5_list))
            result = await db.execute(stmt)
            return result.scalars().all()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*查询]{e}")

    @classmethod
    async def add(
            cls, db: AsyncSession, model: XtbUserModel
    ) -> None:
        try:
            db.add(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*新增]{e}")

    @classmethod
    async def update(
            cls, db: AsyncSession, model: XtbUserModel
    ) -> None:
        try:
            await db.merge(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*更新]{e}")

    @classmethod
    async def delete(
            cls, db: AsyncSession, model: XtbUserModel
    ) -> None:
        try:
            await db.delete(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*删除]{e}")

    @classmethod
    async def batch_delete(
            cls, db: AsyncSession, md5_list: List[str]
    ) -> None:
        try:
            stmt = delete(XtbUserModel).where(XtbUserModel.md5.in_(md5_list))
            await db.execute(stmt)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*批量删除]{e}")

    @classmethod
    async def batch_soft_delete_update(
            cls, db: AsyncSession, md5_list: List[str], rtx_id: str
    ) -> None:
        try:
            stmt = update(XtbUserModel).where(XtbUserModel.md5.in_(md5_list)).values(
                status = True,
                delete_rtx = rtx_id,
                delete_time = func.now(),
            )
            await db.execute(stmt)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*批量更新]{e}")
