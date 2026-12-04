# -*- coding: utf-8 -*-

"""
PDF -> DOCX conversion core.

This module intentionally has no dependency on FastAPI, SQLAlchemy or the project
configuration, so it can be unit-tested and reused outside the Web layer.
"""
from __future__ import annotations

import asyncio
import os
import re
import threading
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable, Optional

try:
    import fitz  # PyMuPDF
except ImportError:  # pragma: no cover - exercised only when dependency missing
    fitz = None

try:
    from pdf2docx import Converter
except ImportError:  # pragma: no cover - exercised only when dependency missing
    Converter = None

try:
    from docx import Document
except ImportError:  # pragma: no cover - exercised only when dependency missing
    Document = None


ProgressCallback = Callable[[int, str], None]


class Pdf2WordErrorCode:
    INVALID_PARAMETER = "PDF_INVALID_PARAMETER"
    FILE_NOT_FOUND = "PDF_FILE_NOT_FOUND"
    CORRUPT = "PDF_CORRUPT"
    PASSWORD_REQUIRED = "PDF_PASSWORD_REQUIRED"
    PASSWORD_INVALID = "PDF_PASSWORD_INVALID"
    PAGE_LIMIT = "PDF_PAGE_LIMIT"
    SCANNED_UNSUPPORTED = "PDF_SCANNED_UNSUPPORTED"
    CONVERSION_FAILED = "PDF_CONVERSION_FAILED"
    TIMEOUT = "PDF_CONVERSION_TIMEOUT"


@dataclass
class Pdf2WordError(Exception):
    """Structured error shared by core, service and API layers."""

    code: str
    message: str
    detail: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        super().__init__(self.message)

    def to_dict(self) -> dict:
        return {"code": self.code, "message": self.message, "detail": self.detail}


@dataclass
class ConversionOptions:
    """User-facing conversion options. Page numbers are 1-based and inclusive."""

    mode: bool = True
    start: Optional[int] = None
    end: Optional[int] = None
    pages: list[int] = field(default_factory=list)
    password: Optional[str] = None
    timeout: int = 300

    def validate(self) -> None:
        if self.pages:
            if any(not isinstance(page, int) or page < 1 for page in self.pages):
                raise Pdf2WordError(
                    code=Pdf2WordErrorCode.INVALID_PARAMETER,
                    message="页码必须是大于0的整数",
                    detail={"field": "pages"},
                )
            if self.start is not None or self.end is not None:
                raise Pdf2WordError(
                    code=Pdf2WordErrorCode.INVALID_PARAMETER,
                    message="指定页码时不能同时传起始页和结束页",
                    detail={"field": "pages"},
                )
            return

        if self.start is not None and self.start < 1:
            raise Pdf2WordError(
                code=Pdf2WordErrorCode.INVALID_PARAMETER,
                message="起始页必须是大于0的整数",
                detail={"field": "start"},
            )
        if self.end is not None and self.end < 1:
            raise Pdf2WordError(
                code=Pdf2WordErrorCode.INVALID_PARAMETER,
                message="结束页必须是大于0的整数",
                detail={"field": "end"},
            )
        if self.start is not None and self.end is not None and self.start > self.end:
            raise Pdf2WordError(
                code=Pdf2WordErrorCode.INVALID_PARAMETER,
                message="结束页不能小于起始页",
                detail={"field": "end", "start": self.start, "end": self.end},
            )
        if self.timeout <= 0:
            raise Pdf2WordError(
                code=Pdf2WordErrorCode.INVALID_PARAMETER,
                message="超时时间必须大于0",
                detail={"field": "timeout"},
            )


@dataclass
class DocumentInfo:
    page_count: int
    text_chars: int
    encrypted: bool
    password_required: bool

    def to_dict(self) -> dict:
        return {
            "pageCount": self.page_count,
            "textChars": self.text_chars,
            "encrypted": self.encrypted,
            "passwordRequired": self.password_required,
        }


_PAGES_RANGE_RE = re.compile(r"^(\d+)\s*-\s*(\d+)$")


