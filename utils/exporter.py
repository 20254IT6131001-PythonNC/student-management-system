# -*- coding: utf-8 -*-
"""Xuất danh sách sinh viên ra CSV và đọc lại CSV để nhập vào hệ thống."""

import csv
from typing import Any, Dict, List

CAC_CO_CSV = [
    "MaSV",
    "HoTen",
    "NgaySinh",
    "GioiTinh",
    "Email",
    "SoDienThoai",
    "DiaChi",
    "MaLop",
    "TenLop",
    "Diem",
]

TIEU_DE_CSV = {
    "MaSV": "Mã SV",
    "HoTen": "Họ tên",
    "NgaySinh": "Ngày sinh",
    "GioiTinh": "Giới tính",
    "Email": "Email",
    "SoDienThoai": "Số điện thoại",
    "DiaChi": "Địa chỉ",
    "MaLop": "Mã lớp",
    "TenLop": "Tên lớp",
    "Diem": "Điểm",
}


def export_students_to_csv(students: List[Dict[str, Any]], filepath: str) -> None:
    """Xuất danh sách sinh viên ra file CSV (encoding utf-8-sig để Excel đọc được tiếng Việt).

    Ngày sinh được xuất theo định dạng dd/mm/yyyy (đúng như dữ liệu đang lưu).
    """
    with open(filepath, "w", newline="", encoding="utf-8-sig") as tep:
        writer = csv.writer(tep)
        writer.writerow(TIEU_DE_CSV[co] for co in CAC_CO_CSV)
        for sv in students:
            hang = []
            for co in CAC_CO_CSV:
                gia_tri = sv.get(co)
                hang.append("" if gia_tri is None else gia_tri)
            writer.writerow(hang)


def read_students_from_csv(filepath: str) -> List[Dict[str, Any]]:
    """Đọc file CSV theo đúng định dạng đã xuất, trả về list dict đúng schema của API.

    Điểm rỗng sẽ được trả về None. Không kiểm tra hợp lệ ở đây — việc validate
    được thực hiện riêng ở nơi gọi (GUI) trước khi gửi lên API.
    """
    tieu_de_nguoc = {nhan: khoa for khoa, nhan in TIEU_DE_CSV.items()}
    ket_qua: List[Dict[str, Any]] = []

    with open(filepath, "r", newline="", encoding="utf-8-sig") as tep:
        reader = csv.DictReader(tep)
        for hang in reader:
            sv: Dict[str, Any] = {}
            for ten_cot, gia_tri in hang.items():
                khoa = tieu_de_nguoc.get(ten_cot)
                if not khoa:
                    continue
                gia_tri = (gia_tri or "").strip()
                if khoa == "Diem":
                    if not gia_tri:
                        sv[khoa] = None
                    else:
                        try:
                            sv[khoa] = float(gia_tri)
                        except ValueError:
                            sv[khoa] = gia_tri  # giữ nguyên chuỗi để Validator báo lỗi rõ ràng
                else:
                    sv[khoa] = gia_tri
            ket_qua.append(sv)

    return ket_qua
