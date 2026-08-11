# -*- coding: utf-8 -*-
"""Định nghĩa dữ liệu sinh viên: dataclass nội bộ và các model Pydantic cho API."""

from dataclasses import dataclass
from typing import Optional

from pydantic import BaseModel, Field


@dataclass
class Student:
    """Đại diện một sinh viên, dùng nội bộ (không phụ thuộc FastAPI/Pydantic)."""

    MaSV: str
    HoTen: str
    NgaySinh: str
    GioiTinh: str
    Email: str
    SoDienThoai: str
    DiaChi: str
    MaLop: str
    TenLop: str
    Diem: Optional[float] = None


class StudentCreate(BaseModel):
    """Dữ liệu đầu vào khi thêm mới sinh viên (POST /students)."""

    MaSV: str
    HoTen: str
    NgaySinh: str = Field(description="Định dạng dd/mm/yyyy")
    GioiTinh: str
    Email: str
    SoDienThoai: str
    DiaChi: str
    MaLop: str
    TenLop: str
    Diem: Optional[float] = None


class StudentUpdate(BaseModel):
    """Dữ liệu đầu vào khi cập nhật sinh viên (PUT /students/{masv}).

    Không cho phép sửa MaSV. Mọi trường đều tùy chọn — chỉ trường nào được
    gửi lên (khác None) mới bị cập nhật.
    """

    HoTen: Optional[str] = None
    NgaySinh: Optional[str] = None
    GioiTinh: Optional[str] = None
    Email: Optional[str] = None
    SoDienThoai: Optional[str] = None
    DiaChi: Optional[str] = None
    MaLop: Optional[str] = None
    TenLop: Optional[str] = None
    Diem: Optional[float] = None


class StudentResponse(BaseModel):
    """Dữ liệu trả về cho client."""

    MaSV: str
    HoTen: str
    NgaySinh: str
    GioiTinh: str
    Email: str
    SoDienThoai: str
    DiaChi: str
    MaLop: str
    TenLop: str
    Diem: Optional[float] = None
