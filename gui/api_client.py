# -*- coding: utf-8 -*-
"""Client HTTP dùng chung cho toàn bộ GUI để gọi FastAPI (api.py)."""

from typing import Any, Dict, List, Optional

import requests

from utils.helpers import format_api_error

DEFAULT_BASE_URL = "http://127.0.0.1:8000"
TIMEOUT_GIAY = 5


class ApiError(Exception):
    """Lỗi khi gọi API: có thể do server trả lỗi hoặc không kết nối được."""


class ApiClient:
    """Bọc thư viện requests để GUI gọi FastAPI mà không lặp lại code."""

    def __init__(self, base_url: str = DEFAULT_BASE_URL) -> None:
        self.base_url = base_url.rstrip("/")
        self.token: Optional[str] = None

    def set_token(self, token: Optional[str]) -> None:
        """Lưu token đăng nhập để tự động gắn vào header Authorization."""
        self.token = token

    def clear_token(self) -> None:
        """Xóa token hiện tại (dùng khi đăng xuất)."""
        self.token = None

    def _request(self, method: str, duong_dan: str, **kwargs) -> Any:
        url = f"{self.base_url}{duong_dan}"
        if self.token:
            headers = kwargs.pop("headers", {}) or {}
            headers.setdefault("Authorization", f"Bearer {self.token}")
            kwargs["headers"] = headers
        try:
            response = requests.request(method, url, timeout=TIMEOUT_GIAY, **kwargs)
        except requests.exceptions.ConnectionError as loi:
            raise ApiError("Không thể kết nối tới API. Hãy chắc chắn FastAPI đang chạy.") from loi
        except requests.exceptions.Timeout as loi:
            raise ApiError("Yêu cầu tới API bị quá thời gian chờ.") from loi
        except requests.exceptions.RequestException as loi:
            raise ApiError(f"Lỗi khi gọi API: {loi}") from loi

        if not response.ok:
            raise ApiError(format_api_error(response))
        if response.status_code == 204 or not response.content:
            return None
        return response.json()

    # -- Sinh viên -----------------------------------------------------
    def get_students(self) -> List[Dict[str, Any]]:
        return self._request("GET", "/students")

    def search_students(self, tu_khoa: str) -> List[Dict[str, Any]]:
        return self._request("GET", "/students/search", params={"q": tu_khoa})

    def get_student(self, masv: str) -> Dict[str, Any]:
        return self._request("GET", f"/students/{masv}")

    def create_student(self, du_lieu: Dict[str, Any]) -> Dict[str, Any]:
        return self._request("POST", "/students", json=du_lieu)

    def update_student(self, masv: str, du_lieu: Dict[str, Any]) -> Dict[str, Any]:
        return self._request("PUT", f"/students/{masv}", json=du_lieu)

    def delete_student(self, masv: str) -> Dict[str, Any]:
        return self._request("DELETE", f"/students/{masv}")

    def get_statistics(self) -> Dict[str, Any]:
        return self._request("GET", "/statistics")

    # -- Xác thực --------------------------------------------------------
    def register(self, username: str, password: str) -> Dict[str, Any]:
        return self._request("POST", "/auth/register", json={"username": username, "password": password})

    def login(self, username: str, password: str) -> Dict[str, Any]:
        """Đăng nhập và tự động lưu token trả về để dùng cho các request sau."""
        ket_qua = self._request("POST", "/auth/login", json={"username": username, "password": password})
        self.set_token(ket_qua.get("token"))
        return ket_qua

    def logout(self) -> None:
        """Gọi API hủy token rồi xóa token cục bộ, kể cả khi request thất bại."""
        try:
            self._request("POST", "/auth/logout")
        except ApiError:
            pass
        finally:
            self.clear_token()

    def change_password(self, old_password: str, new_password: str) -> Dict[str, Any]:
        return self._request(
            "POST",
            "/auth/change-password",
            json={"old_password": old_password, "new_password": new_password},
        )

    # -- Khác --------------------------------------------------------------
    def health(self) -> Optional[Dict[str, Any]]:
        return self._request("GET", "/health")
