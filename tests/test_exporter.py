# -*- coding: utf-8 -*-
"""Kiểm thử utils/exporter.py: xuất và đọc lại file CSV sinh viên."""

from utils.exporter import export_students_to_csv, read_students_from_csv

DANH_SACH_SINH_VIEN = [
    {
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
    },
    {
        "MaSV": "SV002",
        "HoTen": "Trần Thị B",
        "NgaySinh": "15/05/2001",
        "GioiTinh": "Nữ",
        "Email": "b@example.com",
        "SoDienThoai": "0987654321",
        "DiaChi": "Đà Nẵng",
        "MaLop": "CNTT2",
        "TenLop": "Công nghệ thông tin 2",
        "Diem": None,
    },
]


def test_xuat_csv_tao_file(tmp_path):
    duong_dan = tmp_path / "sinh_vien.csv"
    export_students_to_csv(DANH_SACH_SINH_VIEN, str(duong_dan))

    assert duong_dan.exists()
    noi_dung = duong_dan.read_text(encoding="utf-8-sig")
    assert "Mã SV" in noi_dung
    assert "Nguyễn Văn A" in noi_dung


def test_xuat_roi_doc_lai_khop_du_lieu(tmp_path):
    duong_dan = tmp_path / "sinh_vien.csv"
    export_students_to_csv(DANH_SACH_SINH_VIEN, str(duong_dan))

    ket_qua = read_students_from_csv(str(duong_dan))

    assert len(ket_qua) == 2
    assert ket_qua[0]["MaSV"] == "SV001"
    assert ket_qua[0]["Diem"] == 8.5
    assert ket_qua[1]["MaSV"] == "SV002"
    assert ket_qua[1]["Diem"] is None
    assert ket_qua[1]["TenLop"] == "Công nghệ thông tin 2"


def test_doc_csv_diem_khong_hop_le_khong_lam_sap_chuong_trinh(tmp_path):
    duong_dan = tmp_path / "loi.csv"
    duong_dan.write_text(
        "Mã SV,Họ tên,Ngày sinh,Giới tính,Email,Số điện thoại,Địa chỉ,Mã lớp,Tên lớp,Điểm\n"
        "SV003,Lê Văn C,20/03/1999,Nam,c@example.com,0911111111,Huế,CNTT3,CNTT 3,khong-phai-so\n",
        encoding="utf-8-sig",
    )

    ket_qua = read_students_from_csv(str(duong_dan))

    assert len(ket_qua) == 1
    assert ket_qua[0]["Diem"] == "khong-phai-so"