def parse_pages(value: str | Iterable[int] | None) -> list[int]:
    """Parse ``1,3-5`` or an iterable of page numbers into a 1-based list."""
    if not value:
        return []
    if isinstance(value, (list, tuple, set)):
        pages = [int(page) for page in value]
    else:
        pages = []
        for part in str(value).replace("，", ",").split(","):
            part = part.strip()
            if not part:
                continue
            range_match = _PAGES_RANGE_RE.match(part)
            if range_match:
                start, end = (int(range_match.group(1)), int(range_match.group(2)))
                if end < start:
                    raise Pdf2WordError(
                        Pdf2WordErrorCode.INVALID_PARAMETER,
                        "页码范围结束值不能小于起始值",
                        {"field": "pages", "value": part},
                    )
                pages.extend(range(start, end + 1))
                continue
            if not part.isdigit():
                raise Pdf2WordError(
                    Pdf2WordErrorCode.INVALID_PARAMETER,
                    "页码格式不正确，示例：1,3-5",
                    {"field": "pages", "value": part},
                )
            pages.append(int(part))
    # Preserve order while de-duplicating.
    return list(dict.fromkeys(pages))


def inspect_pdf(
    path: str | Path,
    password: Optional[str] = None,
    max_pages: int = 200,
    min_text_chars: int = 1,
) -> DocumentInfo:
    """Validate a PDF and reject encrypted/scanned/oversized documents early."""
    if fitz is None:
        raise Pdf2WordError(
            Pdf2WordErrorCode.CONVERSION_FAILED,
            "缺少 PyMuPDF 依赖，无法读取 PDF",
            {"dependency": "pymupdf"},
        )

    pdf_path = Path(path)
    if not pdf_path.is_file():
        raise Pdf2WordError(
            Pdf2WordErrorCode.FILE_NOT_FOUND,
            "PDF文件不存在",
            {"path": str(pdf_path)},
        )

    try:
        document = fitz.open(str(pdf_path))
    except Exception as error:
        raise Pdf2WordError(
            Pdf2WordErrorCode.CORRUPT,
            "PDF文件损坏或格式不正确",
            {"error": str(error)},
        ) from error

    try:
        password_required = bool(document.needs_pass)
        if password_required:
            if not password:
                raise Pdf2WordError(
                    Pdf2WordErrorCode.PASSWORD_REQUIRED,
                    "PDF文件已加密，请输入密码",
                    {"passwordRequired": True},
                )
            authenticated = document.authenticate(password)
            if not authenticated:
                raise Pdf2WordError(
                    Pdf2WordErrorCode.PASSWORD_INVALID,
                    "PDF密码错误",
                    {"passwordRequired": True},
                )

        if document.is_encrypted and not document.is_authenticated:
            raise Pdf2WordError(
                Pdf2WordErrorCode.PASSWORD_REQUIRED,
                "PDF文件已加密，请输入密码",
                {"passwordRequired": True},
            )

        page_count = int(document.page_count)
        if max_pages and page_count > max_pages:
            raise Pdf2WordError(
                Pdf2WordErrorCode.PAGE_LIMIT,
                f"PDF页数超过限制（最多{max_pages}页）",
                {"pageCount": page_count, "maxPages": max_pages},
            )

        text_chars = 0
        for page in document:
            text_chars += len((page.get_text("text") or "").strip())
            if text_chars >= min_text_chars:
                break

        if text_chars < min_text_chars:
            raise Pdf2WordError(
                Pdf2WordErrorCode.SCANNED_UNSUPPORTED,
                "未检测到文本层，扫描件需要先进行OCR识别",
                {"textChars": text_chars, "minTextChars": min_text_chars},
            )

        return DocumentInfo(
            page_count=page_count,
            text_chars=text_chars,
            encrypted=bool(document.is_encrypted),
            password_required=password_required,
        )
    finally:
        document.close()


