# -*- coding: utf-8 -*-
"""Sinh dữ liệu sinh viên mẫu để demo Dashboard/Thống kê không bị rỗng.

Chạy trực tiếp bằng MongoDB (qua database/db_manager.py), không cần FastAPI
đang chạy. Ví dụ:

    python scripts/seed_data.py --count 100
    python scripts/seed_data.py --count 50 --reset
"""

import argparse
import random
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from database import db_manager  # noqa: E402

HO = ["Nguyễn", "Trần", "Lê", "Phạm", "Hoàng", "Huỳnh", "Phan", "Vũ", "Võ", "Đặng", "Bùi", "Đỗ"]
TEN_DEM = ["Văn", "Thị", "Hữu", "Đức", "Minh", "Ngọc", "Thanh", "Quang", "Kim", "Anh"]
TEN = [
    "An", "Bình", "Cường", "Dung", "Duy", "Giang", "Hà", "Hải", "Hoa", "Huy",
    "Khánh", "Lan", "Linh", "Long", "Mai", "Nam", "Ngân", "Nhi", "Phong", "Phúc",
    "Quân", "Quỳnh", "Sơn", "Thảo", "Thắng", "Thư", "Trang", "Trung", "Tuấn", "Vy",
]

CAC_LOP = [
    ("CNTT1", "Công nghệ thông tin 1"),
    ("CNTT2", "Công nghệ thông tin 2"),
    ("KTPM1", "Kỹ thuật phần mềm 1"),
    ("HTTT1", "Hệ thống thông tin 1"),
    ("ATTT1", "An toàn thông tin 1"),
]

CAC_DIA_CHI = ["Hà Nội", "Đà Nẵng", "TP. Hồ Chí Minh", "Hải Phòng", "Cần Thơ", "Huế", "Nha Trang"]


def _bo_dau(chuoi: str) -> str:
    """Bỏ dấu tiếng Việt để dùng trong email (vd: 'Nguyễn Văn An' -> 'nguyenvanan')."""
    chuoi_khong_dau = unicodedata.normalize("NFKD", chuoi)
    chuoi_khong_dau = "".join(ky_tu for ky_tu in chuoi_khong_dau if not unicodedata.combining(ky_tu))
    return chuoi_khong_dau.replace("đ", "d").replace("Đ", "D").lower()


def sinh_ngay_sinh_ngau_nhien() -> str:
    """Sinh ngày sinh ngẫu nhiên cho sinh viên tuổi 18-23."""
    nam = random.randint(2002, 2007)
    thang = random.randint(1, 12)
    ngay = random.randint(1, 28)
    return f"{ngay:02d}/{thang:02d}/{nam}"


def sinh_mot_sinh_vien(so_thu_tu: int) -> dict:
    ho = random.choice(HO)
    ten_dem = random.choice(TEN_DEM)
    ten = random.choice(TEN)
    ho_ten = f"{ho} {ten_dem} {ten}"
    ma_lop, ten_lop = random.choice(CAC_LOP)
    gioi_tinh = random.choice(["Nam", "Nữ"])

    # 85% sinh viên đã có điểm (0-10, làm tròn 1 chữ số thập phân), 15% chưa có điểm.
    diem = round(random.uniform(0, 10), 1) if random.random() < 0.85 else None

    ma_sv = f"SV{so_thu_tu:04d}"
    ten_khong_dau = _bo_dau(f"{ten}{so_thu_tu}")

    return {
        "MaSV": ma_sv,
        "HoTen": ho_ten,
        "NgaySinh": sinh_ngay_sinh_ngau_nhien(),
        "GioiTinh": gioi_tinh,
        "Email": f"{ten_khong_dau}@student.edu.vn",
        "SoDienThoai": "0" + "".join(str(random.randint(0, 9)) for _ in range(9)),
        "DiaChi": random.choice(CAC_DIA_CHI),
        "MaLop": ma_lop,
        "TenLop": ten_lop,
        "Diem": diem,
    }


def seed(so_luong: int, reset: bool) -> None:
    db_manager.init_db()

    if reset:
        so_da_xoa = db_manager.delete_all_students()
        print(f"Đã xóa {so_da_xoa} sinh viên cũ.")

    so_thanh_cong = 0
    so_bat_dau = len(db_manager.get_all_students()) + 1

    for i in range(so_bat_dau, so_bat_dau + so_luong):
        sinh_vien = sinh_mot_sinh_vien(i)
        try:
            db_manager.add_student(sinh_vien)
            so_thanh_cong += 1
        except db_manager.DuplicateError:
            continue

    print(f"Đã sinh thành công {so_thanh_cong}/{so_luong} sinh viên mẫu.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Sinh dữ liệu sinh viên mẫu cho MongoDB.")
    parser.add_argument("--count", type=int, default=100, help="Số lượng sinh viên cần sinh (mặc định 100).")
    parser.add_argument("--reset", action="store_true", help="Xóa sạch sinh viên hiện có trước khi seed.")
    tham_so = parser.parse_args()

    seed(tham_so.count, tham_so.reset)


if __name__ == "__main__":
    main()
