# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe: 

base_info:
    __author__ = PyGo
    __time__ = 2026/6/7 15:32
    __version__ = v.1.0.0
    __mail__ = gaoming971366@163.com
    __blog__ = www.pygo2.top
    __project__ = fastslot-api-salary
    __file_name__ = download.py

usage:
    
design:

reference urls:

python version:
    python3


Enjoy the good life every day！！!
Life is short, I use python.

------------------------------------------------
"""
from enum import Enum, unique
from typing import List, Dict, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from deploy.utils.status import Status, SuccessStatus, FailureStatus
from deploy.utils.enumeration import CsbEnumKEY
from deploy.utils.status_value import StatusCode as status_code
from deploy.utils.utils import md5 as md5_func, get_now
from deploy.curd.xtb_user_task import XtbUserTaskCurd
from deploy.schema.dao.xtb_user_task import XtbUserTaskModel
from deploy.service.system.main.user import SystemMainUserService
from deploy.service.system.main.role import SystemMainRoleService
from deploy.service.system.config.xtcs import SystemConfigXtcsService
from deploy.service.system.config.dict import SystemConfigDictService
from deploy.service.system.config.report import SystemConfigReportService
from deploy.service.system.ops.task import SystemOpsTaskService
from deploy.service.system.ops.log import SystemOpsLogService
from deploy.service.system.ops.redis import SystemOpsRedisService
from deploy.service.system.ops.depart import SystemOpsDepartService
from deploy.service.system.ops.avatar import SystemOpsAvatarService
from deploy.service.system.config.api import SystemConfigApiService
from deploy.service.salary.notify.dtalk import SalaryNotifyDtalkService
from deploy.service.salary.notify.qywx import SalaryNotifyQywxService
from deploy.service.salary.notify.email import SalaryNotifyEmailService
from deploy.service.tool.office.pdf2word import ToolOfficePdf2WordService


@unique
class DET(Enum):
    """
    DownloadExcelType
    文件下载数据方式
    """
    ALL = "ALL"
    SELECT = "SELECT"


@unique
class TS(Enum):
    """
    TaskStatus
    文件下载状态
    """
    SUCCESS = "SUCCESS"
    FAILURE = "FAILURE"
    WORKING = "WORKING"


class ApiDownloadService(object):
    """
    ApiDownloadService Service
    """

    def __init__(self, db_connection: AsyncSession) -> None:
        """
        ApiDownloadService class initialize
        """
        self.db: AsyncSession = db_connection
        self.xtb_user_task_curd: XtbUserTaskCurd = XtbUserTaskCurd()
        self.system_config_csb_enum_v_service: SystemConfigDictService = SystemConfigDictService(db_connection=db_connection)
        self.system_main_user_service: SystemMainUserService = SystemMainUserService(db_connection=db_connection)
        self.system_main_role_service: SystemMainRoleService = SystemMainRoleService(db_connection=db_connection)
        self.system_config_xtcs_service: SystemConfigXtcsService = SystemConfigXtcsService(db_connection=db_connection)
        self.system_config_report_service: SystemConfigReportService = SystemConfigReportService(db_connection=db_connection)
        self.system_ops_task_service: SystemOpsTaskService = SystemOpsTaskService(db_connection=db_connection)
        self.system_ops_log_service: SystemOpsLogService = SystemOpsLogService(db_connection=db_connection)
        self.system_ops_redis_service: SystemOpsRedisService = SystemOpsRedisService(db_connection=db_connection)
        self.system_ops_depart_service: SystemOpsDepartService = SystemOpsDepartService(db_connection=db_connection)
        self.system_ops_avatar_service: SystemOpsAvatarService = SystemOpsAvatarService(db_connection=db_connection)
        self.system_config_api_service: SystemConfigApiService = SystemConfigApiService(db_connection=db_connection)
        self.salary_notify_dtalk_service: SalaryNotifyDtalkService = SalaryNotifyDtalkService(db_connection=db_connection)
        self.salary_notify_qywx_service: SalaryNotifyQywxService = SalaryNotifyQywxService(db_connection=db_connection)
        self.salary_notify_email_service: SalaryNotifyEmailService = SalaryNotifyEmailService(db_connection=db_connection)
        self.tool_office_p2w_service: ToolOfficePdf2WordService = ToolOfficePdf2WordService(db_connection=db_connection)

    def __str__(self) -> str:
        return "ApiDownloadService class."

    def __repr__(self) -> str:
        return self.__str__()

    async def download_enum(self, rtx_id: Optional[str]) -> Status:
        __res: Dict = {
            "typeList": await self.system_config_csb_enum_v_service.dict_value_by_name_money(
                name=CsbEnumKEY.DOWNLOAD_SELECT.value, response_="option", filter_lock=True, key_trans_int=False
            ),
            "formatList": await self.system_config_csb_enum_v_service.dict_value_by_name_money(
                name=CsbEnumKEY.DOWNLOAD_FORMAT.value, response_="option", filter_lock=True, key_trans_int=False
            )
        }
        return SuccessStatus(data=__res)

    async def download(
            self, rtx_id: Optional[str], params: Dict, audit_rtx_id: Optional[str] = None
    ) -> Status:
        dl_type = params.get("type")
        # 下载类型验证
        if dl_type not in [DET.ALL.value, DET.SELECT.value]:
            return FailureStatus(
                code=status_code.CODE_401_REQUEST_PARAMETER_ILLEGAL.value,
                message="下载类型参数错误")
        # 选择数据下载类型，md5数据列表不允许为空
        if dl_type == DET.SELECT.value and not params.get("md5"):
            return FailureStatus(
                code=status_code.CODE_403_REQUEST_PARAMETER_NOT_NULL.value,
                message="选择数据不允许为空")

        api = params.get("api")     # 区分API请求数据
        # 选择数据参数
        new_params = dict()
        if dl_type == DET.SELECT.value:
            new_params["list"] = params.get("md5")

        # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
        __task_status: str = TS.SUCCESS.value
        __error: str = ""
        __res = []
        start_time = datetime.now()
        # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -

        # >>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>
        try:
            match api:
                case "SystemMainUser":
                    # 系统>权限>用户管理
                    __res: List = await self.system_main_user_service.download(rtx_id=rtx_id, params=new_params)
                case "SystemMainRole":
                    # 系统>权限>角色管理
                    __res: List = await self.system_main_role_service.download(rtx_id=rtx_id, params=new_params)
                case "SystemConfigXtcs":
                    # 系统>配置>系统参数
                    __res: List = await self.system_config_xtcs_service.download(rtx_id=rtx_id, params=new_params)
                case "SystemConfigReport":
                    # 系统>配置>系统参数
                    __res: List = await self.system_config_report_service.download(rtx_id=rtx_id, params=new_params)
                case "SystemConfigDict":
                    # 系统>配置>数据字典
                    __res: List = await self.system_config_csb_enum_v_service.download(rtx_id=rtx_id, params=new_params)
                case "SystemOpsLog":
                    # 系统>维护>系统日志
                    __res: List = await self.system_ops_log_service.download(rtx_id=rtx_id, params=new_params)
                case "SystemOpsTask":
                    # 系统>维护>任务中心
                    __res: List = await self.system_ops_task_service.download(rtx_id=rtx_id, params=new_params)
                case "SystemOpsRedis":
                    # 系统>维护>Redis缓存管理
                    __res: List = await self.system_ops_redis_service.download(rtx_id=rtx_id, params=new_params)
                case "SystemOpsDepart":
                    # 系统>维护>部门管理
                    __res: List = await self.system_ops_depart_service.download(params=new_params)
                case "SystemOpsAvatar":
                    # 系统>维护>头像管理
                    __res: List = await self.system_ops_avatar_service.download(rtx_id=rtx_id, params=new_params)
                case "SystemConfigApi":
                    # 系统>配置>API管理
                    __res: List = await self.system_config_api_service.download(rtx_id=rtx_id, params=new_params)
                case "SalaryNotifyDtalk":
                    # 工资>消息通知>钉钉通知
                    __res: List = await self.salary_notify_dtalk_service.download(rtx_id=rtx_id, params=new_params)
                case "SalaryNotifyQywx":
                    # 工资>消息通知>企业微信通知
                    __res: List = await self.salary_notify_qywx_service.download(rtx_id=rtx_id, params=new_params)
                case "SalaryNotifyEmail":
                    # 工资>消息通知>邮件通知
                    __res: List = await self.salary_notify_email_service.download(rtx_id=rtx_id, params=new_params)
                case "ToolOfficeP2W":
                    # 工具>文档工具>PDF转WORD
                    __res: List = await self.tool_office_p2w_service.download(rtx_id=rtx_id, params=new_params)
                case _:
                    return FailureStatus(
                        code=status_code.CODE_404_REQUEST_PARAMETER_VALUE_ERROR.value,
                        message="请求参数api值不合法")
        except Exception as e:
            __task_status = TS.FAILURE.value
            __error = "服务端请求数据异常：" + str(e)

        end_time = datetime.now()
        cost = (end_time - start_time).microseconds * pow(0.1, 6)
        if cost == 0: cost = 0.0001
        new_task_model: XtbUserTaskModel = await self.xtb_user_task_curd.new_model()
        __audit_rtx: str = audit_rtx_id or rtx_id or ""
        new_task_model.md5 = md5_func("%s-%s-%s-%s" % (__audit_rtx, params.get("api"), params.get("name"), get_now()))
        new_task_model.api = params.get("api")
        new_task_model.name = params.get("name")
        new_task_model.data = params.get("type")
        new_task_model.task = __task_status
        new_task_model.create_time = start_time
        new_task_model.cost = round(number=cost, ndigits=4)
        new_task_model.update_time = end_time
        new_task_model.create_rtx = __audit_rtx
        new_task_model.status = False
        await self.xtb_user_task_curd.add(db=self.db, model=new_task_model)
        await self.db.commit()
        if __task_status == TS.FAILURE.value:
            return FailureStatus(
                code=status_code.CODE_900_SERVER_API_EXCEPTION.value,
                message=__error)

        data: Dict = {'list': __res, 'total': len(__res), 'name': params.get("name")}
        return SuccessStatus(data=data)
