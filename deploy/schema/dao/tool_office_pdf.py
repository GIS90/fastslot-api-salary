# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe: 
    model class              DB table               ZH DB table
    ------------------------------------------------------------------------
    ToolOfficePdfModel       tool_office_pdf        工具表-PDF转WORD

base_info:
    __author__ = PyGo
    __time__ = 2026/8/8 11:37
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


Enjoy the good life every day！！!
Life is short, I use python.

------------------------------------------------
"""
from typing import Optional
from datetime import datetime
from sqlalchemy import (
    String,
    Integer,
    BigInteger,
    Boolean,
    DateTime,
    Text
)
from sqlalchemy.orm import Mapped, mapped_column
from deploy.schema._dao_base_model import baseModel
from .common_field import IDField, Md5Field, CUDField, StatusField


__all__ = ["ToolOfficePdfModel"]


class ToolOfficePdfModel(baseModel, IDField, Md5Field, CUDField, StatusField):
    __tablename__ = 'tool_office_pdf'
    __table_args__ = ({'comment': '工具表-PDF转WORD'})

    name: Mapped[str] = mapped_column(name="name", type_=String(100), comment="文件名称")
    store_name: Mapped[str] = mapped_column(name="store_name", type_=String(100), comment="文件存储名称")
    transfer_name: Mapped[str] = mapped_column(name="transfer_name", type_=String(100), comment="文件转换store存储名称")
    transfer: Mapped[str] = mapped_column(name="transfer", type_=String(20), default="pending", comment="转换状态：configuring/pending/processing/succeeded/failed")
    transfer_time: Mapped[Optional[datetime]] = mapped_column(name="transfer_time", type_=DateTime(), comment="转换时间")
    file_local_url: Mapped[Optional[str]] = mapped_column(name="file_local_url", type_=String(150), comment="文件存储本地路径")
    file_store_url: Mapped[Optional[str]] = mapped_column(name="file_store_url", type_=String(150), comment="原始文件store对象存储资源路径（相对路径）")
    file_transfer_url: Mapped[Optional[str]] = mapped_column(name="file_transfer_url", type_=String(150), comment="转换文件store对象存储资源路径（相对路径）")
    mode: Mapped[bool] = mapped_column(name="mode", type_=Boolean(), default=True, comment="转换模式：True页码，False指定页码")
    start: Mapped[int] = mapped_column(name="start", type_=Integer, comment="转换开始页")
    end: Mapped[int] = mapped_column(name="end", type_=Integer, comment="转换结束页")
    pages: Mapped[str] = mapped_column(name="pages", type_=String(120), comment="指定的转换页码，用英文,分割")
    progress: Mapped[int] = mapped_column(name="progress", type_=Integer, default=0, comment="转换进度百分比")
    error_code: Mapped[Optional[str]] = mapped_column(name="error_code", type_=String(50), comment="转换失败错误码")
    error_message: Mapped[Optional[str]] = mapped_column(name="error_message", type_=String(255), comment="转换失败原因")
    error_detail: Mapped[Optional[str]] = mapped_column(name="error_detail", type_=Text, comment="转换失败结构化详情JSON")
    page_count: Mapped[Optional[int]] = mapped_column(name="page_count", type_=Integer, comment="PDF页数")
    file_size: Mapped[Optional[int]] = mapped_column(name="file_size", type_=BigInteger, comment="PDF文件大小（字节）")
    source_md5: Mapped[Optional[str]] = mapped_column(name="source_md5", type_=String(64), comment="PDF文件内容MD5")

    def __str__(self):
        return f"ToolOfficePdfModel Class[DB table: {self.__tablename__}], id: {self.id}, name: {self.name}."

    def __repr__(self):
        return self.__str__()

