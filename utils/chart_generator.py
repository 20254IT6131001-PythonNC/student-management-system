# -*- coding: utf-8 -*-
"""Sinh các biểu đồ Matplotlib từ dữ liệu thống kê đã tổng hợp sẵn (GET /statistics).

Các hàm ở đây KHÔNG đếm lại dữ liệu — chúng chỉ vẽ những gì MongoDB Aggregation
Pipeline (database/db_manager.get_statistics) đã tính toán sẵn.
"""

from typing import Any, Dict, List

import matplotlib
matplotlib.use("Agg")
from matplotlib.figure import Figure

THU_TU_XEP_LOAI = ["Giỏi", "Khá", "Trung bình", "Yếu", "Chưa có điểm"]


def _sap_xep_theo_xep_loai(by_grade: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Sắp xếp danh sách xếp loại theo thứ tự cố định Giỏi -> Chưa có điểm."""
    dem = {muc["XepLoai"]: muc["count"] for muc in by_grade}
    return [{"XepLoai": xl, "count": dem.get(xl, 0)} for xl in THU_TU_XEP_LOAI if xl in dem]


def gender_pie_chart(by_gender: Dict[str, int]) -> Figure:
    """Vẽ biểu đồ tròn tỉ lệ giới tính từ dữ liệu đã tổng hợp (by_gender)."""
    du_lieu = {gioi_tinh: so_luong for gioi_tinh, so_luong in by_gender.items() if so_luong > 0}
    fig = Figure(figsize=(4, 3.5), dpi=100)
    ax = fig.add_subplot(111)
    if du_lieu:
        ax.pie(du_lieu.values(), labels=du_lieu.keys(), autopct="%1.1f%%", startangle=90)
    ax.set_title("Tỉ lệ giới tính")
    fig.tight_layout()
    return fig


def class_bar_chart(by_class: List[Dict[str, Any]]) -> Figure:
    """Vẽ biểu đồ cột số lượng sinh viên theo lớp từ dữ liệu đã tổng hợp (by_class)."""
    fig = Figure(figsize=(4, 3.5), dpi=100)
    ax = fig.add_subplot(111)
    if by_class:
        lop = [muc["MaLop"] for muc in by_class]
        so_luong = [muc["count"] for muc in by_class]
        ax.bar(lop, so_luong, color="#4C72B0")
        ax.set_ylabel("Số lượng")
        ax.tick_params(axis="x", rotation=45)
    ax.set_title("Số sinh viên theo lớp")
    fig.tight_layout()
    return fig


def score_distribution_chart(by_grade: List[Dict[str, Any]]) -> Figure:
    """Vẽ biểu đồ tròn tỉ lệ xếp loại học lực từ dữ liệu đã tổng hợp (by_grade)."""
    du_lieu = _sap_xep_theo_xep_loai(by_grade)
    fig = Figure(figsize=(4, 3.5), dpi=100)
    ax = fig.add_subplot(111)
    if du_lieu:
        ax.pie(
            [muc["count"] for muc in du_lieu],
            labels=[muc["XepLoai"] for muc in du_lieu],
            autopct="%1.1f%%",
            startangle=90,
        )
    ax.set_title("Tỉ lệ xếp loại học lực")
    fig.tight_layout()
    return fig


def grade_bar_chart(by_grade: List[Dict[str, Any]]) -> Figure:
    """Vẽ biểu đồ cột phân bố xếp loại học lực (số lượng) từ dữ liệu by_grade."""
    du_lieu = _sap_xep_theo_xep_loai(by_grade)
    fig = Figure(figsize=(4, 3.5), dpi=100)
    ax = fig.add_subplot(111)
    if du_lieu:
        xep_loai = [muc["XepLoai"] for muc in du_lieu]
        so_luong = [muc["count"] for muc in du_lieu]
        ax.bar(xep_loai, so_luong, color="#DD8452")
        ax.set_ylabel("Số lượng")
        ax.tick_params(axis="x", rotation=20)
    ax.set_title("Phân bố xếp loại học lực")
    fig.tight_layout()
    return fig
