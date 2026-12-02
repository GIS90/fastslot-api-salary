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
import os
from typing import List, Dict
from deploy.utils.enumeration import XtbReportKey, XtbXtcsKEY


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, default))
    except (TypeError, ValueError):
        return default


# 不显示选择列的报表
REPORT_NOT_SELECTION_LIST: List = [XtbReportKey.SystemMainMenu]


XTCS_INT_LIST: list[str] = [
    XtbXtcsKEY.REDIS_CACHE_EXPIRE.value,
    XtbXtcsKEY.UPLOAD_FILE_SIZE_MAX.value,
    XtbXtcsKEY.UPLOAD_PDF_PAGE_MAX.value,
    XtbXtcsKEY.PDF_TO_WORD_TIMEOUT.value,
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
    "table_direction": "COLUMN",
    "cell_width": 260,
    "cell_height": 30,
    "label_bold": True,
    "content_font_size": 15,
    "ending_font_size": 14,
    "ending": "感谢您的辛勤付出，祝您工作愉快！如对本月薪资明细有任何疑问，请随时联系薪酬福利组（联系人：XXX，分机号：XXX），我们将竭诚为您解答。"
}


# PDF转Word限制参数对应的系统参数（运行时由服务层读取xtcs）
PDF2WORD_XTCS_KEYS: Dict[str, str] = {
    "max_file_size": XtbXtcsKEY.UPLOAD_FILE_SIZE_MAX.value,
    "max_pages": XtbXtcsKEY.UPLOAD_PDF_PAGE_MAX.value,
    "timeout": XtbXtcsKEY.PDF_TO_WORD_TIMEOUT.value,
}

# pdf2word 限制默认值（运行时优先读取系统参数 xtcs，见 ToolOfficePdf2WordService）
pdf2word_max_file_size: int = max(_env_int(name="PDF2WORD_MAX_FILE_SIZE", default=50 * 1024 * 1024), 1)
pdf2word_max_pages: int = max(_env_int(name="PDF2WORD_MAX_PAGES", default=200), 1)
pdf2word_timeout: int = max(_env_int(name="PDF2WORD_TIMEOUT", default=300), 1)
pdf2word_min_text_chars: int = max(_env_int(name="PDF2WORD_MIN_TEXT_CHARS", default=1), 1)
pdf2word_poll_interval: float = max(_env_int(name="PDF2WORD_POLL_INTERVAL_MS", default=1500), 200) / 1000