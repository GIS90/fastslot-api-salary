# -*- coding: utf-8 -*-

"""
------------------------------------------------

[Description]:
    系统变量

[Information]:
    __author__ = "PyGo²"
    __time__ = "2026/10/28"
    __version__ = "v.1.0.0"
    __mail__ = "gaoming971366@163.com"
	

[Usage]:
	python variable.py

[Reference urls]:


[Version]:
    Python>=3.12


Enjoy the good lift everyday！！!
Life is short, I use Python.

------------------------------------------------
"""
from typing import List, Dict
from deploy.utils.enumeration import XtbReportKey, XtbXtcsKEY


# 不显示选择列的报表
REPORT_NOT_SELECTION_LIST: List = [XtbReportKey.SystemMainMenu]


XTCS_INT_LIST: list[str] = [
    XtbXtcsKEY.REDIS_CACHE_EXPIRE.value
]
XTCS_STR_LIST: list[str] = [
    XtbXtcsKEY.ADMIN_DATA_AUTHORITY.value
]


# 表格格式
EXCEL_FORMAT: List[str] = [".xls", ".xlsx"]



# 默认钉钉模板
DEFAULT_DTALK_TEMPLATE: Dict = {
    "title_level": "###",
    "detail_dot": True,
    "ending": "感谢您的辛勤付出，祝您工作愉快！如对本月薪资明细有任何疑问，请随时联系薪酬福利组（联系人：XXX，分机号：XXX），我们将竭诚为您解答。"
}

# 默认企业微信模板
DEFAULT_QYWX_TEMPLATE: Dict = {
    "title_level": "###",
    "detail_dot": True,
    "ending": "感谢您的辛勤付出，祝您工作愉快！如对本月薪资明细有任何疑问，请随时联系薪酬福利组（联系人：XXX，分机号：XXX），我们将竭诚为您解答。"
}

# 默认邮件模板：表格方向取值来自 salary-table-direction（ROW横向、##纵向）
DEFAULT_EMAIL_TEMPLATE: Dict = {
    "title_level": "###",
    "table_direction": "ROW",
    "cell_width": 120,
    "cell_height": 32,
    "label_bold": False,
    "content_font_size": 12,
    "ending_font_size": 12,
    "ending": "感谢您的辛勤付出，祝您工作愉快！如对本月薪资明细有任何疑问，请随时联系薪酬福利组（联系人：XXX，分机号：XXX），我们将竭诚为您解答。"
}