# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe: 

base_info:
    __author__ = PyGo
    __time__ = 2026/8/8 11:58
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
from typing import Annotated, Literal, Optional

from fastapi import APIRouter, Body, Depends, File, Form, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from deploy.curd.database import get_session
from deploy.service.tool.office.pdf2word import ToolOfficePdf2WordService
from deploy.utils.status import Status
from deploy.utils.depend import (
    pageable_params,
    auth_token_rtx,
    depend_token_rtx,
    md5_params,
)
from deploy.schema.po.x import RequestMd5Models
from deploy.schema.po.tool_office_pdf2word import Pdf2WordStartModel


router: APIRouter = APIRouter(prefix="/tool/office", tags=["工具->文档工具->PDF转WORD"])
spec_router: APIRouter = APIRouter(prefix="/api", tags=["工具->文档工具->PDF转WORD开放接口"])


def get_service(db: AsyncSession = Depends(get_session)) -> ToolOfficePdf2WordService:
    return ToolOfficePdf2WordService(db_connection=db)


async def __convert_request(
    service: ToolOfficePdf2WordService,
    rtx_id: str,
    file: UploadFile,
    password: Optional[str],
    mode: bool,
    start: Optional[int],
    end: Optional[int],
    pages: Optional[str],
) -> Status:
    return await service.convert(
        rtx_id=rtx_id,
        file=file,
        password=password,
        mode=mode,
        start=start,
        end=end,
        pages=pages,
    )


def __file_response(path: str, filename: str, kind: str) -> FileResponse:
    return FileResponse(
        path=path,
        filename=filename,
        media_type=("application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                    if kind == "docx" else "application/pdf"),
    )


# - - - - - - - - - - - - 项目现有前端路由 - - - - - - - - - - - -

@router.get("/pdf2word.list", summary="数据列表")
async def pagination(
    params: dict = Depends(pageable_params),
    token_rtx_id: Optional[str] = Depends(auth_token_rtx),
    service: ToolOfficePdf2WordService = Depends(get_service)
) -> Status:
    return await service.pagination(rtx_id=token_rtx_id, params=params)


@router.get("/pdf2word", summary="通过Md5-Id获取单条数据")
async def one(
    md5: str = Depends(md5_params),
    token_rtx_id: Optional[str] = Depends(auth_token_rtx),
    service: ToolOfficePdf2WordService = Depends(get_service)
) -> Status:
    return await service.detail(rtx_id=token_rtx_id, md5=md5)


@router.post("/pdf2word.convert", summary="上传PDF并异步转换")
async def convert(
    file: UploadFile = File(..., description="PDF文件"),
    password: Optional[str] = Form(default=None, description="加密PDF密码"),
    mode: bool = Form(default=True, description="true=页码范围；false=指定页码"),
    start: Optional[int] = Form(default=None, ge=1, description="起始页（1-based，含）"),
    end: Optional[int] = Form(default=None, ge=1, description="结束页（1-based，含）"),
    pages: Optional[str] = Form(default=None, description="指定页码，如 1,3-5"),
    token_rtx_id: str = Depends(depend_token_rtx),
    service: ToolOfficePdf2WordService = Depends(get_service)
) -> Status:
    return await __convert_request(service, token_rtx_id, file, password, mode, start, end, pages)


@router.post("/pdf2word.config", summary="保存转换配置（不启动转换）")
async def config(
    params: Annotated[Pdf2WordStartModel, Body()],
    token_rtx_id: str = Depends(depend_token_rtx),
    service: ToolOfficePdf2WordService = Depends(get_service)
) -> Status:
    return await service.configure(rtx_id=token_rtx_id, params=params.model_dump())


@router.post("/pdf2word.start", summary="启动已上传PDF的转换")
async def start(
    params: Annotated[Pdf2WordStartModel, Body()],
    token_rtx_id: str = Depends(depend_token_rtx),
    service: ToolOfficePdf2WordService = Depends(get_service)
) -> Status:
    return await service.start(rtx_id=token_rtx_id, params=params.model_dump())


@router.get("/pdf2word.task", summary="转换任务进度")
async def task(
    md5: str = Depends(md5_params),
    token_rtx_id: Optional[str] = Depends(auth_token_rtx),
    service: ToolOfficePdf2WordService = Depends(get_service)
) -> Status:
    return await service.task(rtx_id=token_rtx_id, md5=md5)


@router.get("/pdf2word.download", summary="下载原始PDF或转换结果")
async def download(
    md5: str = Depends(md5_params),
    kind: Literal["docx", "source"] = Query(default="docx", description="docx=转换结果；source=原始PDF"),
    token_rtx_id: Optional[str] = Depends(auth_token_rtx),
    service: ToolOfficePdf2WordService = Depends(get_service)
):
    ok, result = await service.download_result(rtx_id=token_rtx_id, md5=md5, kind=kind)
    if not ok:
        return result
    path, filename = result
    return __file_response(path, filename, kind)


@router.delete("/pdf2word.soft", summary="单条软删除")
async def delete_soft(
    md5: str = Depends(md5_params),
    token_rtx_id: str = Depends(depend_token_rtx),
    service: ToolOfficePdf2WordService = Depends(get_service)
) -> Status:
    return await service.delete_soft(rtx_id=token_rtx_id, md5=md5)


@router.put("/pdf2word.batch.soft", summary="批量软删除")
async def batch_delete_soft(
    params: Annotated[RequestMd5Models, Body()],
    token_rtx_id: str = Depends(depend_token_rtx),
    service: ToolOfficePdf2WordService = Depends(get_service)
) -> Status:
    return await service.batch_delete_soft(
        rtx_id=token_rtx_id,
        md5_list=params.model_dump().get("md5") or [],
    )


# - - - - - - - - - - - - 规格约定路由 - - - - - - - - - - - -

@spec_router.post("/convert", summary="[PDF转WORD]上传并转换")
async def spec_convert(
    file: UploadFile = File(..., description="PDF文件"),
    password: Optional[str] = Form(default=None, description="加密PDF密码"),
    mode: bool = Form(default=True, description="true=页码范围；false=指定页码"),
    start: Optional[int] = Form(default=None, ge=1, description="起始页（1-based，含）"),
    end: Optional[int] = Form(default=None, ge=1, description="结束页（1-based，含）"),
    pages: Optional[str] = Form(default=None, description="指定页码，如 1,3-5"),
    token_rtx_id: str = Depends(depend_token_rtx),
    service: ToolOfficePdf2WordService = Depends(get_service)
) -> Status:
    return await __convert_request(service, token_rtx_id, file, password, mode, start, end, pages)


@spec_router.get("/tasks/{task_id}", summary="[PDF转WORD]查询任务进度")
async def spec_task(
    task_id: str,
    token_rtx_id: Optional[str] = Depends(auth_token_rtx),
    service: ToolOfficePdf2WordService = Depends(get_service)
) -> Status:
    return await service.task(rtx_id=token_rtx_id, md5=task_id)


@spec_router.get("/download/{task_id}", summary="[PDF转WORD]下载转换结果")
async def spec_download(
    task_id: str,
    kind: Literal["docx", "source"] = Query(default="docx", description="docx=转换结果；source=原始PDF"),
    token_rtx_id: Optional[str] = Depends(auth_token_rtx),
    service: ToolOfficePdf2WordService = Depends(get_service)
):
    ok, result = await service.download_result(rtx_id=token_rtx_id, md5=task_id, kind=kind)
    if not ok:
        return result
    path, filename = result
    return __file_response(path, filename, kind)
