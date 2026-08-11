# -*- coding: utf-8 -*-
"""Cấu hình logging dùng chung: ghi đồng thời ra console và file app.log.

TUYỆT ĐỐI không ghi log mật khẩu hay password_hash — chỉ ghi các thông tin
nghiệp vụ (loại thao tác, MaSV, username, mã lỗi...).
"""

import logging
from pathlib import Path

DINH_DANG_LOG = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
DUONG_DAN_FILE_LOG = Path(__file__).resolve().parent.parent / "app.log"

_da_cau_hinh = False


def _cau_hinh_lan_dau() -> None:
    global _da_cau_hinh
    if _da_cau_hinh:
        return

    dinh_dang = logging.Formatter(DINH_DANG_LOG)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(dinh_dang)

    file_handler = logging.FileHandler(DUONG_DAN_FILE_LOG, encoding="utf-8")
    file_handler.setFormatter(dinh_dang)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)

    _da_cau_hinh = True


def get_logger(ten_module: str) -> logging.Logger:
    """Trả về logger đã cấu hình sẵn console + file app.log (utf-8)."""
    _cau_hinh_lan_dau()
    return logging.getLogger(ten_module)
