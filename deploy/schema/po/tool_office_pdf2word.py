# -*- coding: utf-8 -*-

"""Request models for PDF -> Word conversion tasks."""
from typing import Optional

from pydantic import Field

from deploy.schema._po_base_model import baseModel


class Pdf2WordConfigModel(baseModel):
    """Start conversion for an already uploaded PDF task."""

    md5: str = Field(..., min_length=1, max_length=64, description="任务MD5-ID")
    password: Optional[str] = Field(default=None, max_length=128, description="加密PDF密码")
    mode: Optional[bool] = Field(default=None, description="true=全部页/页码范围；false=指定页码；不传则使用已保存配置")
    start: Optional[int] = Field(default=None, ge=1, description="起始页，1-based且包含")
    end: Optional[int] = Field(default=None, ge=1, description="结束页，1-based且包含")
    pages: Optional[str] = Field(default=None, max_length=120, description="指定页码，如 1,3-5")

    model_config = {
        "json_schema_extra": {
            "example": {
                "md5": "A",
                "password": "",
                "mode": True,
                "start": 1,
                "end": 3,
                "pages": "",
            }
        }
    }
