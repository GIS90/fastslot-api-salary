# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe: 
    access view
    
base_info:
    __author__ = PyGo
    __time__ = 2025/11/30 14:47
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
from typing import Dict
from fastapi import APIRouter, Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession

from deploy.curd.database import get_session
from deploy.schema.po.access import O2LUserLogin
from deploy.utils.status import Status, SuccessStatus, FailureStatus
from deploy.utils.status_value import StatusCode as Status_code
from deploy.config import redis_host, redis_port, redis_db, redis_password, redis_expire, server_user as SERVER_ADMIN_USER
from deploy.utils.token import encode_access_token
from deploy.delib.redis_lib import RedisClientLib
from deploy.utils.depend import __get_token_rtx
from deploy.service.system.main.user import SystemMainUserService


# view
router = APIRouter(prefix="/access", tags=["系统登录、退出"])
# user service
def get_user_service(db: AsyncSession = Depends(get_session)):
    return SystemMainUserService(db_connection=db)
# redis-cli
redis_cli = RedisClientLib(host=redis_host, port=redis_port, db=redis_db, password=redis_password)
__JWT_TOKEN_EXPIRE_MINUTES = redis_expire

# * * * * * * * * * * * * * * * * * * * * * * * * * * [ APIs] * * * * * * * * * * * * * * * * * * * * * * * * * * *
"""
APIs：
    > /access/login：登录
    > /access/logout：退出
    > /access/auth：用户菜单权限，用于系统登录后获取用户权限菜单树
"""


@router.post(path='/login',
             summary="[ACCESS]Login登录",
             description="后端APIs的login登录API，参数位username、password、t24，用来登录获取用户信息、JWT-Token"
             )
async def login(
        body_data: O2LUserLogin,
        user_service: SystemMainUserService = Depends(get_user_service)
) -> Status:
    """
    [ACCESS]Login登录
    :param user_service: service
    :param body_data: [dict]查询请求参数
    :return: JSONResponse
    """
    username: str | None = getattr(body_data, "username", None)
    password: str | None = getattr(body_data, "password", None)
    t24: bool = getattr(body_data, "t24", False)  # 默认不支持24hToken
    # 缺少登录用户参数
    if (not username
            or not password):
        return FailureStatus(
            code=Status_code.CODE_209_MISS_USER_PASSWORD.value)

    # 用户信息核对
    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    username: str = username.strip()     # 用户名去空格
    model: Dict = await user_service.login_by_rtx_id(rtx_id=username)
    # >>> 不存在
    if not model:
        return FailureStatus(
            code=Status_code.CODE_202_LOGIN_USER_NO_REGISTER.value)
    # >>> 注销状态
    if model.get('status'):
        return FailureStatus(
            code=Status_code.CODE_203_LOGIN_USER_OFF.value)

    # >>> check password[前端md5加密 数据库md5加密]
    password_md5_hash: str | None = model.get('password')
    if not password_md5_hash:
        return FailureStatus(
            code=Status_code.CODE_210_NOT_INITIAL_USER_PASSWORD.value)
    if password != password_md5_hash:
        return FailureStatus(
            code=Status_code.CODE_204_LOGIN_USER_PASSWORD_ERROR.value)

    # >>> 用户无绑定角色信息，不允许登录
    if (model.get("rtx_id") != SERVER_ADMIN_USER
            and not model.get("role")):
        return FailureStatus(
            code=Status_code.CODE_208_USER_MENU_INVALID.value)
    # 删除密码
    if model.get('password'):
        del model['password']
    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -

    # = = = = = = = = = = = = = = = = create jwt token = = = = = = = = = = = = = = = =
    token = await encode_access_token(
        rtx_id=username,
        token_time=24 * 60 if t24 else __JWT_TOKEN_EXPIRE_MINUTES
    )
    if not token:
        return FailureStatus(
            code=Status_code.CODE_254_TOKEN_GENERATE_FAILURE.value)
    # = = = = = = = = = = = = == = = = end token = = = = = == = = = = = = = = = =

    data: Dict[str, Any] = {
            "token": token,
            "userInfo": {
                "rtxId": model.get("rtxId"),
                "userName": model.get("name"),
                "phone": model.get("phone"),
                "email": model.get("email"),
                "avatar": model.get("avatar"),
                "sex": model.get("sex"),
                "role": model.get("role"),
            }
        }
    return SuccessStatus(data=data)


@router.get(path='/logout',
            summary="[ACCESS]Logout退出",
            description="后端APIs的logout退出API"
            )
async def logout(
        x_token: str = Header(..., min_length=1, convert_underscores=True, description="X-Token")
) -> Status:
    """
    [ACCESS]Logout退出
    :return: JSONResponse
    """
    try:
        x_token_rtx: str = await __get_token_rtx(token=x_token)
    except:
        return FailureStatus(
            code=Status_code.CODE_250_TOKEN_NOT_FOUND.value)

    if x_token_rtx:
        # 销毁x-token
        if redis_cli.ping() and x_token:
            redis_cli.delete_key(x_token)
        return SuccessStatus()
    else:
        return FailureStatus(
            code=Status_code.CODE_251_TOKEN_VERIFY_FAILURE.value)


# * * * * * * * * * * * * * * * * * * * * * * * * * * [ END ] * * * * * * * * * * * * * * * * * * * * * * * * * * *

