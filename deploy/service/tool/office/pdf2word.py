# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe: 
    PDF转Word service

base_info:
    __author__ = PyGo
    __time__ = 2026/8/8 12:00
    __version__ = v.1.0.0
    __mail__ = gaoming971366@163.com
    __blog__ = www.pygo2.top
    __project__ = fastslot-api-salary
    __file_name__ = pdf2word.py

usage:
    
design:

reference urls:

python version:
    python3


Enjoy the good life every day！！！
Life is short, I use python.

------------------------------------------------
"""
import asyncio
import hashlib
import json
import os
import threading
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional, Tuple, Union

from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from deploy.config import (
    store_cache,
    store_yun_access, store_yun_secret, store_yun_base, store_yun_space,
    redis_host, redis_port, redis_db, redis_password,
    table_default_null as TABLE_DEFAULT_NULL,
    table_default_db_id as TABLE_DEFAULT_DB_ID
)
from deploy.utils.variable import (
    pdf2word_max_file_size,
    pdf2word_max_pages,
    pdf2word_timeout,
    pdf2word_min_text_chars,
    PDF2WORD_XTCS_KEYS,
)
from deploy.delib.pdf2word import (
    ConversionOptions,
    DocumentInfo,
    Pdf2WordError,
    Pdf2WordErrorCode,
    convert_async,
    inspect_pdf,
    parse_pages,
)
from deploy.curd.database import get_session_context
from deploy.curd.tool_office_pdf import ToolOfficePdfCurd
from deploy.curd.xtb_xtcs import XtbXtcsCurd
from deploy.delib.redis_lib import RedisClientLib
from deploy.delib.store_lib import QiNiuStoreLib
from deploy.schema.dao.tool_office_pdf import ToolOfficePdfModel
from deploy.service.system.config.report import SystemConfigReportService
from deploy.utils.status import Status, SuccessStatus, FailureStatus
from deploy.utils.status_value import (
    StatusCode as status_code,
    StatusMsg as status_msg,
)
from deploy.utils.converter import model_converter_dict, many_model_converter_dict
from deploy.utils.utils import get_now, d2s, md5 as generator_md5, format_redis_key, xtbb_field_id_value
from deploy.schema.dto.tool_office_pdf2word import tool_office_pdf2word_detail_fields
from deploy.utils.enumeration import XtbReportKey
from deploy.utils.exception import ReportNotColumnException


_READ_SIZE = 1024 * 1024
_TASK_STATUS = ("configuring", "pending", "processing", "succeeded", "failed")
_XTCS_REDIS: RedisClientLib = RedisClientLib(host=redis_host, port=redis_port, db=redis_db, password=redis_password)


class _TaskProgressStore:
    """Thread-safe in-process progress cache; durable state lives in MySQL."""

    def __init__(self) -> None:
        self._tasks: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.Lock()

    def start(self, task_id: str) -> None:
        with self._lock:
            self._tasks[task_id] = {
                "transfer": "pending",
                "progress": 0,
                "message": "任务已创建",
            }

    def update(self, task_id: str, **changes: Any) -> None:
        with self._lock:
            current = self._tasks.setdefault(task_id, {})
            current.update(changes)

    def get(self, task_id: str) -> Dict[str, Any]:
        with self._lock:
            return dict(self._tasks.get(task_id, {}))

    def discard(self, task_id: str) -> None:
        with self._lock:
            self._tasks.pop(task_id, None)


pdf2word_task_progress = _TaskProgressStore()


class ToolOfficePdf2WordService:

    def __init__(self, db_connection: AsyncSession):
        self.db: AsyncSession = db_connection
        self.tool_office_pdf_curd: ToolOfficePdfCurd = ToolOfficePdfCurd()
        self.xtcs_curd: XtbXtcsCurd = XtbXtcsCurd()
        self.store_cache: str = store_cache
        self.max_file_size: int = pdf2word_max_file_size
        self.max_pages: int = pdf2word_max_pages
        self.timeout: int = pdf2word_timeout
        self.min_text_chars: int = pdf2word_min_text_chars
        self._limits_loaded: bool = False
        self.qn_store: QiNiuStoreLib = QiNiuStoreLib(
            space_url=store_yun_base,
            space_name=store_yun_space,
            access_key=store_yun_access,
            secret_key=store_yun_secret,
        )
        self.system_config_report_service: SystemConfigReportService = SystemConfigReportService(db_connection=db_connection)

    async def _xtcs_int_value(self, key: str, default: int, multiplier: int = 1) -> int:
        """读取整型系统参数：Redis 缓存 -> 数据库 -> 默认值。

        multiplier 仅作用于系统参数中的值；旧缓存可能已按字节保存，见 _scaled_xtcs_value。
        """
        redis_key = format_redis_key(key=key, type_="xtcs", xtcs_response="int")
        try:
            if _XTCS_REDIS.ping():
                cached = _XTCS_REDIS.get_key(key=redis_key)
                if cached is not None and str(cached).strip().isdigit():
                    value = int(str(cached).strip())
                    if value > 0:
                        return self._scaled_xtcs_value(value, multiplier)
        except Exception:
            pass
        try:
            model = await self.xtcs_curd.get_by_key(db=self.db, key=key, filter_lock=True)
            raw = getattr(model, "value", None) if model else None
            value = int(str(raw).strip()) if raw is not None else 0
            if value > 0:
                try:
                    if _XTCS_REDIS.ping():
                        _XTCS_REDIS.set_key(key=redis_key, value=value)
                except Exception:
                    pass
                return self._scaled_xtcs_value(value, multiplier)
        except (TypeError, ValueError):
            pass
        except Exception:
            pass
        return default

    @staticmethod
    def _scaled_xtcs_value(value: int, multiplier: int) -> int:
        """兼容旧缓存：大于 1MB 的数值视为已按字节保存，不再重复换算。"""
        if multiplier == 1 or value >= 1024 * 1024:
            return value
        return value * multiplier

    async def _ensure_limits(self) -> None:
        """单个请求内只加载一次系统参数，失败时保留配置默认值。"""
        if self._limits_loaded:
            return
        self._limits_loaded = True
        defaults: Dict[str, int] = {
            "max_file_size": pdf2word_max_file_size,
            "max_pages": pdf2word_max_pages,
            "timeout": pdf2word_timeout,
        }
        values: Dict[str, int] = {}
        for name, key in PDF2WORD_XTCS_KEYS.items():
            # UPLOAD-FILE-SIZE-MAX 在系统中按 MB 配置，后端按字节比较，需要换算
            multiplier = 1024 * 1024 if name == "max_file_size" else 1
            values[name] = await self._xtcs_int_value(key, default=defaults[name], multiplier=multiplier)
        self.max_file_size = max(values["max_file_size"], 1)
        self.max_pages = max(values["max_pages"], 1)
        self.timeout = max(values["timeout"], 1)

    def __str__(self):
        return "ToolOfficePdf2WordService class."

    def __repr__(self):
        return self.__str__()

    @staticmethod
    def _status_code_for(error: Pdf2WordError) -> int:
        mapping = {
            Pdf2WordErrorCode.INVALID_PARAMETER: status_code.CODE_401_REQUEST_PARAMETER_ILLEGAL,
            Pdf2WordErrorCode.FILE_NOT_FOUND: status_code.CODE_451_REQUEST_FILE_NOT_EXIST,
            Pdf2WordErrorCode.CORRUPT: status_code.CODE_455_REQUEST_FILE_CONTENT_ERROR,
            Pdf2WordErrorCode.PASSWORD_REQUIRED: status_code.CODE_401_REQUEST_PARAMETER_ILLEGAL,
            Pdf2WordErrorCode.PASSWORD_INVALID: status_code.CODE_401_REQUEST_PARAMETER_ILLEGAL,
            Pdf2WordErrorCode.PAGE_LIMIT: status_code.CODE_405_REQUEST_PARAMETER_EXCEED_LEN_MAX,
            Pdf2WordErrorCode.SCANNED_UNSUPPORTED: status_code.CODE_455_REQUEST_FILE_CONTENT_ERROR,
            Pdf2WordErrorCode.CONVERSION_FAILED: status_code.CODE_455_REQUEST_FILE_CONTENT_ERROR,
            Pdf2WordErrorCode.TIMEOUT: status_code.CODE_900_SERVER_API_EXCEPTION,
        }
        return mapping.get(error.code, status_code.CODE_900_SERVER_API_EXCEPTION).value

    @classmethod
    def _failure(cls, error: Pdf2WordError) -> FailureStatus:
        return FailureStatus(
            code=cls._status_code_for(error),
            message=error.message,
            data={"detail": error.to_dict()},
        )

    async def __valid_model_by_md5(
            self,
            md5_id: Optional[str],
            rtx_id: Optional[str] = None,
            status_check: bool = True,
            response_type: Literal["dict", "model"] = "model",
            fields: Union[List, None] = tool_office_pdf2word_detail_fields,
    ) -> Tuple[bool, Any]:
        if not md5_id:
            return False, FailureStatus(
                code=status_code.CODE_4002_REQUEST_PARAMETER_MISS_MD5.value,
                message="缺少md5参数")

        model: Optional[ToolOfficePdfModel] = await self.tool_office_pdf_curd.get_by_md5(
            db=self.db, md5=md5_id, rtx_id=rtx_id)
        if not model:
            return False, FailureStatus(code=status_code.CODE_501_DATA_NOT_EXIST.value)
        if rtx_id and getattr(model, "create_rtx", None) != rtx_id:
            return False, FailureStatus(code=status_code.CODE_504_DATA_AUTH_NOT_EDIT.value)
        if status_check and getattr(model, "status", False):
            return False, FailureStatus(code=status_code.CODE_503_DATA_DELETE_NOT_EDIT.value)

        if response_type == "model":
            return True, model
        return True, await model_converter_dict(
            model=model, fields=fields, default_value="")

    @staticmethod
    def _parse_error_detail(value: Any) -> Any:
        if not value:
            return None
        if isinstance(value, str):
            try:
                return json.loads(value)
            except (TypeError, ValueError):
                return value
        return value

    @classmethod
    def _merge_progress(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        if not data:
            return data
        task_id = str(data.get("md5") or "")
        cached = pdf2word_task_progress.get(task_id) if task_id else {}
        result = dict(data)
        if cached.get("transfer") in _TASK_STATUS:
            result["transfer"] = cached["transfer"]
        if isinstance(cached.get("progress"), int):
            result["progress"] = cached["progress"]
        if cached.get("message"):
            result["message"] = cached["message"]
        error_detail = cls._parse_error_detail(result.get("errorDetail"))
        if error_detail:
            result["errorDetail"] = error_detail
        return result

    def _validate_page_range(
            self,
            options: ConversionOptions,
            page_count: Any,
    ) -> Optional[FailureStatus]:
        try:
            count = int(page_count)
        except (TypeError, ValueError):
            return None
        out_of_range = [page for page in options.pages if page > count]
        if options.end and options.end > count:
            out_of_range.append(options.end)
        if out_of_range:
            return self._failure(Pdf2WordError(
                Pdf2WordErrorCode.INVALID_PARAMETER,
                "页码超出PDF页数范围",
                {"pages": out_of_range, "pageCount": count},
            ))
        return None

    @staticmethod
    def _model_options(model: ToolOfficePdfModel) -> Dict[str, Any]:
        """Return saved options in the shape used by ConversionOptions."""
        mode = bool(getattr(model, "mode", True))
        start = getattr(model, "start", None)
        end = getattr(model, "end", None)
        pages = getattr(model, "pages", "") or ""
        if mode:
            return {"mode": True, "start": start, "end": end, "pages": ""}
        return {"mode": False, "start": None, "end": None, "pages": pages}

    async def pagination(self, rtx_id: Optional[str], params: Dict) -> Status:
        models: List[ToolOfficePdfModel] | None = await self.tool_office_pdf_curd.pagination(
            db=self.db,
            offset=params.get("offset"),
            limit=params.get("limit"),
            rtx_id=rtx_id,
            content=params.get("content")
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
            xtbb=XtbReportKey.ToolOfficeP2W.value,
            type_="list",
            is_md5=True,
            is_org_file_url=True,
            is_transfer_file_url=True
        )
        if not fields:
            return FailureStatus(code=status_code.CODE_102_SUCCESS_NO_COLUMN.value, data=_default_data)

        data: List = await many_model_converter_dict(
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
            "total": await self.tool_office_pdf_curd.count(
                db=self.db, rtx_id=rtx_id, content=params.get("content")),
        }
        return SuccessStatus(data=result)

    async def detail(self, rtx_id: Optional[str], md5: str) -> Status:
        flag, data = await self.__valid_model_by_md5(
            md5_id=md5, rtx_id=rtx_id, status_check=False, response_type="dict")
        return SuccessStatus(data=self._merge_progress(data)) if flag else data

    async def task(self, rtx_id: Optional[str], md5: str) -> Status:
        return await self.detail(rtx_id=rtx_id, md5=md5)

    @staticmethod
    def _paths(task_id: str, date_dir: str, file_name: str) -> Tuple[Path, Path]:
        store_dir = Path(store_cache) / date_dir
        saved_name = Path(str(file_name)).name if file_name else ""
        source_path = store_dir / saved_name if saved_name else store_dir / f"{task_id}.pdf"
        return source_path, source_path.with_suffix(".docx")

    @classmethod
    def _model_paths(
            cls,
            model: ToolOfficePdfModel,
            md5: Optional[str] = None,
    ) -> Tuple[Path, Path]:
        """重建任务对应的本地 PDF/DOCX 路径，优先使用已保存的本地路径。"""
        raw_path = getattr(model, "file_local_url", "")
        task_id = str(md5 or getattr(model, "md5", "") or "")
        if raw_path:
            source_path = Path(str(raw_path)).with_suffix(".pdf")
        else:
            create_time = getattr(model, "create_time", None)
            date_dir = create_time.strftime("%Y%m%d") if isinstance(create_time, datetime) \
                else get_now(format_="%Y%m%d")
            saved_name = str(getattr(model, "store_name", "") or getattr(model, "name", "") or "")
            source_path, _ = cls._paths(task_id, date_dir, saved_name)
        return source_path, source_path.with_suffix(".docx")

    async def _store_upload(self, store_name: str, local_path: Path) -> Tuple[bool, Any]:
        """上传本地文件到七牛云，成功时返回相对存储路径（对象 key）。"""
        result = await self.qn_store.upload(store_name=store_name, local_file=str(local_path))
        if result.get("code") != 100:
            return False, result.get("message") or "文件云存储上传失败"
        return True, store_name

    async def _prepare_upload(
            self,
            rtx_id: str,
            file: UploadFile,
            password: Optional[str] = None,
    ) -> Tuple[bool, Any]:
        await self._ensure_limits()
        file_name = getattr(file, "filename", "") or ""
        if Path(file_name).suffix.lower() != ".pdf":
            return False, FailureStatus(
                code=status_code.CODE_454_REQUEST_FILE_NOT_SUPPORT.value,
                message="仅支持.pdf格式文件",
                data={"detail": {"code": Pdf2WordErrorCode.INVALID_PARAMETER, "field": "file"}},
            )

        now = datetime.now()
        date_dir = get_now(format_="%Y%m%d")
        task_id = generator_md5(v=f"{file_name}-{d2s(now)}-{rtx_id}-{uuid.uuid4().hex}")
        source_name = Path(file_name).name
        stem, suffix = os.path.splitext(source_name)
        source_path, output_path = self._paths(task_id, date_dir, source_name)
        if source_path.exists():
            # 与 uploadUtils.upload 一致：同名文件已存在时追加时间戳，保留多份文件
            source_name = f"{stem}-{d2s(now, '%Y-%m-%d-%H-%M-%S')}{suffix}"
            source_path, output_path = self._paths(task_id, date_dir, source_name)
        temp_source = source_path.with_name(f".{task_id}.upload.tmp")
        source_path.parent.mkdir(parents=True, exist_ok=True)

        digest = hashlib.md5()
        file_size = 0
        try:
            with open(temp_source, "wb") as writer:
                while chunk := await file.read(_READ_SIZE):
                    file_size += len(chunk)
                    if file_size > self.max_file_size:
                        raise Pdf2WordError(
                            Pdf2WordErrorCode.INVALID_PARAMETER,
                            f"PDF文件超过大小限制（最多{self.max_file_size // (1024 * 1024)}MB）",
                            {"fileSize": file_size, "maxFileSize": self.max_file_size},
                        )
                    digest.update(chunk)
                    writer.write(chunk)
            if file_size == 0:
                raise Pdf2WordError(
                    Pdf2WordErrorCode.INVALID_PARAMETER,
                    "上传文件内容为空",
                    {"fileSize": 0},
                )
            info: DocumentInfo = inspect_pdf(
                temp_source,
                password=password,
                max_pages=self.max_pages,
                min_text_chars=self.min_text_chars,
            )
            os.replace(temp_source, source_path)
            file_store_url = f"{date_dir}/{source_path.name}"
            uploaded, upload_result = await self._store_upload(
                store_name=file_store_url, local_path=source_path)
            if not uploaded:
                self._unlink(source_path)
                return False, FailureStatus(
                    code=status_code.CODE_457_REQUEST_FILE_YUN_STORE_FAILURE.value,
                    message=str(upload_result),
                    data={"detail": {"code": Pdf2WordErrorCode.CONVERSION_FAILED, "storeName": file_store_url}},
                )
        except Pdf2WordError as error:
            self._unlink(temp_source)
            return False, self._failure(error)
        except Exception as error:
            self._unlink(temp_source)
            return False, FailureStatus(
                code=status_code.CODE_456_REQUEST_FILE_LOCAL_STORE_FAILURE.value,
                message=f"文件本地存储失败：{error}",
                data={"detail": {"code": Pdf2WordErrorCode.CONVERSION_FAILED, "error": str(error)}},
            )

        return True, {
            "file_name": source_path.name,
            "now": now,
            "date_dir": date_dir,
            "task_id": task_id,
            "source_path": source_path,
            "output_path": output_path,
            "info": info,
            "file_size": file_size,
            "digest": digest,
            "file_store_url": file_store_url,
        }

    async def _create_task_row(
            self,
            rtx_id: str,
            payload: Dict,
            options: ConversionOptions,
            transfer: str,
    ) -> Tuple[bool, Any]:
        task_id = payload["task_id"]
        source_path = payload["source_path"]
        output_path = payload["output_path"]
        try:
            model: ToolOfficePdfModel = await self.tool_office_pdf_curd.new_model()
            file_name = payload["file_name"]
            model.md5 = task_id
            model.name = Path(file_name).name[:100]
            model.store_name = payload["file_store_url"]
            model.transfer_name = output_path.name[:100]
            model.transfer_time = None
            model.file_local_url = str(source_path)[:150]
            model.file_store_url = payload["file_store_url"]
            model.file_transfer_url = f"{payload['date_dir']}/{output_path.name}"
            model.mode = options.mode
            model.start = options.start
            model.end = options.end
            model.pages = ",".join(str(page) for page in options.pages) if options.pages else ""
            model.transfer = transfer
            model.progress = 0
            model.error_code = None
            model.error_message = None
            model.error_detail = None
            model.page_count = payload["info"].page_count
            model.file_size = payload["file_size"]
            model.source_md5 = payload["digest"].hexdigest()
            model.create_rtx = rtx_id
            model.create_time = payload["now"]
            model.status = False
            await self.tool_office_pdf_curd.add(db=self.db, model=model)
            # Commit before responding so an immediate task-status poll sees the row.
            await self.db.commit()
            return True, None
        except Exception as error:
            self._unlink(source_path)
            self._unlink(output_path)
            return False, FailureStatus(
                code=status_code.CODE_462_REQUEST_FILE_STORE_DB_FAILURE.value,
                message=f"转换任务记录创建失败：{error}",
                data={"detail": {"code": Pdf2WordErrorCode.CONVERSION_FAILED, "error": str(error)}},
            )

    async def convert(
            self,
            rtx_id: str,
            file: UploadFile,
            password: Optional[str] = None,
            mode: bool = True,
            start: Optional[int] = None,
            end: Optional[int] = None,
            pages: Optional[str] = None,
    ) -> Status:
        await self._ensure_limits()
        try:
            options = ConversionOptions(
                mode=bool(mode),
                start=start,
                end=end,
                pages=parse_pages(pages),
                password=password or None,
                timeout=self.timeout,
            )
            options.validate()
        except Pdf2WordError as error:
            return self._failure(error)

        ok, payload = await self._prepare_upload(rtx_id=rtx_id, file=file, password=options.password)
        if not ok:
            return payload
        ok, failure = await self._create_task_row(
            rtx_id=rtx_id, payload=payload, options=options, transfer="pending")
        if not ok:
            return failure

        task_id = payload["task_id"]
        pdf2word_task_progress.start(task_id)
        asyncio.create_task(self._run_conversion(
            task_id=task_id,
            source_path=payload["source_path"],
            output_path=payload["output_path"],
            options=options,
        ))
        return SuccessStatus(data={
            "taskId": task_id,
            "md5": task_id,
            "transfer": "pending",
            "progress": 0,
            "pageCount": payload["info"].page_count,
            "fileSize": payload["file_size"],
        })

    async def upload_pending(self, rtx_id: str, file_: UploadFile) -> Status:
        """Upload a PDF through the generic upload dialog without converting it yet."""
        ok, payload = await self._prepare_upload(rtx_id=rtx_id, file=file_, password=None)
        if not ok:
            return payload
        ok, failure = await self._create_task_row(
            rtx_id=rtx_id,
            payload=payload,
            options=ConversionOptions(mode=True, timeout=self.timeout),
            transfer="configuring",
        )
        if not ok:
            return failure

        task_id = payload["task_id"]
        pdf2word_task_progress.start(task_id)
        pdf2word_task_progress.update(
            task_id, transfer="configuring", progress=0, message="等待配置转换页码")
        return SuccessStatus(data={
            "taskId": task_id,
            "md5": task_id,
            "transfer": "configuring",
            "progress": 0,
            "pageCount": payload["info"].page_count,
            "fileSize": payload["file_size"],
        })

    async def configure(self, rtx_id: str, params: Dict) -> Status:
        """Save per-file conversion settings without starting the task."""
        await self._ensure_limits()
        md5 = params.get("md5")
        flag, model = await self.__valid_model_by_md5(
            md5_id=md5, rtx_id=rtx_id, status_check=True, response_type="model")
        if not flag:
            return model

        if getattr(model, "transfer", "configuring") not in ("configuring", "pending", "failed"):
            return FailureStatus(
                code=status_code.CODE_503_DATA_DELETE_NOT_EDIT.value,
                message="当前任务状态不允许修改配置",
                data={"detail": {"code": Pdf2WordErrorCode.INVALID_PARAMETER, "taskId": md5}},
            )

        saved = self._model_options(model)
        mode = bool(params["mode"]) if params.get("mode") is not None else saved["mode"]
        if mode:
            start = params.get("start") if "start" in params else saved["start"]
            end = params.get("end") if "end" in params else saved["end"]
            pages_value = ""
        else:
            start = end = None
            pages_value = params.get("pages") if "pages" in params else saved["pages"]
            if not pages_value:
                return self._failure(Pdf2WordError(
                    Pdf2WordErrorCode.INVALID_PARAMETER,
                    "请填写需要转换的页码，例如 1,3-5",
                    {"field": "pages"},
                ))

        try:
            options = ConversionOptions(
                mode=mode,
                start=start,
                end=end,
                pages=parse_pages(pages_value),
                password=None,
                timeout=self.timeout,
            )
            options.validate()
        except Pdf2WordError as error:
            return self._failure(error)

        range_failure = self._validate_page_range(
            options, getattr(model, "page_count", None))
        if range_failure:
            return range_failure

        now = datetime.now()
        model.mode = options.mode
        model.start = options.start
        model.end = options.end
        model.pages = ",".join(str(page) for page in options.pages) if options.pages else ""
        model.update_rtx = rtx_id
        model.update_time = now
        await self.tool_office_pdf_curd.update(db=self.db, model=model)
        await self.db.commit()

        if getattr(model, "transfer", "") == "configuring":
            pdf2word_task_progress.update(
                str(md5), transfer="configuring", progress=0, message="配置已保存，等待开始转换")
        return SuccessStatus(data={
            "taskId": md5,
            "md5": md5,
            "mode": options.mode,
            "start": options.start,
            "end": options.end,
            "pages": model.pages,
        })

    async def start(self, rtx_id: str, params: Dict) -> Status:
        """Start conversion for a task, using saved settings when omitted."""
        await self._ensure_limits()
        md5 = params.get("md5")
        flag, model = await self.__valid_model_by_md5(
            md5_id=md5, rtx_id=rtx_id, status_check=True, response_type="model")
        if not flag:
            return model

        if getattr(model, "transfer", "pending") not in ("configuring", "pending", "failed"):
            return FailureStatus(
                code=status_code.CODE_503_DATA_DELETE_NOT_EDIT.value,
                message="当前任务状态不允许启动转换",
                data={"detail": {"code": Pdf2WordErrorCode.INVALID_PARAMETER, "taskId": md5}},
            )

        saved = self._model_options(model)
        requested_mode = params.get("mode")
        mode = bool(requested_mode) if requested_mode is not None else saved["mode"]
        if mode:
            start = params.get("start") if params.get("start") is not None else saved["start"]
            end = params.get("end") if params.get("end") is not None else saved["end"]
            pages_value = None
        else:
            start = end = None
            pages_value = params.get("pages") or saved["pages"]

        try:
            options = ConversionOptions(
                mode=mode,
                start=start,
                end=end,
                pages=parse_pages(pages_value),
                password=params.get("password") or None,
                timeout=self.timeout,
            )
            options.validate()
        except Pdf2WordError as error:
            return self._failure(error)

        range_failure = self._validate_page_range(
            options, getattr(model, "page_count", None))
        if range_failure:
            return range_failure

        source_path, output_path = self._model_paths(model, md5=md5)
        if not source_path.is_file():
            return FailureStatus(code=status_code.CODE_451_REQUEST_FILE_NOT_EXIST.value)

        now = datetime.now()
        model.mode = options.mode
        model.start = options.start
        model.end = options.end
        model.pages = ",".join(str(page) for page in options.pages) if options.pages else ""
        model.transfer = "pending"
        model.progress = 0
        model.error_code = None
        model.error_message = None
        model.error_detail = None
        model.update_rtx = rtx_id
        model.update_time = now
        await self.tool_office_pdf_curd.update(db=self.db, model=model)
        await self.db.commit()

        pdf2word_task_progress.start(md5)
        asyncio.create_task(self._run_conversion(
            task_id=md5,
            source_path=source_path,
            output_path=output_path,
            options=options,
        ))
        return SuccessStatus(data={
            "taskId": md5,
            "md5": md5,
            "transfer": "pending",
            "progress": 0,
        })

    async def _update_task_row(self, task_id: str, **changes: Any) -> None:
        async with get_session_context() as db:
            curd = ToolOfficePdfCurd()
            model = await curd.get_by_md5(db=db, md5=task_id, include_deleted=True)
            if not model:
                return
            for key, value in changes.items():
                if hasattr(model, key):
                    setattr(model, key, value)
            await curd.update(db=db, model=model)
            await db.commit()

    async def _run_conversion(
            self,
            task_id: str,
            source_path: Path,
            output_path: Path,
            options: ConversionOptions,
    ) -> None:
        await self._ensure_limits()
        pdf2word_task_progress.update(
            task_id, transfer="processing", progress=10, message="正在转换文档")
        try:
            await self._update_task_row(
                task_id,
                transfer="processing",
                progress=10,
                error_code=None,
                error_message=None,
                error_detail=None,
            )
        except Exception:
            pass

        def report(percent: int, message: str) -> None:
            pdf2word_task_progress.update(task_id, progress=percent, message=message)

        try:
            await convert_async(
                pdf_path=source_path,
                output_path=output_path,
                options=options,
                progress_callback=report,
                max_pages=self.max_pages,
                min_text_chars=self.min_text_chars,
            )
            finished_at = datetime.now()
            file_transfer_url = f"{source_path.parent.name}/{output_path.name}"
            uploaded, upload_result = await self._store_upload(
                store_name=file_transfer_url, local_path=output_path)
            if not uploaded:
                raise Pdf2WordError(
                    Pdf2WordErrorCode.CONVERSION_FAILED,
                    str(upload_result),
                    {"storeName": file_transfer_url},
                )
            await self._update_task_row(
                task_id,
                transfer="succeeded",
                progress=100,
                transfer_time=finished_at,
                update_time=finished_at,
                file_transfer_url=file_transfer_url,
                error_code=None,
                error_message=None,
                error_detail=None,
            )
            pdf2word_task_progress.update(
                task_id, transfer="succeeded", progress=100, message="转换完成")
        except Exception as error:
            self._unlink(output_path)
            if isinstance(error, Pdf2WordError):
                failure = error
            else:
                failure = Pdf2WordError(
                    code=Pdf2WordErrorCode.CONVERSION_FAILED,
                    message="PDF转Word失败",
                    detail={"type": type(error).__name__, "error": str(error)},
                )
            detail = failure.to_dict()
            try:
                await self._update_task_row(
                    task_id,
                    transfer="failed",
                    transfer_time=None,
                    error_code=failure.code,
                    error_message=failure.message,
                    error_detail=json.dumps(failure.detail, ensure_ascii=False),
                    update_time=datetime.now(),
                )
            except Exception:
                pass
            pdf2word_task_progress.update(
                task_id,
                transfer="failed",
                progress=0,
                message=failure.message,
                error=detail,
            )

    @staticmethod
    def _unlink(path: str | Path | None) -> None:
        if not path:
            return
        try:
            candidate = Path(str(path))
            if candidate.is_file():
                candidate.unlink()
        except OSError:
            pass

    async def delete_soft(self, rtx_id: Optional[str], md5: str) -> Status:
        flag, model = await self.__valid_model_by_md5(
            md5_id=md5, rtx_id=rtx_id, status_check=True, response_type="model")
        if not flag:
            return model

        now = datetime.now()
        model.status = True
        model.delete_rtx = rtx_id
        model.delete_time = now
        model.update_rtx = rtx_id
        model.update_time = now
        await self.tool_office_pdf_curd.update(db=self.db, model=model)
        await self.db.commit()
        pdf2word_task_progress.discard(md5)
        source_path, output_path = self._model_paths(model, md5=md5)
        self._unlink(source_path)
        self._unlink(output_path)
        return SuccessStatus()

    async def batch_delete_soft(self, rtx_id: Optional[str], md5_list: List[str]) -> Status:
        if not md5_list:
            return FailureStatus(code=status_code.CODE_400_REQUEST_PARAMETER_MISS.value)
        query_count: int = await self.tool_office_pdf_curd.count_by_md5_list(
            db=self.db, md5_list=md5_list, rtx_id=rtx_id)
        if not query_count:
            return FailureStatus(code=status_code.CODE_501_DATA_NOT_EXIST.value)

        model_list: List[ToolOfficePdfModel] = []
        for md5 in md5_list:
            model = await self.tool_office_pdf_curd.get_by_md5(
                db=self.db, md5=md5, rtx_id=rtx_id)
            if model:
                model_list.append(model)

        await self.tool_office_pdf_curd.batch_soft_delete_update(
            db=self.db, md5_list=md5_list, rtx_id=rtx_id or "", owner_rtx=rtx_id)
        await self.db.commit()
        for md5 in md5_list:
            pdf2word_task_progress.discard(md5)
        for model in model_list:
            md5 = str(getattr(model, "md5", "") or "")
            source_path, output_path = self._model_paths(model, md5=md5)
            self._unlink(source_path)
            self._unlink(output_path)
        request_count = len(set(md5_list))
        return SuccessStatus() if query_count == request_count else FailureStatus(
            code=status_code.CODE_508_DATA_PART_DELETE.value,
            message=f"总数{request_count}，成功删除{query_count}，查询失败{request_count - query_count}",
        )

    async def download_list(self, rtx_id: Optional[str], params: Dict) -> List:
        models = await self.tool_office_pdf_curd.download(
            db=self.db, params=params, rtx_id=rtx_id)
        return [await model_converter_dict(
            model=model,
            fields=tool_office_pdf2word_list_fields,
            default_value="",
        ) for model in models if model]

    async def download(self, rtx_id: str, params: dict) -> List:
            models = await self.tool_office_pdf_cur.download(db=self.db, params=params)
            fields: Dict = await self.system_config_report_service.report_column_by_xtbb(
                rtx_id=rtx_id,
                xtbb=XtbReportKey.ToolOfficeP2W.value,
                type_="export",
                is_md5=False
            )
            if not fields:
                raise ReportNotColumnException(detail="[系统表-角色表]未配置导出表头")

            __auto_id_name: Any = xtbb_field_id_value(options=fields.get("column"))
            data: List = await many_model_converter_dict(
                models=models,
                fields=fields.get("column"),
                default_value=TABLE_DEFAULT_NULL,
                auto_id=fields.get("id_auto"),
                auto_id_name=__auto_id_name if __auto_id_name else TABLE_DEFAULT_DB_ID,
                auto_id_value=1,
            )

            return data