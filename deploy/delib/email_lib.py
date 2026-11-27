# -*- coding: utf-8 -*-

"""
------------------------------------------------

describe:
    SMTP 邮件发送封装

base_info:
    __author__ = PyGo
    __time__ = 2026/11/23 10:00
    __version__ = v.1.0.0
    __project__ = fastslot-api-salary
    __file_name__ = email_lib.py

python version:
    python3

------------------------------------------------
"""
import re
import smtplib
import ssl
from email.header import Header
from email.mime.text import MIMEText
from email.utils import formataddr
from typing import Any, Dict, Optional, Tuple

from deploy.utils.logger import logger as LOG


_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class EmailLib:
    """轻量 SMTP 客户端，按单个收件人发送以便统计成功/失败名单"""

    def __init__(self, smtp_server: str, password: str, sender: str):
        host, port = self.__parse_server(smtp_server)
        self.host: str = host
        self.port: int = port
        self.password: str = password or ""
        self.sender: str = sender or ""
        self.server: Optional[smtplib.SMTP] = None

    @staticmethod
    def __parse_server(value: str) -> Tuple[str, int]:
        raw = (value or "").strip()
        if ":" in raw:
            host, _, port_text = raw.rpartition(":")
            try:
                return host.strip(), int(port_text.strip())
            except Exception:
                return host.strip(), 465
        return raw, 465

    def connect(self) -> bool:
        if not self.host or not self.sender or not self.password:
            return False
        try:
            if self.port == 465:
                self.server = smtplib.SMTP_SSL(
                    self.host, self.port, timeout=30, context=ssl.create_default_context())
            else:
                self.server = smtplib.SMTP(self.host, self.port, timeout=30)
                self.server.starttls(context=ssl.create_default_context())
            self.server.login(self.sender, self.password)
            return True
        except Exception as e:
            LOG.error(f"[EmailLib]SMTP连接失败：{e}")
            self.close()
            return False

    @property
    def connected(self) -> bool:
        return self.server is not None

    def send_mail(self, to: str, subject: str, html: str) -> bool:
        recipient = (to or "").strip()
        if not _EMAIL_RE.match(recipient):
            LOG.warning(f"[EmailLib]收件邮箱格式不正确：{recipient}")
            return False
        if not self.server:
            return False
        try:
            message = MIMEText(html or "", "html", "utf-8")
            message["From"] = formataddr((str(Header("工资通知", "utf-8")), self.sender))
            message["To"] = recipient
            message["Subject"] = Header(subject or "工资通知", "utf-8")
            self.server.sendmail(self.sender, [recipient], message.as_string())
            return True
        except Exception as e:
            LOG.error(f"[EmailLib]邮件发送失败：to={recipient}, error={e}")
            return False

    def close(self) -> None:
        if not self.server:
            return
        try:
            self.server.quit()
        except Exception:
            try:
                self.server.close()
            except Exception:
                pass
        finally:
            self.server = None

    @staticmethod
    def __title_tag(title_level: str) -> str:
        matched = re.match(r"^#+", str(title_level or ""))
        level = len(matched.group(0)) if matched else 3
        return f"h{min(max(level, 1), 6)}"

    @staticmethod
    def __cell_style(
        width: int, height: int, background: str = "", font_size: int = 12, bold: bool = False
    ) -> str:
        style = (
            "padding:4px 8px;border:1px solid #e6e6e6;"
            f"width:{width}px;height:{height}px;box-sizing:border-box;"
            f"font-size:{font_size}px;font-weight:{'bold' if bold else 'normal'};"
            "vertical-align:middle;word-break:break-all;"
        )
        if background:
            style += f"background:{background};"
        return style

    @staticmethod
    def build_html(
        title: str,
        content: Dict,
        title_level: str = "###",
        table_direction: str = "ROW",
        cell_width: int = 120,
        cell_height: int = 32,
        label_bold: bool = False,
        content_font_size: int = 12,
        ending_font_size: int = 12,
        ending: str = ""
    ) -> str:
        try:
            width = int(cell_width)
        except (TypeError, ValueError):
            width = 120
        try:
            height = int(cell_height)
        except (TypeError, ValueError):
            height = 32
        width = min(max(width, 40), 400)
        height = min(max(height, 20), 120)

        def _font_size(value: Any, default: int) -> int:
            try:
                return min(max(int(value), 10), 24)
            except (TypeError, ValueError):
                return default

        content_size = _font_size(content_font_size, 12)
        ending_size = _font_size(ending_font_size, 12)

        items: list = []
        for key, value in (content or {}).items():
            if key in ("id", "id_", "邮箱", "email", "Email") or value in (None, ""):
                continue
            if isinstance(value, float):
                value = round(value, 2)
            items.append((str(key), str(value).replace("\n", "<br/>")))

        if not items:
            body = (
                f'<tr><td colspan="2" style="padding:10px;color:#999;font-size:{content_size}px;">无内容</td></tr>'
            )
        elif str(table_direction or "ROW") == "ROW":
            headers = "".join(
                f'<th style="{EmailLib.__cell_style(width, height, "#f7f7f7", content_size, label_bold)};color:#666;">{key}</th>'
                for key, _ in items
            )
            values = "".join(
                f'<td style="{EmailLib.__cell_style(width, height, "", content_size)};color:#333;">{text}</td>'
                for _, text in items
            )
            body = f'<thead><tr>{headers}</tr></thead><tbody><tr>{values}</tr></tbody>'
        else:
            rows = "".join(
                '<tr>'
                f'<td style="{EmailLib.__cell_style(width, height, "#f7f7f7", content_size, label_bold)};color:#666;">{key}</td>'
                f'<td style="{EmailLib.__cell_style(width, height, "", content_size)};color:#333;">{text}</td>'
                '</tr>'
                for key, text in items
            )
            body = rows

        title_tag = EmailLib.__title_tag(title_level)
        ending_html = ""
        if ending:
            ending_text = str(ending).replace("\n", "<br/>")
            ending_html = (
                f'<p style="color:#666;font-size:{ending_size}px;margin:12px 0 0;">{ending_text}</p>'
            )
        return (
            '<div style="font-family:Arial,\'Microsoft YaHei\';font-size:14px;color:#333;">'
            f'<{title_tag} style="margin:0 0 12px;">{title}</{title_tag}>'
            '<div style="overflow-x:auto;">'
            f'<table style="border-collapse:collapse;max-width:100%;">{body}</table>'
            '</div>'
            f'{ending_html}'
            '<p style="color:#999;font-size:12px;margin-top:12px;">本邮件由系统自动发送，请勿直接回复。</p>'
            '</div>'
        )
