# -*- coding: utf-8 -*-
"""Toàn bộ thao tác với MongoDB (database "QuanLySinhVien").

Đây là tầng duy nhất được phép import pymongo. FastAPI (api.py) gọi các
hàm ở đây; GUI không bao giờ được import module này trực tiếp.
"""

import os
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv
from pymongo import ASCENDING, MongoClient
from pymongo.errors import DuplicateKeyError, PyMongoError

from utils.logger import get_logger

load_dotenv()

logger = get_logger(__name__)

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
MONGO_DATABASE = os.getenv("MONGO_DATABASE", "QuanLySinhVien")

_client: MongoClient = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
_db = _client[MONGO_DATABASE]


class DatabaseError(Exception):
    """Lỗi chung khi thao tác với MongoDB, để api.py chuyển thành HTTPException."""


class DuplicateError(DatabaseError):
    """Vi phạm chỉ mục unique (MaSV hoặc username đã tồn tại)."""


def get_students_collection():
    """Trả về collection "students". Chỉ mục được tạo một lần trong init_db()."""
    return _db["students"]


def get_users_collection():
    """Trả về collection "users". Chỉ mục được tạo một lần trong init_db()."""
    return _db["users"]


def init_db() -> None:
    """Tạo các chỉ mục cần thiết. Gọi một lần duy nhất lúc khởi động ứng dụng.

    Không làm sập server nếu MongoDB chưa chạy — chỉ ghi log cảnh báo.
    """
    try:
        _db["students"].create_index([("MaSV", ASCENDING)], unique=True)
        _db["users"].create_index([("username", ASCENDING)], unique=True)
    except PyMongoError as loi:
        logger.warning("Không thể tạo chỉ mục MongoDB lúc khởi động: %s", loi)


def _to_public_dict(document: Dict[str, Any]) -> Dict[str, Any]:
    """Loại bỏ _id nội bộ của MongoDB trước khi trả cho API."""
    ket_qua = dict(document)
    ket_qua.pop("_id", None)
    return ket_qua


# ---------------------------------------------------------------------------
# Sinh viên
# ---------------------------------------------------------------------------

def add_student(du_lieu: Dict[str, Any]) -> Dict[str, Any]:
    try:
        get_students_collection().insert_one(dict(du_lieu))
    except DuplicateKeyError as loi:
        raise DuplicateError(f"Mã sinh viên '{du_lieu.get('MaSV')}' đã tồn tại.") from loi
    except PyMongoError as loi:
        raise DatabaseError(str(loi)) from loi
    return du_lieu


def get_all_students() -> List[Dict[str, Any]]:
    try:
        return [_to_public_dict(sv) for sv in get_students_collection().find()]
    except PyMongoError as loi:
        raise DatabaseError(str(loi)) from loi


def get_student_by_masv(masv: str) -> Optional[Dict[str, Any]]:
    try:
        sv = get_students_collection().find_one({"MaSV": masv})
    except PyMongoError as loi:
        raise DatabaseError(str(loi)) from loi
    return _to_public_dict(sv) if sv else None


