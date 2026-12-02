# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe: 
    enum module

base_info:
    __author__ = PyGo
    __time__ = 2025/11/29 09:11
    __version__ = v.1.0.0
    __mail__ = gaoming971366@163.com
    __blog__ = www.pygo.space
    __project__ = fastslot-api-salary
    __file_name__ = enum.py

usage:
    
design:

reference urls:

python version:
    python3


Enjoy the good life every day！！!
Life is short, I use python.

------------------------------------------------
"""
from typing import Dict
from enum import Enum, unique, IntEnum, StrEnum
from colorama import Fore, Back, Style
from dataclasses import dataclass


__all__ = [
    'MediaType',
    'fontForeColor',
    'fontBackColor',
    'fontStyle',
    'fontPrinter',
    'FileTypeEnum',
    'FieldTypeEnum',
    'XtbXtcsKEY',
    'CsbEnumKEY',
    'DownloadExcelFormat',
    'DICT_KEY_ALL',
]


@unique
class MediaType(StrEnum):
    """
    HTTP协议数据类型
    """
    TextPlain = "text/plain"
    TextHtml = "text/html"
    TextXml = "text/xml"
    TextMarkDown = "text/x-markdown"

    ImageGif = "image/gif"
    ImageJpg = "image/jpg"
    ImagePng = "image/png"

    APPXHtml = "application/xhtml"
    APPXml = "application/xml"
    APPJson = "application/json"
    APPPdf = "application/pdf"
    APPWord = "application/msword"
    APPStream = "application/octet-stream"
    APPForm = "application/x-www-form-urlencoded"

    MulForm = "multipart/form-data"


@unique
class fontForeColor(Enum):
    """
    字体颜色
    """
    BLACK = Fore.BLACK
    RED = Fore.RED
    GREEN = Fore.GREEN
    YELLOW = Fore.YELLOW
    BLUE = Fore.BLUE
    MAGENTA = Fore.MAGENTA
    CYAN = Fore.CYAN
    WHITE = Fore.WHITE

    LIGHT_BLACK_EX = Fore.LIGHTBLACK_EX
    LIGHT_RED_EX = Fore.LIGHTRED_EX
    LIGHT_GREEN_EX = Fore.LIGHTGREEN_EX
    LIGHT_YELLOW_EX = Back.LIGHTYELLOW_EX
    LIGHT_BLUE_EX = Fore.LIGHTBLUE_EX
    LIGHT_MAGENTA_EX = Fore.LIGHTMAGENTA_EX
    LIGHT_CYAN_EX = Fore.LIGHTCYAN_EX
    LIGHT_WHITE_EX = Fore.LIGHTWHITE_EX

    RESET = Fore.RESET


@unique
class fontBackColor(Enum):
    """
    背景颜色
    """
    BLACK = Back.BLACK
    RED = Back.RED
    GREEN = Back.GREEN
    YELLOW = Back.YELLOW
    BLUE = Back.BLUE
    MAGENTA = Back.MAGENTA
    CYAN = Back.CYAN
    WHITE = Back.WHITE

    LIGHT_BLACK_EX = Back.LIGHTBLACK_EX
    LIGHT_RED_EX = Back.LIGHTRED_EX
    LIGHT_GREEN_EX = Back.LIGHTGREEN_EX
    LIGHT_YELLOW_EX = Back.LIGHTYELLOW_EX
    LIGHT_BLUE_EX = Back.LIGHTBLUE_EX
    LIGHT_MAGENTA_EX = Back.LIGHTMAGENTA_EX
    LIGHT_CYAN_EX = Back.LIGHTCYAN_EX
    LIGHT_WHITE_EX = Back.LIGHTWHITE_EX

    RESET = Back.RESET


@unique
class fontStyle(Enum):
    """
    字体样式
    """
    NORMAL = Style.NORMAL
    BRIGHT = Style.BRIGHT
    DIM = Style.DIM


@unique
class fontPrinter(Enum):
    """
    字体样式
    """
    info = fontForeColor.BLUE.value
    warn = fontForeColor.LIGHT_YELLOW_EX.value + fontBackColor.BLUE.value
    error = fontForeColor.LIGHT_RED_EX.value + fontBackColor.WHITE.value


# ----------------------------------------------------------------------------------------------------------
@unique
class FileTypeEnum(IntEnum):
    """
    文件类型
    """
    EXCEL_MERGE = 1
    EXCEL_SPLIT = 2
    PDF = 3
    DINGTALK = 4      # 钉钉消息通知
    USER_IMPORT = 5   # 用户导入   
    XTCS = 6          # 系统参数
    QYWX = 7          # 企业微信消息通知
    EMAIL = 8         # 邮件消息通知
    AVATAR = 100      # 用户头像
# ----------------------------------------------------------------------------------------------------------


@unique
class FieldTypeEnum(StrEnum):
    """
    字段类型
    """
    STR = "string"
    INT = "integer"
    FLOAT = "number"
    BOOL = "boolean"
    BOOL_TEXT = "boolean_text"
    DATETIME = "datetime"
    DATE = "date"
    TIME = "time"
    TIMESTAMP = "timestamp"
    LIST = "list"
    DICT = "dict"
    SPLITLIST = "split_list"
    USER_STATUS_TEXT = "user_status_text"
    LOCK_TEXT = "lock_text"
    FILE_STORE_URL = "file_store_url"
    ENUM_TEXT = "enum_text"


@unique
class XtbXtcsKEY(StrEnum):
    """
    系统表-系统参数（xtb-xtcs）
    """
    ADMIN_DATA_AUTHORITY = "ADMIN-DATA-AUTHORITY"
    REDIS_CACHE_EXPIRE = "REDIS-CACHE-EXPIRE"
    USER_DEFAULT_PASSWORD = "USER-DEFAULT-PASSWORD"
    USER_DEFAULT_AVATAR = "USER-DEFAULT-AVATAR"
    USER_IMPORT_URL = "USER-IMPORT-URL"
    UPLOAD_FILE_MAX = "UPLOAD-FILE-MAX"
    UPLOAD_AVATAR_SIZE_MAX = "UPLOAD-AVATAR-SIZE-MAX"
    UPLOAD_FILE_SIZE_MAX = "UPLOAD-FILE-SIZE-MAX"
    UPLOAD_PDF_PAGE_MAX = "UPLOAD-PDF-PAGE-MAX"
    SYSTEM_TITLE = "SYSTEM-TITLE"
    SYSTEM_VERSION = "SYSTEM-VERSION"
    SYSTEM_FEATURE = "SYSTEM-FEATURE"
    SYSTEM_SUMMARY = "SYSTEM-SUMMARY"
    SYSTEM_FAVICON_ICON = "SYSTEM-FAVICON-ICON"
    SYSTEM_LOGO_ICON = "SYSTEM-LOGO-ICON"
    SYSTEM_LOADING_ICON = "SYSTEM-LOADING-ICON"
    HOME_TIP_MORNING = "HOME-TIP-MORNING"
    HOME_TIP_NOON = "HOME-TIP-NOON"
    HOME_TIP_AFTERNOON = "HOME-TIP-AFTERNOON"
    HOME_TIP_NIGHT = "HOME-TIP-NIGHT"
    AVATAR_ROW_COUNT = "AVATAR-ROW-COUNT"
    SALARY_DTALK_FILE_URL = "SALARY-DTALK-FILE-URL"
    SALARY_QYWX_FILE_URL = "SALARY-QYWX-FILE-URL"
    SALARY_DTALK_ROBOT = "SALARY-DTALK-ROBOT"
    SALARY_QYWX_ROBOT = "SALARY-QYWX-ROBOT"
    SALARY_EMAIL_FILE_URL = "SALARY-EMAIL-FILE-URL"
    SALARY_EMAIL_SERVICE = "SALARY-EMAIL-SERVICE"
    PDF_TO_WORD_TIMEOUT = "PDF-TO-WORD-TIMEOUT"


@unique
class CsbEnumKEY(StrEnum):
    """
    参数表-枚举Key表（csb_enum_key）
    """
    BOOL_TYPE = "bool-type"
    SEX_TYPE = "sex-type"
    DOWNLOAD_SELECT = "download-select"
    DOWNLOAD_FORMAT = "download-format"
    MENU_TYPE = "menu-type"
    MENU_LEVEL = "menu-level"
    API_TYPE = "api-type"
    TASK_STATUS = "task-status"
    XTBB_FIXED_ALIGN = "xtbb-field-align"
    XTBB_FIXED_FIXED = "xtbb-field-fixed"
    XTBB_FIELD_TYPE = "xtbb-field-type"
    AVATAR_TYPE = "avatar-type"
    XTCS_CLASS = "xtcs-class"
    XTCS_TYPE = "xtcs-type"
    REDIS_MATCH = "redis-match"


@unique
class DownloadExcelFormat(StrEnum):
    """
    文件下载Excel文件格式
    """
    XLS = ".xls"
    XLSX = ".xlsx"


# 数据字典全部常量
@dataclass(frozen=True)
class DICT_KEY_ALL:
    id = 0
    md5 = "ALL"
    key = "ALL"
    value = "全部"


@unique
class XtbReportKey(StrEnum):
    SystemMainUser = "SystemMainUser"
    SystemMainRole = "SystemMainRole"
    SystemMainMenu = "SystemMainMenu"
    SystemConfigXtcs = "SystemConfigXtcs"
    SystemConfigDict = "SystemConfigDict"
    SystemConfigReport = "SystemConfigReport"
    SystemConfigApi = "SystemConfigApi"
    SystemOpsLog = "SystemOpsLog"
    SystemOpsTask = "SystemOpsTask"
    SystemOpsAvatar = "SystemOpsAvatar"
    SystemOpsRedis = "SystemOpsRedis"
    SalaryNotifyDtalk = "SalaryNotifyDtalk"
    SalaryNotifyQywx = "SalaryNotifyQywx"
    SalaryNotifyEmail = "SalaryNotifyEmail"
    ToolOfficeP2W = "ToolOfficeP2W"

