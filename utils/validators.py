# -*- coding: utf-8 -*-
"""Kiểm tra hợp lệ dữ liệu sinh viên và tài khoản người dùng."""

import re
from datetime import datetime
from typing import Any, Dict, List, Optional

EMAIL_REGEX = re.compile(r"^[\w\.\-]+@[\w\-]+\.[a-zA-Z]{2,}$")
PHONE_REGEX = re.compile(r"^0\d{9}$")
GENDER_VALUES = ("Nam", "Nữ")


class Validator:
    """Tập hợp các hàm kiểm tra hợp lệ, dùng chung cho GUI và API."""

    @staticmethod
    def check_masv(masv: Optional[str]) -> Optional[str]:
        if not masv or not masv.strip():
            return "Mã sinh viên không được để trống."
        if not re.match(r"^[A-Za-z0-9]+$", masv.strip()):
            return "Mã sinh viên chỉ được chứa chữ cái và số."
        return None

    @staticmethod
    def check_hoten(hoten: Optional[str]) -> Optional[str]:
        if not hoten or not hoten.strip():
            return "Họ tên không được để trống."
        if len(hoten.strip()) < 2:
            return "Họ tên quá ngắn."
        return None

    @staticmethod
    def check_date(ngaysinh: Optional[str]) -> Optional[str]:
        """Kiểm tra ngày sinh dạng dd/mm/yyyy, không được ở tương lai."""
        if not ngaysinh or not ngaysinh.strip():
            return "Ngày sinh không được để trống."
        try:
            ngay = datetime.strptime(ngaysinh.strip(), "%d/%m/%Y")
        except ValueError:
            return "Ngày sinh phải theo định dạng dd/mm/yyyy."
        if ngay > datetime.now():
            return "Ngày sinh không được ở tương lai."
        return None

    @staticmethod
    def check_gender(gioitinh: Optional[str]) -> Optional[str]:
        if not gioitinh or gioitinh.strip() not in GENDER_VALUES:
            return "Giới tính phải là 'Nam' hoặc 'Nữ'."
        return None

    @staticmethod
    def check_email(email: Optional[str]) -> Optional[str]:
        if not email or not email.strip():
            return "Email không được để trống."
        if not EMAIL_REGEX.match(email.strip()):
            return "Email không đúng định dạng."
        return None

    @staticmethod
    def check_phone(sodienthoai: Optional[str]) -> Optional[str]:
        if not sodienthoai or not sodienthoai.strip():
            return "Số điện thoại không được để trống."
        if not PHONE_REGEX.match(sodienthoai.strip()):
            return "Số điện thoại phải gồm 10 chữ số và bắt đầu bằng 0."
        return None

    @staticmethod
    def check_diachi(diachi: Optional[str]) -> Optional[str]:
        if not diachi or not diachi.strip():
            return "Địa chỉ không được để trống."
        return None

    @staticmethod
    def check_malop(malop: Optional[str]) -> Optional[str]:
        if not malop or not malop.strip():
            return "Mã lớp không được để trống."
        return None

    @staticmethod
    def check_diem(diem: Any) -> Optional[str]:
        """Điểm là tùy chọn: cho phép None hoặc số trong khoảng 0-10."""
        if diem is None or diem == "":
            return None
        try:
            gia_tri = float(diem)
        except (TypeError, ValueError):
            return "Điểm phải là số."
        if gia_tri < 0 or gia_tri > 10:
            return "Điểm phải nằm trong khoảng từ 0 đến 10."
        return None

    @staticmethod
    def check_password(password: Optional[str]) -> Optional[str]:
        if not password or len(password) < 6:
            return "Mật khẩu phải có ít nhất 6 ký tự."
        return None

    @classmethod
    def validate_all(cls, data: Dict[str, Any]) -> List[str]:
        """Kiểm tra toàn bộ thông tin sinh viên, trả về danh sách lỗi (rỗng nếu hợp lệ)."""
        loi: List[str] = []
        kiem_tra = [
            cls.check_masv(data.get("MaSV")),
            cls.check_hoten(data.get("HoTen")),
            cls.check_date(data.get("NgaySinh")),
            cls.check_gender(data.get("GioiTinh")),
            cls.check_email(data.get("Email")),
            cls.check_phone(data.get("SoDienThoai")),
            cls.check_diachi(data.get("DiaChi")),
            cls.check_malop(data.get("MaLop")),
            cls.check_diem(data.get("Diem")),
        ]
        loi.extend(msg for msg in kiem_tra if msg)
        return loi
