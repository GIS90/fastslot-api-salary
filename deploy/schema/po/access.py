# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe: 
    access

base_info:
    __author__ = PyGo
    __time__ = 2025/11/30 20:50
    __version__ = v.1.0.0
    __mail__ = gaoming971366@163.com
    __blog__ = www.pygo.space
    __project__ = fastslot-api-salary
    __file_name__ = access.py

usage:
    
design:

reference urls:

python version:
    python3


Enjoy the good life every day！！!
Life is short, I use python.

------------------------------------------------
"""
from deploy.schema._po_base_model import baseModel
from pydantic import Field, field_validator
from deploy.utils.utils import alphanumeric_only


class O2LUserLogin(baseModel):
    username: str = Field(..., min_length=1, max_length=35, description="用户名称")
    password: str = Field(..., min_length=1, max_length=55, description="用户密码")
    t24: bool = Field(..., description="Token有效性是否24h")


    model_config = {
        "json_schema_extra": {
            "example": {
                "username": "adc",
                "password": "123456",
                "t24": False
            }
        }
    }
    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    """
    字段特殊验证：字母、数字、连字符(-)和点(.)
    """
    @field_validator("username")
    def name_is_alnum(cls, value: str) -> str:
        return alphanumeric_only(value=value, field="用户账户")
    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -

