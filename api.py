# -*- coding: utf-8 -*-
"""FastAPI REST API cho hệ thống Quản lý sinh viên.

Tầng này là cầu nối duy nhất giữa GUI (Tkinter) và MongoDB
(thông qua database/db_manager.py). GUI không được import pymongo.
"""

import secrets
from contextlib import asynccontextmanager
from typing import Dict, List, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from pydantic import BaseModel

from database import db_manager
from database.db_manager import DatabaseError, DuplicateError
from models.student import StudentCreate, StudentResponse, StudentUpdate
from models.user import hash_password, verify_password
from utils.logger import get_logger
from utils.validators import Validator

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Tạo chỉ mục MongoDB một lần duy nhất lúc khởi động."""
    db_manager.init_db()
    yield


app = FastAPI(title="API Quản lý sinh viên", lifespan=lifespan)


# ---------------------------------------------------------------------------
# Xác thực bằng token lưu trong bộ nhớ (đủ dùng cho phạm vi bài tập lớn).
#
# Hệ thống thực tế nên dùng JWT (hoặc phiên lưu trong Redis/DB) để token
# không mất khi restart server và có thể chạy nhiều instance API.
# ---------------------------------------------------------------------------

TOKENS: Dict[str, Dict[str, str]] = {}


def get_current_user(authorization: Optional[str] = Header(default=None)) -> Dict[str, str]:
    """Đọc header Authorization: Bearer <token>, trả 401 nếu token không hợp lệ."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Thiếu hoặc sai định dạng header Authorization.")
    token = authorization.removeprefix("Bearer ").strip()
    nguoi_dung = TOKENS.get(token)
    if not nguoi_dung:
        raise HTTPException(status_code=401, detail="Token không hợp lệ hoặc đã hết hạn.")
    return nguoi_dung


def require_admin(nguoi_dung: Dict[str, str] = Depends(get_current_user)) -> Dict[str, str]:
    """Yêu cầu người dùng hiện tại có role 'admin', ngược lại trả 403."""
    if nguoi_dung.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Chỉ quản trị viên (admin) mới được thực hiện thao tác này.")
    return nguoi_dung


# ---------------------------------------------------------------------------
# Sinh viên
# ---------------------------------------------------------------------------

@app.get("/students", response_model=List[StudentResponse])
def get_students():
    try:
        return db_manager.get_all_students()
    except DatabaseError as loi:
        logger.error("Lấy danh sách sinh viên thất bại (lỗi MongoDB): %s", loi)
        raise HTTPException(status_code=503, detail=f"Không thể kết nối MongoDB: {loi}") from loi


@app.get("/students/search", response_model=List[StudentResponse])
def search_students(q: str = Query(default="", description="Từ khóa tìm theo MaSV hoặc HoTen")):
    try:
        if not q.strip():
            return db_manager.get_all_students()
        return db_manager.search_students(q.strip())
    except DatabaseError as loi:
        logger.error("Tìm kiếm sinh viên thất bại (lỗi MongoDB): %s", loi)
        raise HTTPException(status_code=503, detail=f"Không thể kết nối MongoDB: {loi}") from loi


@app.get("/students/{masv}", response_model=StudentResponse)
def get_student(masv: str):
    try:
        sv = db_manager.get_student_by_masv(masv)
    except DatabaseError as loi:
        logger.error("Lấy sinh viên MaSV=%s thất bại (lỗi MongoDB): %s", masv, loi)
        raise HTTPException(status_code=503, detail=f"Không thể kết nối MongoDB: {loi}") from loi
    if not sv:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy sinh viên có mã '{masv}'.")
    return sv


@app.post("/students", response_model=StudentResponse, status_code=201)
def create_student(sinh_vien: StudentCreate, nguoi_dung: Dict[str, str] = Depends(get_current_user)):
    du_lieu = sinh_vien.model_dump()
    loi_hop_le = Validator.validate_all(du_lieu)
    if loi_hop_le:
        logger.warning("Thêm sinh viên thất bại (dữ liệu không hợp lệ): %s", loi_hop_le)
        raise HTTPException(status_code=422, detail=loi_hop_le)
    try:
        ket_qua = db_manager.add_student(du_lieu)
    except DuplicateError as loi:
        logger.warning("Thêm sinh viên thất bại (trùng MaSV): %s", loi)
        raise HTTPException(status_code=409, detail=str(loi)) from loi
    except DatabaseError as loi:
        logger.error("Thêm sinh viên thất bại (lỗi MongoDB): %s", loi)
        raise HTTPException(status_code=503, detail=f"Không thể kết nối MongoDB: {loi}") from loi
    logger.info("Người dùng '%s' đã thêm sinh viên MaSV=%s", nguoi_dung["username"], du_lieu["MaSV"])
    return ket_qua


