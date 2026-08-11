# -*- coding: utf-8 -*-
"""Kiểm thử cơ bản: validators, model Student/User, hashing mật khẩu.

Không cần MongoDB hay FastAPI đang chạy.
"""

from database import db_manager
from models.student import Student, StudentCreate
from models.user import User, hash_password, verify_password
from utils.validators import Validator

SINH_VIEN_HOP_LE = {
    "MaSV": "SV001",
    "HoTen": "Nguyễn Văn A",
    "NgaySinh": "01/01/2000",
    "GioiTinh": "Nam",
    "Email": "a@example.com",
    "SoDienThoai": "0912345678",
    "DiaChi": "Hà Nội",
    "MaLop": "CNTT1",
    "TenLop": "Công nghệ thông tin 1",
    "Diem": 8.5,
}


def test_validator_hop_le():
    assert Validator.validate_all(SINH_VIEN_HOP_LE) == []


def test_validator_email_sai():
    du_lieu = dict(SINH_VIEN_HOP_LE, Email="khong-hop-le")
    loi = Validator.validate_all(du_lieu)
    assert any("Email" in l for l in loi)


def test_validator_ngay_sinh_sai_dinh_dang():
    du_lieu = dict(SINH_VIEN_HOP_LE, NgaySinh="2000-01-01")
    loi = Validator.validate_all(du_lieu)
    assert any("Ngày sinh" in l for l in loi)


def test_validator_diem_ngoai_khoang():
    du_lieu = dict(SINH_VIEN_HOP_LE, Diem=15)
    loi = Validator.validate_all(du_lieu)
    assert any("Điểm" in l for l in loi)


def test_validator_diem_duoc_phep_rong():
    du_lieu = dict(SINH_VIEN_HOP_LE, Diem=None)
    assert Validator.validate_all(du_lieu) == []


def test_student_dataclass():
    sv = Student(**SINH_VIEN_HOP_LE)
    assert sv.MaSV == "SV001"
    assert sv.Diem == 8.5


def test_student_create_pydantic():
    sv = StudentCreate(**SINH_VIEN_HOP_LE)
    assert sv.MaSV == "SV001"


def test_hash_va_verify_mat_khau():
    mat_khau = "MatKhau123"
    hash_gia_tri = hash_password(mat_khau)
    assert hash_gia_tri != mat_khau
    assert verify_password(mat_khau, hash_gia_tri) is True
    assert verify_password("SaiMatKhau", hash_gia_tri) is False


def test_user_dataclass():
    nguoi_dung = User(username="admin", password_hash=hash_password("123456"), role="admin")
    assert nguoi_dung.role == "admin"


def test_search_students_theo_masv(mongomock_db):
    db_manager.add_student(SINH_VIEN_HOP_LE)
    db_manager.add_student(dict(SINH_VIEN_HOP_LE, MaSV="SV002", HoTen="Trần Thị B"))

    ket_qua = db_manager.search_students("sv001")

    assert len(ket_qua) == 1
    assert ket_qua[0]["MaSV"] == "SV001"


def test_search_students_theo_hoten_khong_phan_biet_hoa_thuong(mongomock_db):
    db_manager.add_student(SINH_VIEN_HOP_LE)
    db_manager.add_student(dict(SINH_VIEN_HOP_LE, MaSV="SV002", HoTen="Trần Thị B"))

    ket_qua = db_manager.search_students("trần")

    assert len(ket_qua) == 1
    assert ket_qua[0]["MaSV"] == "SV002"


def test_search_students_khong_khop_tra_ve_rong(mongomock_db):
    db_manager.add_student(SINH_VIEN_HOP_LE)

    assert db_manager.search_students("khong-ton-tai") == []
