# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe:
    MVS：view layer

base_info:
    __author__ = PyGo
    __time__ = 2025/11/25 21:44
    __version__ = v.1.0.0
    __mail__ = gaoming971366@163.com
    __blog__ = www.pygo.space
    __project__ = fastslot-api-salary
    __file_name__ = __init__.py

usage:

design:

reference urls:

python version:
    python3


Enjoy the good life every day！！!
Life is short, I use python.

------------------------------------------------
"""
from deploy.view.root import router as root_router
from deploy.view.access import router as access_router
from deploy.view.api import router as api_router

# 工具模块
from deploy.view.tool.office.pdf2word import (
    router as tool_office_pdf2word,
    spec_router as tool_office_pdf2word_spec,
)
# 系统模块
from deploy.view.system.main.user import router as system_main_user_router
from deploy.view.system.main.role import router as system_mian_role_router
from deploy.view.system.main.menu import router as system_mian_menu_router
from deploy.view.system.ops.task import router as system_ops_task_router
from deploy.view.system.ops.log import router as system_ops_log_router
from deploy.view.system.ops.depart import router as system_ops_depart_router
from deploy.view.system.ops.avatar import router as system_ops_avatar_router
from deploy.view.system.ops.redis import router as system_ops_redis_router
from deploy.view.system.config.xtcs import router as system_config_xtcs_router
from deploy.view.system.config.dict import router as system_config_dict_router
from deploy.view.system.config.report import router as system_config_report_router
from deploy.view.system.config.api import router as system_config_api_router
# 工资模块
from deploy.view.salary.notify.dtalk import router as salary_notify_dtalk_router
from deploy.view.salary.notify.qywx import router as salary_notify_qywx_router
from deploy.view.salary.notify.email import router as salary_notify_email_router
# 设置模块
from deploy.view.setter.profile import router as setter_profile_router


"""
View根据系统设计的api进行模块划分，其中有3个比较特殊（不为系统模块设计API）
- root：路径为/，系统首页
- access：系统登录、退出API，采用JWT Token系统验证 [不走token验证]
- api：系统正常运行的API集合，包含用户权限相关、通用接口、对外开发的API [不走token验证]

功能模块
  工具
    文档工具：[pdf2word]PDF转WORD
  [salary]工资
    发薪通知：[dtalk]钉钉通知 [qywx]企业微信通知 [email]邮件通知
  [system]系统
    权限管理：[user]用户管理 [role]角色管理 [menu]菜单管理
    系统维护：[task]任务中心 [log]系统日志 [depart]部门管理 [avatar]头像管理 [redis]缓存管理
    系统配置：[xtcs]参数配置 [dict]数据字典 [report]报表配置 [api]API管理
  设置
    [profile]个人中心
    
"""
__all__ = ["add_routers"]


add_routers = [
    root_router,
    access_router,
    api_router,
    tool_office_pdf2word,
    tool_office_pdf2word_spec,
    system_main_user_router,
    system_mian_role_router,
    system_mian_menu_router,
    system_ops_task_router,
    system_ops_log_router,
    system_ops_depart_router,
    system_ops_avatar_router,
    system_ops_redis_router,
    system_config_xtcs_router,
    system_config_dict_router,
    system_config_report_router,
    system_config_api_router,
    salary_notify_dtalk_router,
    salary_notify_qywx_router,
    salary_notify_email_router,
    setter_profile_router
]
