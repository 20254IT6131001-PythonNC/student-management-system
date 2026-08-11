# -*- coding: utf-8 -*-
"""Kiểm thử API (FastAPI TestClient) với MongoDB giả lập (mongomock).

Các endpoint sinh viên hiện yêu cầu đăng nhập (xem GIAI ĐOẠN 4) — để test tập
trung vào logic nghiệp vụ, ta override 2 dependency get_current_user/require_admin
thành một người dùng admin giả, thay vì phải đăng ký/đăng nhập thật ở từng test.
"""

import pytest
from fastapi.testclient import TestClient

import api
from api import get_current_user, require_admin

NGUOI_DUNG_GIA = {"username": "tester", "role": "admin"}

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


@pytest.fixture
def client(mongomock_db):
    api.app.dependency_overrides[get_current_user] = lambda: NGUOI_DUNG_GIA
    api.app.dependency_overrides[require_admin] = lambda: NGUOI_DUNG_GIA
    with TestClient(api.app) as c:
        yield c
    api.app.dependency_overrides.clear()


def test_post_students_hop_le_tra_201(client):
    response = client.post("/students", json=SINH_VIEN_HOP_LE)
    assert response.status_code == 201
    assert response.json()["MaSV"] == "SV001"


def test_post_students_trung_masv_tra_409(client):
    client.post("/students", json=SINH_VIEN_HOP_LE)
    response = client.post("/students", json=SINH_VIEN_HOP_LE)
    assert response.status_code == 409


def test_post_students_email_sai_dinh_dang_tra_422(client):
    du_lieu = dict(SINH_VIEN_HOP_LE, Email="khong-hop-le")
    response = client.post("/students", json=du_lieu)
    assert response.status_code == 422


def test_get_student_khong_ton_tai_tra_404(client):
    response = client.get("/students/KHONG_TON_TAI")
    assert response.status_code == 404


def test_put_student_hoat_dong_dung(client):
    client.post("/students", json=SINH_VIEN_HOP_LE)

    response = client.put("/students/SV001", json={"DiaChi": "Đà Nẵng"})

    assert response.status_code == 200
    assert response.json()["DiaChi"] == "Đà Nẵng"


def test_delete_student_hoat_dong_dung(client):
    client.post("/students", json=SINH_VIEN_HOP_LE)

    response = client.delete("/students/SV001")
    assert response.status_code == 200

    response_sau_khi_xoa = client.get("/students/SV001")
    assert response_sau_khi_xoa.status_code == 404


def test_get_statistics_tra_dung_cau_truc(client):
    client.post("/students", json=SINH_VIEN_HOP_LE)
    client.post("/students", json=dict(SINH_VIEN_HOP_LE, MaSV="SV002", GioiTinh="Nữ", Diem=4))

    response = client.get("/statistics")

    assert response.status_code == 200
    du_lieu = response.json()
    assert du_lieu["total_students"] == 2
    assert du_lieu["total_classes"] == 1
    assert du_lieu["by_gender"] == {"Nam": 1, "Nữ": 1}
    assert du_lieu["by_class"] == [{"MaLop": "CNTT1", "count": 2}]
    xep_loai = {muc["XepLoai"]: muc["count"] for muc in du_lieu["by_grade"]}
    assert xep_loai == {"Giỏi": 1, "Yếu": 1}