CAC_KIEM_TRA_CAP_NHAT = {
    "HoTen": Validator.check_hoten,
    "NgaySinh": Validator.check_date,
    "GioiTinh": Validator.check_gender,
    "Email": Validator.check_email,
    "SoDienThoai": Validator.check_phone,
    "DiaChi": Validator.check_diachi,
    "MaLop": Validator.check_malop,
    "Diem": Validator.check_diem,
}


@app.put("/students/{masv}", response_model=StudentResponse)
def update_student(
    masv: str,
    cap_nhat: StudentUpdate,
    nguoi_dung: Dict[str, str] = Depends(get_current_user),
):
    du_lieu = {k: v for k, v in cap_nhat.model_dump().items() if v is not None}
    if not du_lieu:
        raise HTTPException(status_code=422, detail="Không có trường nào để cập nhật.")

    loi_hop_le = []
    for truong, gia_tri in du_lieu.items():
        ham_kiem_tra = CAC_KIEM_TRA_CAP_NHAT.get(truong)
        if ham_kiem_tra:
            loi = ham_kiem_tra(gia_tri)
            if loi:
                loi_hop_le.append(loi)
    if loi_hop_le:
        logger.warning("Cập nhật sinh viên MaSV=%s thất bại (dữ liệu không hợp lệ): %s", masv, loi_hop_le)
        raise HTTPException(status_code=422, detail=loi_hop_le)

    try:
        ket_qua = db_manager.update_student(masv, du_lieu)
    except DatabaseError as loi:
        logger.error("Cập nhật sinh viên MaSV=%s thất bại (lỗi MongoDB): %s", masv, loi)
        raise HTTPException(status_code=503, detail=f"Không thể kết nối MongoDB: {loi}") from loi
    if not ket_qua:
        logger.warning("Cập nhật sinh viên thất bại: không tìm thấy MaSV=%s", masv)
        raise HTTPException(status_code=404, detail=f"Không tìm thấy sinh viên có mã '{masv}'.")
    logger.info("Người dùng '%s' đã cập nhật sinh viên MaSV=%s", nguoi_dung["username"], masv)
    return ket_qua


@app.delete("/students/{masv}")
def delete_student(masv: str, nguoi_dung: Dict[str, str] = Depends(require_admin)):
    try:
        da_xoa = db_manager.delete_student(masv)
    except DatabaseError as loi:
        logger.error("Xóa sinh viên MaSV=%s thất bại (lỗi MongoDB): %s", masv, loi)
        raise HTTPException(status_code=503, detail=f"Không thể kết nối MongoDB: {loi}") from loi
    if not da_xoa:
        logger.warning("Xóa sinh viên thất bại: không tìm thấy MaSV=%s", masv)
        raise HTTPException(status_code=404, detail=f"Không tìm thấy sinh viên có mã '{masv}'.")
    logger.info("Người dùng '%s' đã xóa sinh viên MaSV=%s", nguoi_dung["username"], masv)
    return {"message": f"Đã xóa sinh viên có mã '{masv}'."}


# ---------------------------------------------------------------------------
# Thống kê
# ---------------------------------------------------------------------------

class ClassCount(BaseModel):
    MaLop: str
    count: int


class GradeCount(BaseModel):
    XepLoai: str
    count: int


class StatisticsResponse(BaseModel):
    total_students: int
    total_classes: int
    by_gender: Dict[str, int]
    by_class: List[ClassCount]
    by_grade: List[GradeCount]


@app.get("/statistics", response_model=StatisticsResponse)
def get_statistics():
    try:
        return db_manager.get_statistics()
    except DatabaseError as loi:
        raise HTTPException(status_code=503, detail=f"Không thể kết nối MongoDB: {loi}") from loi


