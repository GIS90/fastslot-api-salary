# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe: 
    curd of table xtb_user_avatar_favorite
    用户头像收藏及头像超市数据操作

base_info:
    __author__ = PyGo
    __time__ = 2026/11/06 10:00
    __version__ = v.1.0.0
    __mail__ = gaoming971366@163.com
    __blog__ = www.pygo.space
    __project__ = fastslot-api-salary
    __file_name__ = xtb_user_avatar.py

usage:
    
design:

reference urls:

python version:
    python3


Enjoy the good life every day！！!
Life is short, I use python.

------------------------------------------------
"""

from typing import Optional, List

from sqlalchemy import and_, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from deploy.schema.dao.xtb_user_avatar import XtbUserAvatarModel
from deploy.schema.dao.xtb_user_avatar_favorite import XtbUserAvatarFavoriteModel
from deploy.utils.exception import SQLDBHandleException


__all__ = ["XtbUserAvatarFavoriteCurd"]


class XtbUserAvatarFavoriteCurd:

    @staticmethod
    async def new_model() -> XtbUserAvatarFavoriteModel:
        return XtbUserAvatarFavoriteModel()

    @staticmethod
    def _avatar_not_deleted():
        return XtbUserAvatarModel.status != True
        
    @staticmethod
    def _avatar_favorite_not_deleted():
        return XtbUserAvatarFavoriteModel.status != True

    async def get_by_user_avatar(
        self, db: AsyncSession, rtx_id: str, avatar_md5: str
    ) -> Optional[XtbUserAvatarFavoriteModel]:
        try:
            stmt = select(XtbUserAvatarFavoriteModel).where(
                XtbUserAvatarFavoriteModel.rtx_id == rtx_id,
                XtbUserAvatarFavoriteModel.avatar_md5 == avatar_md5,
            )
            result = await db.execute(stmt)
            return result.scalar_one_or_none()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{self.__class__.__name__}*查询收藏]{e}")

    @classmethod
    async def market_pagination(
        cls,
        db: AsyncSession,
        rtx_id: str,
        offset: int = 0,
        limit: int = 24,
        type_: str = None,
        favorite_status: int = None,
        sort_: str = None,
        content: str = None,
    ) -> List:
        try:
            join_condition = and_(
                XtbUserAvatarFavoriteModel.avatar_md5 == XtbUserAvatarModel.md5,
                XtbUserAvatarFavoriteModel.rtx_id == rtx_id,
                cls._avatar_favorite_not_deleted(),
            )
            stmt = select(
                XtbUserAvatarModel.md5,
                XtbUserAvatarModel.name,
                XtbUserAvatarModel.url,
                XtbUserAvatarModel.type,
                XtbUserAvatarModel.summary,
                XtbUserAvatarModel.tag,
                XtbUserAvatarModel.count,
                XtbUserAvatarModel.favorite.label("favorite_count"),
                XtbUserAvatarFavoriteModel.id.is_not(None).label("favorite"),
            ).outerjoin(
                XtbUserAvatarFavoriteModel, join_condition
            ).where(
                cls._avatar_not_deleted(),
                XtbUserAvatarModel.lock != True,
            )
            if type_:
                stmt = stmt.where(XtbUserAvatarModel.type == type_)
            if content:
                stmt = stmt.where(or_(
                    XtbUserAvatarModel.name.like(content),
                    XtbUserAvatarModel.tag.like(content),
                    XtbUserAvatarModel.summary.like(content),
                ))
            if favorite_status == 1:
                stmt = stmt.where(XtbUserAvatarFavoriteModel.id.is_not(None))
            elif favorite_status == 0:
                stmt = stmt.where(XtbUserAvatarFavoriteModel.id.is_(None))
            if sort_ == "count":
                order_by = [desc(XtbUserAvatarModel.count), desc(XtbUserAvatarModel.create_time)]
            elif sort_ == "favorite":
                order_by = [desc(XtbUserAvatarModel.favorite), desc(XtbUserAvatarModel.create_time)]
            else:
                order_by = [desc(XtbUserAvatarModel.create_time), desc(XtbUserAvatarModel.id)]
            stmt = stmt.order_by(*order_by).offset(offset).limit(limit)
            result = await db.execute(stmt)
            return result.mappings().all()
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*头像超市列表]{e}")

    @classmethod
    async def market_count(
        cls,
        db: AsyncSession,
        rtx_id: str,
        type_: str = None,
        favorite_status: int = None,
        content: str = None,
    ) -> int:
        try:
            join_condition = and_(
                XtbUserAvatarFavoriteModel.avatar_md5 == XtbUserAvatarModel.md5,
                XtbUserAvatarFavoriteModel.rtx_id == rtx_id,
                cls._avatar_favorite_not_deleted()
            )
            stmt = select(func.count(XtbUserAvatarModel.id)).outerjoin(
                XtbUserAvatarFavoriteModel, join_condition
            ).where(
                cls._avatar_not_deleted(),
                XtbUserAvatarModel.lock != True,
            )
            if type_:
                stmt = stmt.where(XtbUserAvatarModel.type == type_)
            if content:
                stmt = stmt.where(or_(
                    XtbUserAvatarModel.name.like(content),
                    XtbUserAvatarModel.tag.like(content),
                    XtbUserAvatarModel.summary.like(content),
                ))
            if favorite_status == 1:
                stmt = stmt.where(XtbUserAvatarFavoriteModel.id.is_not(None))
            elif favorite_status == 0:
                stmt = stmt.where(XtbUserAvatarFavoriteModel.id.is_(None))
            result = await db.execute(stmt)
            return result.scalar() or 0
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*头像超市总数]{e}")

    @classmethod
    async def add(cls, db: AsyncSession, model: XtbUserAvatarFavoriteModel) -> None:
        try:
            db.add(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*新增收藏]{e}")

    @classmethod
    async def update(cls, db: AsyncSession, model: XtbUserAvatarFavoriteModel) -> None:
        try:
            await db.merge(model)
        except Exception as e:
            raise SQLDBHandleException(detail=f"[{cls.__name__}*更新收藏]{e}")
