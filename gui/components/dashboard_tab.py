# -*- coding: utf-8 -*-
"""Tab Dashboard: hiển thị các chỉ số tổng quan về sinh viên (từ GET /statistics)."""

import tkinter as tk
from tkinter import messagebox, ttk

from gui.api_client import ApiClient, ApiError


class DashboardTab(ttk.Frame):
    """Hiển thị số liệu tổng quan: tổng số sinh viên, số lớp, giới tính, xếp loại Giỏi."""

    def __init__(self, master: tk.Misc, api_client: ApiClient) -> None:
        super().__init__(master, padding=16)
        self.api_client = api_client
        self._cac_the = {}
        self._tao_giao_dien()

    def _tao_giao_dien(self) -> None:
        ttk.Label(self, text="Tổng quan", font=("Segoe UI", 14, "bold")).grid(
            row=0, column=0, columnspan=5, sticky="w", pady=(0, 12)
        )

        cau_hinh_the = [
            ("total", "Tổng số sinh viên"),
            ("classes", "Số lớp"),
            ("nam", "Sinh viên Nam"),
            ("nu", "Sinh viên Nữ"),
            ("gioi", "Xếp loại Giỏi"),
        ]
        for cot, (khoa, nhan) in enumerate(cau_hinh_the):
            khung = ttk.LabelFrame(self, text=nhan, padding=12)
            khung.grid(row=1, column=cot, padx=8, sticky="nsew")
            nhan_gia_tri = ttk.Label(khung, text="0", font=("Segoe UI", 20, "bold"))
            nhan_gia_tri.pack()
            self._cac_the[khoa] = nhan_gia_tri

        for cot in range(5):
            self.columnconfigure(cot, weight=1)

        ttk.Button(self, text="Làm mới", command=self.refresh).grid(
            row=2, column=0, sticky="w", pady=(16, 0)
        )

    def refresh(self) -> None:
        """Lấy số liệu tổng quan đã được MongoDB tổng hợp sẵn qua GET /statistics."""
        try:
            thong_ke = self.api_client.get_statistics()
        except ApiError as loi:
            messagebox.showerror("Lỗi tải dữ liệu", str(loi))
            return

        by_gender = thong_ke.get("by_gender", {})
        by_grade = thong_ke.get("by_grade", [])
        so_luong_gioi = next((sl["count"] for sl in by_grade if sl["XepLoai"] == "Giỏi"), 0)

        self._cac_the["total"].config(text=str(thong_ke.get("total_students", 0)))
        self._cac_the["classes"].config(text=str(thong_ke.get("total_classes", 0)))
        self._cac_the["nam"].config(text=str(by_gender.get("Nam", 0)))
        self._cac_the["nu"].config(text=str(by_gender.get("Nữ", 0)))
        self._cac_the["gioi"].config(text=str(so_luong_gioi))
