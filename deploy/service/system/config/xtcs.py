# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe: 
    system>config>xtcs service
    
base_info:
    __author__ = PyGo
    __time__ = 2026/6/6 21:46
    __version__ = v.1.0.0
    __mail__ = gaoming971366@163.com
    __blog__ = www.pygo2.top
    __project__ = fastslot-api-salary
    __file_name__ = xtcs.py

usage:
    
design:

reference urls:

python version:
    python3


Enjoy the good life every day！！!
Life is short, I use python.

------------------------------------------------
"""
from datetime import datetime
from typing import Dict, List, Tuple, Literal, Any, Union
from sqlalchemy.ext.asyncio import AsyncSession
from deploy.curd.xtb_xtcs import XtbXtcsCurd
from deploy.schema.dao.xtb_xtcs import XtbXtcsModel
from deploy.service.system.config.report import SystemConfigReportService
from deploy.utils.status import Status, SuccessStatus, FailureStatus
from deploy.utils.status_value import (StatusCode as status_code,
                                       StatusMsg as status_msg)
from deploy.utils.converter import model_converter_dict, many_model_converter_dict
from deploy.schema.dto.xtb_xtcs import xtb_xtcs_detail_fields, xtb_xtcs_view_fields
from deploy.utils.utils import get_now, md5 as generator_md5, d2s, format_redis_key, xtbb_field_id_value
from deploy.config import (
    redis_host, redis_port, redis_password, redis_db, 
    table_default_null as TABLE_DEFAULT_NULL, table_default_db_id as TABLE_DEFAULT_DB_ID,)
from deploy.delib.redis_lib import RedisClientLib
from deploy.utils.enumeration import XtbXtcsKEY, XtbReportKey
from deploy.utils.exception import ReportNotColumnException
from deploy.utils.variable import XTCS_INT_LIST, XTCS_STR_LIST


class SystemConfigXtcsService:

    def __init__(self, db_connection: AsyncSession):
        """
        SystemConfigXtcsService class initialize
        """
        self.db: AsyncSession = db_connection
        self.xtb_xtcs_curd: XtbXtcsCurd = XtbXtcsCurd()
        self.redis_cli = RedisClientLib(host=redis_host, port=redis_port, db=redis_db, password=redis_password)
        self.system_config_report_service: SystemConfigReportService = SystemConfigReportService(db_connection=db_connection)

    def __str__(self) -> str:
        return "SystemConfigXtcsService class."

    def __repr__(self) -> str:
        return self.__str__()

    async def __valid_model_by_md5_or_key(
            self,
            query_id: str,
            status_check: bool = True,
            response_type: Literal["dict", "model"] = "model",
            query_type: Literal["md5", "key"] = "md5",
            fields: Union[List, None] = xtb_xtcs_detail_fields,
            lock_check: bool = False
    ) -> Tuple[bool, Any]:
        if not query_id:
            return False, FailureStatus(
                code=status_code.CODE_400_REQUEST_PARAMETER_MISS,
                message="缺少md5参数" if query_type == "md5" else "缺少key参数")

        model: XtbXtcsModel = await self.xtb_xtcs_curd.get_by_md5(db=self.db, md5=query_id, filter_lock=False) if query_type == "md5" \
            else await self.xtb_xtcs_curd.get_by_key(db=self.db, key=query_id, filter_lock=False)
        if not model:
            return False, FailureStatus(code=status_code.CODE_501_DATA_NOT_EXIST)
        if status_check and getattr(model, "status", None):
            return False, FailureStatus(code=status_code.CODE_503_DATA_DELETE_NOT_EDIT)
        if lock_check and getattr(model, "lock", None):
            return False, FailureStatus(code=status_code.CODE_511_DATA_LOCKED_NOT_EDIT)

        return (True, model if response_type == "model"
                        else await model_converter_dict(model=model, fields=fields, default_value="****"))

    async def pagination(self, rtx_id: str, params: Dict) -> Status:
        models: List[XtbXtcsModel] | None = await self.xtb_xtcs_curd.pagination(
            db=self.db,
            offset=params.get("offset"),
            limit=params.get("limit"),
            content=params.get("content"),
            class_=params.get("class"),
            sort_=params.get("sort")
        )
        _default_data: Dict = {
            "list": [],
            "page": params.get("page"),
            "pageSize": params.get("limit"),
            "total": 0
        }
        if not models:
            return FailureStatus(code=status_code.CODE_101_SUCCESS_NO_DATA.value, data=_default_data)
        fields: Dict = await self.system_config_report_service.report_column_by_xtbb(
            rtx_id=rtx_id,
            xtbb=XtbReportKey.SystemConfigXtcs.value,
            type_="list",
            is_md5=True
        )
        if not fields:
            return FailureStatus(code=status_code.CODE_102_SUCCESS_NO_COLUMN.value, data=_default_data)

        data: List[Dict] | None = await many_model_converter_dict(
            models=models,
            fields=fields.get("column"),
            default_value=TABLE_DEFAULT_NULL,
            auto_id=fields.get("id_auto"),
            auto_id_value=params.get("offset") + 1
        )
        result: Dict = {
            "list": data,
            "page": params.get("page"),
            "pageSize": params.get("limit"),
            "total": await self.xtb_xtcs_curd.count(self.db, class_=params.get("class"))
        }
        return SuccessStatus(data=result)

    async def one_by_md5(self, rtx_id: str, md5: str) -> Status:
        __flag, data = await self.__valid_model_by_md5_or_key(
            query_id=md5,
            status_check=False,
            response_type="dict",
            query_type="md5",
            fields=xtb_xtcs_detail_fields,
            lock_check=False
        )
        return SuccessStatus(data=data) if __flag else data

    async def __get_xtcs_redis_keys(self) -> List:
        return [*XTCS_STR_LIST, *XTCS_INT_LIST]

    async def status(self, rtx_id: str, params: Dict) -> Status:
        __flag, data = await self.__valid_model_by_md5_or_key(
            query_id=params.get("md5"), status_check=True, response_type="model", query_type="md5", lock_check=False
        )
        if not __flag: return data

        setattr(data, "lock", params.get("value"))
        await self.xtb_xtcs_curd.update(db=self.db, model=data)
        # 缓存处理
        __all_key: List = await self.__get_xtcs_redis_keys()
        if getattr(data, "key") in __all_key and self.redis_cli.ping():
            redis_key = await self.__redis_key(key=getattr(data, "key"))
            # True 删除 False 新增
            self.redis_cli.delete_key(redis_key) if params.get("value") \
                else self.redis_cli.set_key(key=redis_key, value=getattr(data, "value"))
        await self.db.commit()
        return SuccessStatus()

    async def __redis_key(self, key: str) -> str:
        xtcs_response: str = "int" if key in XTCS_INT_LIST else "str"
        return format_redis_key(
            key=key,
            type_="xtcs",
            xtcs_response=xtcs_response
        )

    async def add(self, rtx_id: str, model: Dict) -> Status:
        db_model: XtbXtcsModel = await self.xtb_xtcs_curd.get_by_key(
            db=self.db,
            key=model.get("key"))
        if db_model:
            return FailureStatus(code=status_code.CODE_502_DATA_EXIST_NOT_ADD,
                                 message="参数名称已存在，请更换")

        new_model: XtbXtcsModel = await self.xtb_xtcs_curd.new_model()
        __now = datetime.now()
        new_model.md5 = generator_md5(v=f"{model.get('key')}-{d2s(__now)}-{rtx_id}")
        new_model.create_time = __now
        new_model.create_rtx = rtx_id
        new_model.lock = False
        new_model.status = False
        for k, v in model.items():
            setattr(new_model, "class_" if k == "class" else k, v)
        await self.xtb_xtcs_curd.add(db=self.db, model=new_model)
        await self.db.commit()
        return SuccessStatus()

    async def update(self, rtx_id: str, model: Dict) -> Status:
        _md5: str = model.get("md5")
        __flag, data = await self.__valid_model_by_md5_or_key(
            query_id=_md5, status_check=True, response_type="model", query_type="md5", lock_check=True
        )
        if not __flag: return data
        if model.get("key"):
            _model = await self.xtb_xtcs_curd.get_by_key_not_md5(
                db=self.db,
                key=model["key"],
                md5=_md5,
                filter_lock=False
            )
            if _model:
                return FailureStatus(code=status_code.CODE_502_DATA_EXIST_NOT_ADD, message="参数名称已存在，请更换")
            del model["key"]

        del model["md5"]
        model["update_rtx"] = rtx_id
        model["update_time"] = get_now()
        for k, v in model.items():
            setattr(data, "class_" if k == "class" else k, v)
        await self.xtb_xtcs_curd.update(db=self.db, model=data)
        # 更新缓存
        __all_key: List = await self.__get_xtcs_redis_keys()
        if model.get("key") in __all_key and self.redis_cli.ping():
            redis_key = await self.__redis_key(key=model.get("key"))
            self.redis_cli.set_key(key=redis_key, value=model.get("value"))
        await self.db.commit()
        return SuccessStatus()

    async def delete_(self, rtx_id: str, md5: str) -> Status:
        __flag, data = await self.__valid_model_by_md5_or_key(
            query_id=md5, status_check=True, response_type="model", query_type="md5", lock_check=False
        )
        if not __flag: return data

        setattr(data, "status", True)
        setattr(data, "delete_rtx", rtx_id)
        setattr(data, "delete_time", get_now())
        await self.xtb_xtcs_curd.update(db=self.db, model=data)
        # 删除缓存
        __all_key: List = await self.__get_xtcs_redis_keys()
        if getattr(data, "key") in __all_key and self.redis_cli.ping():
            redis_key = await self.__redis_key(key=getattr(data, "key"))
            self.redis_cli.delete_key(redis_key)
        await self.db.commit()
        return SuccessStatus()

    async def batch_delete(self, rtx_id: str, md5_list: List) -> Status:
        query_count: int = await self.xtb_xtcs_curd.count_by_md5_list(db=self.db, md5_list=md5_list)
        if not query_count:
            return FailureStatus(code=status_code.CODE_501_DATA_NOT_EXIST)
        request_count: int = len(md5_list)
        await self.xtb_xtcs_curd.batch_soft_delete_update(db=self.db, md5_list=md5_list, rtx_id=rtx_id)
        await self.db.commit()
        return SuccessStatus() if query_count == request_count \
            else FailureStatus(code=status_code.CODE_508_DATA_PART_DELETE,
                               message=f"总数{request_count}，成功删除{query_count}，查询失败{request_count - query_count}")

    async def view(self, rtx_id: str, md5: str) -> Status:
        __flag, data = await self.__valid_model_by_md5_or_key(
            query_id=md5,
            status_check=False,
            response_type="dict",
            query_type="md5",
            fields=xtb_xtcs_view_fields,
            lock_check=False
        )
        return SuccessStatus(data=data) if __flag else data

    async def download(self, rtx_id: str, params: dict) -> List:
        models = await self.xtb_xtcs_curd.download(db=self.db, params=params)
        fields: Dict = await self.system_config_report_service.report_column_by_xtbb(
            rtx_id=rtx_id,
            xtbb=XtbReportKey.SystemConfigXtcs.value,
            type_="export",
            is_md5=False
        )
        if not fields:
            raise ReportNotColumnException(detail="[系统表-系统参数]未配置导出表头")

        __auto_id_name: Any = xtbb_field_id_value(options=fields.get("column"))
        data: List[Dict] | None = await many_model_converter_dict(
            models=models,
            fields=fields.get("column"),
            default_value=TABLE_DEFAULT_NULL,
            auto_id=fields.get("id_auto"),
            auto_id_name=__auto_id_name if __auto_id_name else TABLE_DEFAULT_DB_ID,
            auto_id_value=1,
        )

        return data

    async def value_by_key(self, rtx_id: str, key: str) -> Status:
        __flag, data = await self.__valid_model_by_md5_or_key(
            query_id=key,
            status_check=True,
            response_type="dict",
            query_type="key",
            fields=xtb_xtcs_detail_fields,
            lock_check=True
        )
        return SuccessStatus(data=data) if __flag else data

    async def value_by_keys(self, rtx_id: str, keys: List) -> Status:
        models = await self.xtb_xtcs_curd.list_by_keys(
            db=self.db, 
            key_list=keys,
            filter_lock=True
        )
        if not models:
            return FailureStatus(code=status_code.CODE_101_SUCCESS_NO_DATA.value)
        data: Dict = {}
        for model in models:
            if not model: continue
            data[getattr(model, "key")] = getattr(model, "value")
        return SuccessStatus(data=data)

    async def system_info_openapi(self, system_name: str) -> Status:
        _key_list: List = [
            XtbXtcsKEY.SYSTEM_TITLE.value,
            XtbXtcsKEY.SYSTEM_VERSION.value,
            XtbXtcsKEY.SYSTEM_FEATURE.value,
            XtbXtcsKEY.SYSTEM_SUMMARY.value,
            XtbXtcsKEY.SYSTEM_FAVICON_ICON.value,
            XtbXtcsKEY.SYSTEM_LOGO_ICON.value,
            XtbXtcsKEY.SYSTEM_LOADING_ICON.value,
        ]
        models = await self.xtb_xtcs_curd.list_by_keys(db=self.db, key_list=_key_list)
        if not models:
            return FailureStatus(code=status_code.CODE_101_SUCCESS_NO_DATA)
        _d: Dict = {}
        for model in models:
            if not model: continue
            if getattr(model, "key") == XtbXtcsKEY.SYSTEM_TITLE.value:
                _d["title"] = getattr(model, "value")
            elif getattr(model, "key") == XtbXtcsKEY.SYSTEM_VERSION.value:
                _d["version"] = getattr(model, "value")
            elif getattr(model, "key") == XtbXtcsKEY.SYSTEM_FEATURE.value:
                _d["feature"] = getattr(model, "value")
            elif getattr(model, "key") == XtbXtcsKEY.SYSTEM_SUMMARY.value:
                _d["summary"] = getattr(model, "value")
            elif getattr(model, "key") == XtbXtcsKEY.SYSTEM_FAVICON_ICON.value:
                _d["favicon"] = getattr(model, "value")
            elif getattr(model, "key") == XtbXtcsKEY.SYSTEM_LOGO_ICON.value:
                _d["logo"] = getattr(model, "value")
            elif getattr(model, "key") == XtbXtcsKEY.SYSTEM_LOADING_ICON.value:
                _d["loading"] = getattr(model, "value")
        else:
            return SuccessStatus(data=_d)