def convert_sync(
    pdf_path: str | Path,
    output_path: str | Path,
    options: ConversionOptions,
    progress_callback: Optional[ProgressCallback] = None,
    max_pages: int = 200,
    min_text_chars: int = 1,
    cancel_event: Optional[threading.Event] = None,
) -> Path:
    """Convert a text-layer PDF to DOCX and publish the result atomically."""
    options.validate()
    source = Path(pdf_path)
    output = Path(output_path)
    info = inspect_pdf(
        source,
        password=options.password,
        max_pages=max_pages,
        min_text_chars=min_text_chars,
    )

    def report(percent: int, message: str) -> None:
        if progress_callback:
            progress_callback(percent, message)

    if options.pages:
        out_of_range = [page for page in options.pages if page > info.page_count]
        if out_of_range:
            raise Pdf2WordError(
                Pdf2WordErrorCode.INVALID_PARAMETER,
                "指定页码超出PDF页数范围",
                {"pages": out_of_range, "pageCount": info.page_count},
            )

    report(10, "PDF校验完成")
    output.parent.mkdir(parents=True, exist_ok=True)
    temp_output = output.with_name(f".{output.stem}.{uuid.uuid4().hex}.tmp")
    converter = None

    try:
        if Converter is None:
            raise Pdf2WordError(
                Pdf2WordErrorCode.CONVERSION_FAILED,
                "缺少 pdf2docx 依赖，无法转换 PDF",
                {"dependency": "pdf2docx"},
            )

        report(20, "正在转换文档")
        converter = Converter(str(source), password=options.password or "")

        if options.pages:
            kwargs: dict[str, Any] = {"pages": [page - 1 for page in options.pages]}
        else:
            kwargs = {
                "start": (options.start - 1) if options.start else 0,
                "end": options.end if options.end else None,
            }
        converter.convert(docx_filename=str(temp_output), **kwargs)
        converter.close()
        converter = None

        report(90, "正在校验转换结果")
        if cancel_event is not None and cancel_event.is_set():
            raise Pdf2WordError(
                Pdf2WordErrorCode.TIMEOUT,
                "PDF转换已超时",
                {"timeout": options.timeout},
            )
        if not temp_output.is_file() or temp_output.stat().st_size == 0:
            raise Pdf2WordError(
                Pdf2WordErrorCode.CONVERSION_FAILED,
                "转换结果为空",
                {"output": output.name},
            )
        if Document is not None:
            try:
                Document(str(temp_output))
            except Exception as error:
                raise Pdf2WordError(
                    Pdf2WordErrorCode.CONVERSION_FAILED,
                    "转换结果不是有效的DOCX文件",
                    {"error": str(error)},
                ) from error

        os.replace(temp_output, output)
        report(100, "转换完成")
        return output
    except Pdf2WordError:
        raise
    except Exception as error:
        raise Pdf2WordError(
            Pdf2WordErrorCode.CONVERSION_FAILED,
            "PDF转Word失败",
            {"error": str(error), "type": type(error).__name__},
        ) from error
    finally:
        if converter is not None:
            try:
                converter.close()
            except Exception:
                pass
        if temp_output.exists():
            try:
                temp_output.unlink()
            except OSError:
                pass


async def convert_async(
    pdf_path: str | Path,
    output_path: str | Path,
    options: ConversionOptions,
    progress_callback: Optional[ProgressCallback] = None,
    max_pages: int = 200,
    min_text_chars: int = 1,
) -> Path:
    """Run the blocking converter in a worker thread with a hard API timeout.

    The worker thread cannot be killed by ``asyncio``; a cancel event is used so
    it never publishes a partial DOCX when the timeout fires.
    """
    options.validate()
    cancel_event = threading.Event()

    def worker() -> Path:
        return convert_sync(
            pdf_path=pdf_path,
            output_path=output_path,
            options=options,
            progress_callback=progress_callback,
            max_pages=max_pages,
            min_text_chars=min_text_chars,
            cancel_event=cancel_event,
        )

    task = asyncio.create_task(asyncio.to_thread(worker))
    try:
        return await asyncio.wait_for(task, timeout=options.timeout)
    except asyncio.TimeoutError as error:
        cancel_event.set()
        raise Pdf2WordError(
            Pdf2WordErrorCode.TIMEOUT,
            f"PDF转换超时（{options.timeout}秒）",
            {"timeout": options.timeout},
        ) from error
