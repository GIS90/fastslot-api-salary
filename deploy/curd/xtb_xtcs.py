# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe: 
    xtb_xtcs curd
    
base_info:
    __author__ = PyGo
    __time__ = 2026/5/26 22:33
    __version__ = v.1.0.0
    __mail__ = gaoming971366@163.com
    __blog__ = www.pygo2.top
    __project__ = fastslot-api-salary
    __file_name__ = xtb_xtcs.py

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
from sqlalchemy import select, update, delete, insert, asc, desc, or_, and_, func
from sqlalchemy.orm import aliased
from sqlalchemy.orm.attributes import InstrumentedAttribute

from deploy.curd.base_curd import BaseCurd
from deploy.schema.dao.xtb_xtcs import XtbXtcsModel
from deploy.utils.exception import SQLDBHandleException
from deploy.utils.enumeration import CsbEnumKEY
from deploy.schema.dao.csb_enum_value import CsbEnumValueModel


EV1 = aliased(CsbEnumValueModel)
EV2 = aliased(CsbEnumValueModel)


class XtbXtcsCurd(BaseCurd):

    @staticmethod
    async def new_model() -> XtbXtcsModel:
        return XtbXtcsModel()

    @staticmethod
    def _not_deleted():
        return XtbXtcsModel.status != True

    async def _get_model_by_field(
        self,
        db: AsyncSession,
        field: str | InstrumentedAttribute,
        value: Any,
        filter_lock: bool = False
    ) -> Optional[XtbXtcsModel]:
        try:
            if isinstance(field, str):
                if not hasattr(XtbXtcsModel, field):
                    return None
                _field = getattr(XtbXtcsModel, field)
            else:
                _field = field

            stmt = select(XtbXtcsModel).where(
                _field == value,
                self._not_deleted())
            if filter_lock:
                stmt = stmt.where(XtbXtcsModel.lock != True)
            result = await db.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{self.__class__.__name__}*查询One]{e}")

    async def get_by_id(
            self,
            db: AsyncSession,
            _id: int,
            filter_lock: bool = False
    ) -> Optional[XtbXtcsModel]:
        return await self._get_model_by_field(db, XtbXtcsModel.id, _id, filter_lock)

    async def get_by_key(
            self,
            db: AsyncSession,
            key: str,
            filter_lock: bool = False
    ) -> Optional[XtbXtcsModel]:
        return await self._get_model_by_field(db, XtbXtcsModel.key, key, filter_lock)

    async def get_by_md5(
            self,
            db: AsyncSession,
            md5: str,
            filter_lock: bool = False
    ) -> Optional[XtbXtcsModel]:
        return await self._get_model_by_field(db, XtbXtcsModel.md5, md5, filter_lock)

    async def get_by_key_not_md5(
            self,
            db: AsyncSession,
            key: str,
            md5: str,
            filter_lock: bool = False
    ) -> Optional[XtbXtcsModel]:
        try:
            stmt = select(XtbXtcsModel).where(
                XtbXtcsModel.key == key,
                XtbXtcsModel.md5 != md5,
                self._not_deleted())
            if filter_lock:
                stmt = stmt.where(XtbXtcsModel.lock != True)
            result = await db.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{self.__class__.__name__}*查询One]{e}")

    @classmethod
    async def count(cls, db: AsyncSession, class_: str | None = None) -> int:
        try:
            stmt = select(func.count(XtbXtcsModel.id)).where(cls._not_deleted())
            if class_:
                stmt = stmt.where(XtbXtcsModel.class_ == class_)
            result = await db.execute(stmt)
            return result.scalar()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*总数]{e}")

    @classmethod
    async def count_by_md5_list(cls, db: AsyncSession, md5_list: List[str]) -> int:
        try:
            result = await db.execute(
                select(func.count(XtbXtcsModel.id)).where(
                    cls._not_deleted(),
                    XtbXtcsModel.md5.in_(md5_list)
                )
            )
            return result.scalar()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*查询总数]{e}")

    @classmethod
    async def pagination(
        cls, db: AsyncSession, offset: int = 0, limit: int = 15, content: str = None,
        class_: str | None = None, sort_: str | None = None, *args, **kwargs
    ) -> Optional[List]:
        try:
            stmt = select(
                *XtbXtcsModel.__table__.columns,
                EV1.value.label("type__text"),
                EV2.value.label("class__text")
            ).outerjoin(
                EV1,
                XtbXtcsModel.type == EV1.key,
            ).outerjoin(
                EV2,
                XtbXtcsModel.class_ == EV2.key,
            ).where(
                cls._not_deleted(),
                EV1.name == CsbEnumKEY.XTCS_TYPE.value,
                EV2.name == CsbEnumKEY.XTCS_CLASS.value
            )

            if content:
                stmt = stmt.where(
                    or_(
                        XtbXtcsModel.key.like(content),
                        XtbXtcsModel.remark.like(content),
                        XtbXtcsModel.value.like(content)
                    )
                )
            if class_:
                stmt = stmt.where(XtbXtcsModel.class_ == class_)
            if sort_ == "createTime":
                stmt = stmt.order_by(
                    desc(XtbXtcsModel.create_time), asc(XtbXtcsModel.order_id)
                )
            elif sort_ == "updateTime":
                stmt = stmt.order_by(
                    desc(XtbXtcsModel.update_time), desc(XtbXtcsModel.create_time)
                )
            else:
                stmt = stmt.order_by(
                    asc(XtbXtcsModel.order_id), asc(XtbXtcsModel.create_time)
                )
            stmt = stmt.offset(offset).limit(limit)
            result = await db.execute(stmt)
            return result.mappings().all()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*查询All]{e}")

    @classmethod
    async def list_by_keys(
            cls, db: AsyncSession, key_list: List[str], filter_lock: bool = False
    ) -> Optional[List]:
        try:
            stmt = select(XtbXtcsModel).where(
                cls._not_deleted(),
                XtbXtcsModel.key.in_(key_list)
            )
            if filter_lock:
                stmt = stmt.where(XtbXtcsModel.lock != True)
            result = await db.execute(stmt)
            return result.scalars().all()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*查询List]{e}")

    @classmethod
    async def download(
            cls, db: AsyncSession, params: Dict, *args, **kwargs
    ) -> Optional[List]:
        try:
            stmt = select(
                *XtbXtcsModel.__table__.columns,
                EV1.value.label("type__text"),
                EV2.value.label("class__text")
            ).outerjoin(
                EV1,
                XtbXtcsModel.type == EV1.key,
            ).outerjoin(
                EV2,
                XtbXtcsModel.class_ == EV2.key,
            ).where(
                cls._not_deleted(),
                EV1.name == CsbEnumKEY.XTCS_TYPE.value,
                EV2.name == CsbEnumKEY.XTCS_CLASS.value
            )

            if params.get("list"):
                stmt = stmt.where(XtbXtcsModel.md5.in_(params.get("list")))
            stmt = stmt.order_by(asc(XtbXtcsModel.create_time))
            result = await db.execute(stmt)
            return result.scalars().all()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*下载]{e}")

    @classmethod
    async def add(
            cls, db: AsyncSession, model: XtbXtcsModel
    ) -> None:
        try:
            db.add(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*新增]{e}")

    @classmethod
    async def update(
            cls, db: AsyncSession, model: XtbXtcsModel
    ) -> None:
        try:
            await db.merge(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*更新]{e}")

    @classmethod
    async def delete(
            cls, db: AsyncSession, model: XtbXtcsModel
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
            stmt = delete(XtbXtcsModel).where(XtbXtcsModel.md5.in_(md5_list))
            await db.execute(stmt)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*批量删除]{e}")

    @classmethod
    async def batch_soft_delete_update(
            cls, db: AsyncSession, md5_list: List[str], rtx_id: str
    ) -> None:
        try:
            stmt = update(XtbXtcsModel).where(XtbXtcsModel.md5.in_(md5_list)).values(
                status = True,
                delete_rtx = rtx_id,
                delete_time = func.now(),
            )
            await db.execute(stmt)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*批量更新]{e}")
