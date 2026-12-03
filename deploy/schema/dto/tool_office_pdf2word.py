# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe: 
    tool_office_pdf2word fields

base_info:
    __author__ = PyGo
    __time__ = 2026/8/8 17:17
    __version__ = v.1.0.0
    __mail__ = gaoming971366@163.com
    __blog__ = www.pygo2.top
    __project__ = fastslot-api-salary
    __file_name__ = tool_office_pdf2word.py

usage:
    
design:

reference urls:

python version:
    python3


Enjoy the good life every day！！！
Life is short, I use python.

------------------------------------------------
"""
from typing import List
from deploy.utils.enumeration import FieldTypeEnum as ft


tool_office_pdf2word_detail_fields: List = [
    {"key": "md5", "type": ft.STR, "name": "md5", "null": False},
    {"key": "name", "type": ft.STR, "name": "name", "null": False},
    {"key": "progress", "type": ft.INT, "name": "progress", "null": True},
    {"key": "transfer", "type": ft.STR, "name": "transfer", "null": True},
    {"key": "error_code", "type": ft.STR, "name": "errorCode", "null": True},
    {"key": "error_message", "type": ft.STR, "name": "errorMessage", "null": True},
    {"key": "error_detail", "type": ft.STR, "name": "errorDetail", "null": True},
    {"key": "page_count", "type": ft.INT, "name": "pageCount", "null": True},
    {"key": "file_size", "type": ft.INT, "name": "fileSize", "null": True},
    {"key": "file_store_url", "type": ft.FILE_URL, "name": "url", "null": True},
    {"key": "file_transfer_url", "type": ft.FILE_URL, "name": "t_url", "null": True},
    {"key": "mode", "type": ft.BOOL, "name": "mode", "null": True},
    {"key": "start", "type": ft.INT, "name": "start", "null": True},
    {"key": "end", "type": ft.INT, "name": "end", "null": True},
    {"key": "pages", "type": ft.STR, "name": "pages", "null": True}
]