# ---------------------------------------------------------------------------
# Xác thực
# ---------------------------------------------------------------------------

class RegisterRequest(BaseModel):
    username: str
    password: str
    role: str = "user"


class LoginRequest(BaseModel):
    username: str
    password: str


@app.post("/auth/register", status_code=201)
def register(yeu_cau: RegisterRequest):
    loi_mat_khau = Validator.check_password(yeu_cau.password)
    if loi_mat_khau:
        raise HTTPException(status_code=422, detail=loi_mat_khau)
    if not yeu_cau.username or not yeu_cau.username.strip():
        raise HTTPException(status_code=422, detail="Tên đăng nhập không được để trống.")

    du_lieu = {
        "username": yeu_cau.username.strip(),
        "password_hash": hash_password(yeu_cau.password),
        "role": yeu_cau.role,
    }
    try:
        db_manager.add_user(du_lieu)
    except DuplicateError as loi:
        logger.warning("Đăng ký thất bại (trùng username '%s')", du_lieu["username"])
        raise HTTPException(status_code=409, detail=str(loi)) from loi
    except DatabaseError as loi:
        logger.error("Đăng ký thất bại (lỗi MongoDB): %s", loi)
        raise HTTPException(status_code=503, detail=f"Không thể kết nối MongoDB: {loi}") from loi
    logger.info("Đã đăng ký tài khoản mới: username='%s'", du_lieu["username"])
    return {"message": "Đăng ký tài khoản thành công.", "username": du_lieu["username"]}


@app.post("/auth/login")
def login(yeu_cau: LoginRequest):
    try:
        nguoi_dung = db_manager.get_user_by_username(yeu_cau.username.strip())
    except DatabaseError as loi:
        logger.error("Đăng nhập thất bại (lỗi MongoDB): %s", loi)
        raise HTTPException(status_code=503, detail=f"Không thể kết nối MongoDB: {loi}") from loi
    if not nguoi_dung or not verify_password(yeu_cau.password, nguoi_dung["password_hash"]):
        logger.warning("Đăng nhập thất bại: username='%s'", yeu_cau.username)
        raise HTTPException(status_code=401, detail="Tên đăng nhập hoặc mật khẩu không đúng.")

    token = secrets.token_urlsafe(32)
    role = nguoi_dung.get("role", "user")
    TOKENS[token] = {"username": nguoi_dung["username"], "role": role}
    logger.info("Đăng nhập thành công: username='%s', role='%s'", nguoi_dung["username"], role)
    return {"username": nguoi_dung["username"], "role": role, "token": token}


@app.post("/auth/logout")
def logout(authorization: Optional[str] = Header(default=None)):
    """Hủy token hiện tại. Không báo lỗi nếu token không tồn tại/đã hết hạn."""
    if authorization and authorization.startswith("Bearer "):
        TOKENS.pop(authorization.removeprefix("Bearer ").strip(), None)
    return {"message": "Đã đăng xuất."}


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str


@app.post("/auth/change-password")
def change_password(
    yeu_cau: ChangePasswordRequest,
    nguoi_dung_hien_tai: Dict[str, str] = Depends(get_current_user),
):
    loi_mat_khau = Validator.check_password(yeu_cau.new_password)
    if loi_mat_khau:
        raise HTTPException(status_code=422, detail=loi_mat_khau)

    username = nguoi_dung_hien_tai["username"]
    try:
        nguoi_dung = db_manager.get_user_by_username(username)
    except DatabaseError as loi:
        raise HTTPException(status_code=503, detail=f"Không thể kết nối MongoDB: {loi}") from loi
    if not nguoi_dung or not verify_password(yeu_cau.old_password, nguoi_dung["password_hash"]):
        raise HTTPException(status_code=401, detail="Mật khẩu cũ không đúng.")

    try:
        db_manager.update_user_password(username, hash_password(yeu_cau.new_password))
    except DatabaseError as loi:
        raise HTTPException(status_code=503, detail=f"Không thể kết nối MongoDB: {loi}") from loi
    return {"message": "Đổi mật khẩu thành công."}


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@app.get("/health")
def health():
    mongo_ok = db_manager.check_connection()
    return {"api": "ok", "mongodb": "ok" if mongo_ok else "unreachable"}
