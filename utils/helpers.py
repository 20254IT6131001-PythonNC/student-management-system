# -*- coding: utf-8 -*-
"""Các hàm tiện ích dùng chung: chuyển đổi ngày tháng, định dạng lỗi API."""

from datetime import datetime
from typing import Any, Optional

try:
    import requests
except ImportError:  # pragma: no cover
    requests = None  # type: ignore


def date_to_iso(ngay_dd_mm_yyyy: str) -> str:
    """Chuyển ngày dạng dd/mm/yyyy sang chuỗi ISO yyyy-mm-dd để lưu MongoDB."""
    ngay = datetime.strptime(ngay_dd_mm_yyyy.strip(), "%d/%m/%Y")
    return ngay.strftime("%Y-%m-%d")


def date_from_iso(ngay_iso: str) -> str:
    """Chuyển chuỗi ISO yyyy-mm-dd sang dạng dd/mm/yyyy để hiển thị trên GUI."""
    ngay = datetime.strptime(ngay_iso.strip(), "%Y-%m-%d")
    return ngay.strftime("%d/%m/%Y")


def format_api_error(response: Any) -> str:
    """Trích xuất thông báo lỗi tiếng Việt từ response lỗi của FastAPI."""
    try:
        du_lieu = response.json()
        chi_tiet = du_lieu.get("detail")
        if isinstance(chi_tiet, str):
            return chi_tiet
        if isinstance(chi_tiet, list):
            # Lỗi validate của Pydantic (422): danh sách dict có "msg"
            thong_diep = [str(item.get("msg", item)) for item in chi_tiet]
            return "; ".join(thong_diep)
        return str(chi_tiet) if chi_tiet is not None else f"Lỗi HTTP {response.status_code}"
    except Exception:
        return f"Lỗi HTTP {getattr(response, 'status_code', '?')}"
