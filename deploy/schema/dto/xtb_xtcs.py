# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe: 
    xtb_xtcs fields

base_info:
    __author__ = PyGo
    __time__ = 2026/6/6 21:55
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
from typing import List
from deploy.utils.enumeration import FieldTypeEnum as ft


xtb_xtcs_detail_fields: List = [
    {"key": "key", "type": ft.STR, "name": "key", "null": False},
    {"key": "md5", "type": ft.STR, "name": "md5", "null": False},
    {"key": "class_", "type": ft.STR, "name": "class", "null": True},
    {"key": "type", "type": ft.STR, "name": "type", "null": True},
    {"key": "remark", "type": ft.STR, "name": "remark", "null": False},
    {"key": "value", "type": ft.STR, "name": "value", "null": False},
    {"key": "order_id", "type": ft.INT, "name": "orderId", "null": True},
]


xtb_xtcs_view_fields: List = [
    {"key": "key"},
    {"key": "md5"},
    {"key": "class_", "type": ft.STR, "name": "class", "null": True},
    {"key": "type"},
    {"key": "remark"},
    {"key": "value"},
    {"key": "create_rtx", "type": ft.STR, "name": "createRtx", "null": True},
    {"key": "create_time", "type": ft.DATETIME, "name": "createTime", "null": True},
    {"key": "update_rtx", "type": ft.STR, "name": "updateRtx", "null": True},
    {"key": "update_time", "type": ft.DATETIME, "name": "updateTime", "null": True},
    {"key": "order_id", "type": ft.INT, "name": "orderId", "null": True}
]
