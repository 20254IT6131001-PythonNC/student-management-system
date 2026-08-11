# -*- coding: utf-8 -*-
"""Cửa sổ chính: sidebar điều hướng + 4 tab (Dashboard, Nhập liệu, Thống kê, Lịch sử)."""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any, Dict

from gui.api_client import ApiClient, ApiError
from gui.components.charts_tab import ChartsTab
from gui.components.dashboard_tab import DashboardTab
from gui.components.history_tab import HistoryTab
from gui.components.input_tab import InputTab
from utils.validators import Validator


class ChangePasswordDialog(tk.Toplevel):
    """Hộp thoại đổi mật khẩu, mở từ nút trên sidebar."""

    def __init__(self, master: tk.Misc, api_client: ApiClient) -> None:
        super().__init__(master)
        self.api_client = api_client
        self.title("Đổi mật khẩu")
        self.resizable(False, False)
        self.grab_set()
        self._tao_giao_dien()

    def _tao_giao_dien(self) -> None:
        khung = ttk.Frame(self, padding=16)
        khung.grid()

        ttk.Label(khung, text="Mật khẩu cũ:").grid(row=0, column=0, sticky="w", pady=4)
        self.entry_mat_khau_cu = ttk.Entry(khung, width=28, show="*")
        self.entry_mat_khau_cu.grid(row=0, column=1, pady=4)

        ttk.Label(khung, text="Mật khẩu mới:").grid(row=1, column=0, sticky="w", pady=4)
        self.entry_mat_khau_moi = ttk.Entry(khung, width=28, show="*")
        self.entry_mat_khau_moi.grid(row=1, column=1, pady=4)

        ttk.Label(khung, text="Xác nhận mật khẩu mới:").grid(row=2, column=0, sticky="w", pady=4)
        self.entry_xac_nhan = ttk.Entry(khung, width=28, show="*")
        self.entry_xac_nhan.grid(row=2, column=1, pady=4)

        ttk.Button(khung, text="Đổi mật khẩu", command=self._doi_mat_khau).grid(
            row=3, column=0, columnspan=2, pady=(12, 0)
        )

    def _doi_mat_khau(self) -> None:
        mat_khau_cu = self.entry_mat_khau_cu.get()
        mat_khau_moi = self.entry_mat_khau_moi.get()
        xac_nhan = self.entry_xac_nhan.get()

        if not mat_khau_cu:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập mật khẩu cũ.")
            return
        loi_mat_khau = Validator.check_password(mat_khau_moi)
        if loi_mat_khau:
            messagebox.showwarning("Dữ liệu chưa hợp lệ", loi_mat_khau)
            return
        if mat_khau_moi != xac_nhan:
            messagebox.showwarning("Sai xác nhận", "Mật khẩu mới xác nhận không khớp.")
            return

        try:
            self.api_client.change_password(mat_khau_cu, mat_khau_moi)
        except ApiError as loi:
            messagebox.showerror("Đổi mật khẩu thất bại", str(loi))
            return

        messagebox.showinfo("Thành công", "Đổi mật khẩu thành công.")
        self.destroy()


class MainWindow(tk.Tk):
    """Cửa sổ chính của ứng dụng sau khi đăng nhập thành công."""

    def __init__(self, thong_tin_dang_nhap: Dict[str, Any], api_client: ApiClient) -> None:
        super().__init__()
        self.thong_tin_dang_nhap = thong_tin_dang_nhap
        self.api_client = api_client
        self.dang_xuat = False
        self.title("Quản lý sinh viên")
        self.geometry("1000x640")
        self._tao_giao_dien()
        self._chuyen_tab("dashboard")

    @property
    def la_admin(self) -> bool:
        return self.thong_tin_dang_nhap.get("role") == "admin"

    def _tao_giao_dien(self) -> None:
        sidebar = ttk.Frame(self, padding=12, width=180)
        sidebar.pack(side="left", fill="y")

        ttk.Label(
            sidebar,
            text=f"Xin chào,\n{self.thong_tin_dang_nhap.get('username', '')}",
            font=("Segoe UI", 10, "bold"),
        ).pack(pady=(0, 4))
        ttk.Label(
            sidebar,
            text=f"Vai trò: {self.thong_tin_dang_nhap.get('role', 'user')}",
        ).pack(pady=(0, 16))

        cac_nut = [
            ("dashboard", "Tổng quan"),
            ("input", "Nhập liệu"),
            ("charts", "Thống kê"),
            ("history", "Lịch sử"),
        ]
        for khoa, nhan in cac_nut:
            ttk.Button(sidebar, text=nhan, command=lambda k=khoa: self._chuyen_tab(k)).pack(
                fill="x", pady=3
            )

        ttk.Separator(sidebar, orient="horizontal").pack(fill="x", pady=12)
        ttk.Button(sidebar, text="Đổi mật khẩu", command=self._mo_doi_mat_khau).pack(fill="x", pady=3)
        ttk.Button(sidebar, text="Đăng xuất", command=self._dang_xuat).pack(fill="x", pady=3)

        khung_noi_dung = ttk.Frame(self)
        khung_noi_dung.pack(side="right", fill="both", expand=True)

        self.dashboard_tab = DashboardTab(khung_noi_dung, self.api_client)
        self.input_tab = InputTab(khung_noi_dung, self.api_client, on_thay_doi=self._lam_moi_tat_ca)
        self.charts_tab = ChartsTab(khung_noi_dung, self.api_client)
        self.history_tab = HistoryTab(
            khung_noi_dung,
            self.api_client,
            on_select=self.input_tab.load_student,
            on_thay_doi=self._lam_moi_tat_ca,
        )

        self._cac_tab = {
            "dashboard": self.dashboard_tab,
            "input": self.input_tab,
            "charts": self.charts_tab,
            "history": self.history_tab,
        }

        if not self.la_admin:
            self.input_tab.nut_xoa.config(state="disabled")

    def _chuyen_tab(self, khoa: str) -> None:
        for tab in self._cac_tab.values():
            tab.pack_forget()
        tab_hien_tai = self._cac_tab[khoa]
        tab_hien_tai.pack(fill="both", expand=True)
        if khoa == "dashboard":
            self.dashboard_tab.refresh()
        elif khoa == "charts":
            self.charts_tab.refresh()
        elif khoa == "history":
            self.history_tab.refresh()

    def _lam_moi_tat_ca(self) -> None:
        self.dashboard_tab.refresh()
        self.charts_tab.refresh()
        self.history_tab.refresh()

    def _mo_doi_mat_khau(self) -> None:
        ChangePasswordDialog(self, self.api_client)

    def _dang_xuat(self) -> None:
        if not messagebox.askyesno("Xác nhận", "Bạn có chắc muốn đăng xuất?"):
            return
        self.api_client.logout()
        self.dang_xuat = True
        self.destroy()