def update_student(masv: str, du_lieu: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    try:
        ket_qua = get_students_collection().find_one_and_update(
            {"MaSV": masv}, {"$set": du_lieu}, return_document=True
        )
    except PyMongoError as loi:
        raise DatabaseError(str(loi)) from loi
    return _to_public_dict(ket_qua) if ket_qua else None


def delete_student(masv: str) -> bool:
    try:
        ket_qua = get_students_collection().delete_one({"MaSV": masv})
    except PyMongoError as loi:
        raise DatabaseError(str(loi)) from loi
    return ket_qua.deleted_count > 0


def delete_all_students() -> int:
    """Xóa toàn bộ sinh viên. Dùng cho scripts/seed_data.py --reset."""
    try:
        ket_qua = get_students_collection().delete_many({})
    except PyMongoError as loi:
        raise DatabaseError(str(loi)) from loi
    return ket_qua.deleted_count


def search_students(tu_khoa: str) -> List[Dict[str, Any]]:
    """Tìm sinh viên theo MaSV hoặc HoTen (không phân biệt hoa/thường)."""
    try:
        bo_loc = {
            "$or": [
                {"MaSV": {"$regex": tu_khoa, "$options": "i"}},
                {"HoTen": {"$regex": tu_khoa, "$options": "i"}},
            ]
        }
        return [_to_public_dict(sv) for sv in get_students_collection().find(bo_loc)]
    except PyMongoError as loi:
        raise DatabaseError(str(loi)) from loi


def get_statistics() -> Dict[str, Any]:
    """Tính toán thống kê sinh viên bằng MongoDB Aggregation Pipeline.

    Toàn bộ việc đếm/gộp nhóm ($group, $sum, $sort) được MongoDB thực hiện —
    KHÔNG tải toàn bộ sinh viên về rồi đếm bằng Python (collections.Counter).
    """
    try:
        col = get_students_collection()
        total_students = col.count_documents({})

        gender_pipeline = [{"$group": {"_id": "$GioiTinh", "count": {"$sum": 1}}}]
        by_gender = {"Nam": 0, "Nữ": 0}
        for item in col.aggregate(gender_pipeline):
            if item["_id"] in by_gender:
                by_gender[item["_id"]] = item["count"]

        class_pipeline = [
            {"$group": {"_id": "$MaLop", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
        ]
        by_class = [
            {"MaLop": item["_id"], "count": item["count"]} for item in col.aggregate(class_pipeline)
        ]

        grade_pipeline = [
            {
                "$addFields": {
                    "XepLoai": {
                        "$switch": {
                            "branches": [
                                {"case": {"$eq": ["$Diem", None]}, "then": "Chưa có điểm"},
                                {"case": {"$gte": ["$Diem", 8]}, "then": "Giỏi"},
                                {"case": {"$gte": ["$Diem", 6.5]}, "then": "Khá"},
                                {"case": {"$gte": ["$Diem", 5]}, "then": "Trung bình"},
                            ],
                            "default": "Yếu",
                        }
                    }
                }
            },
            {"$group": {"_id": "$XepLoai", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
        ]
        by_grade = [
            {"XepLoai": item["_id"], "count": item["count"]} for item in col.aggregate(grade_pipeline)
        ]

        return {
            "total_students": total_students,
            "total_classes": len(by_class),
            "by_gender": by_gender,
            "by_class": by_class,
            "by_grade": by_grade,
        }
    except PyMongoError as loi:
        raise DatabaseError(str(loi)) from loi


# ---------------------------------------------------------------------------
# Người dùng
# ---------------------------------------------------------------------------

def add_user(du_lieu: Dict[str, Any]) -> Dict[str, Any]:
    try:
        get_users_collection().insert_one(dict(du_lieu))
    except DuplicateKeyError as loi:
        raise DuplicateError(f"Tên đăng nhập '{du_lieu.get('username')}' đã tồn tại.") from loi
    except PyMongoError as loi:
        raise DatabaseError(str(loi)) from loi
    return du_lieu


def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
    try:
        nguoi_dung = get_users_collection().find_one({"username": username})
    except PyMongoError as loi:
        raise DatabaseError(str(loi)) from loi
    return _to_public_dict(nguoi_dung) if nguoi_dung else None


def update_user_password(username: str, password_hash_moi: str) -> bool:
    try:
        ket_qua = get_users_collection().update_one(
            {"username": username}, {"$set": {"password_hash": password_hash_moi}}
        )
    except PyMongoError as loi:
        raise DatabaseError(str(loi)) from loi
    return ket_qua.matched_count > 0


# ---------------------------------------------------------------------------
# Kiểm tra kết nối
# ---------------------------------------------------------------------------

def check_connection() -> bool:
    """Kiểm tra MongoDB có đang chạy và phản hồi hay không."""
    try:
        _client.admin.command("ping")
        return True
    except PyMongoError as loi:
        logger.error("Kết nối MongoDB thất bại: %s", loi)
        return False
