# -*- coding: utf-8 -*-
"""Cửa sổ Đăng nhập / Đăng ký tài khoản."""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any, Dict, Optional

from gui.api_client import ApiClient, ApiError


class RegisterDialog(tk.Toplevel):
    """Hộp thoại đăng ký tài khoản mới."""

    def __init__(self, master: tk.Misc, api_client: ApiClient) -> None:
        super().__init__(master)
        self.api_client = api_client
        self.title("Đăng ký tài khoản")
        self.resizable(False, False)
        self.grab_set()
        self._tao_giao_dien()

    def _tao_giao_dien(self) -> None:
        khung = ttk.Frame(self, padding=16)
        khung.grid()

        ttk.Label(khung, text="Tên đăng nhập:").grid(row=0, column=0, sticky="w", pady=4)
        self.entry_username = ttk.Entry(khung, width=28)
        self.entry_username.grid(row=0, column=1, pady=4)

        ttk.Label(khung, text="Mật khẩu:").grid(row=1, column=0, sticky="w", pady=4)
        self.entry_password = ttk.Entry(khung, width=28, show="*")
        self.entry_password.grid(row=1, column=1, pady=4)

        ttk.Label(khung, text="Xác nhận mật khẩu:").grid(row=2, column=0, sticky="w", pady=4)
        self.entry_confirm = ttk.Entry(khung, width=28, show="*")
        self.entry_confirm.grid(row=2, column=1, pady=4)

        ttk.Button(khung, text="Đăng ký", command=self._dang_ky).grid(
            row=3, column=0, columnspan=2, pady=(12, 0)
        )

    def _dang_ky(self) -> None:
        username = self.entry_username.get().strip()
        password = self.entry_password.get()
        confirm = self.entry_confirm.get()

        if not username or not password:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu.")
            return
        if password != confirm:
            messagebox.showwarning("Sai xác nhận", "Mật khẩu xác nhận không khớp.")
            return

        try:
            self.api_client.register(username, password)
        except ApiError as loi:
            messagebox.showerror("Đăng ký thất bại", str(loi))
            return

        messagebox.showinfo("Thành công", "Đăng ký tài khoản thành công. Bạn có thể đăng nhập ngay.")
        self.destroy()


class LoginWindow(tk.Tk):
    """Cửa sổ đăng nhập chính, khởi chạy MainWindow khi đăng nhập thành công."""

    def __init__(self) -> None:
        super().__init__()
        self.api_client = ApiClient()
        self.title("Đăng nhập - Quản lý sinh viên")
        self.geometry("360x220")
        self.resizable(False, False)
        self.dang_nhap_thanh_cong: Optional[Dict[str, Any]] = None
        self._tao_giao_dien()

    def _tao_giao_dien(self) -> None:
        khung = ttk.Frame(self, padding=20)
        khung.pack(expand=True, fill="both")

        ttk.Label(khung, text="Đăng nhập hệ thống", font=("Segoe UI", 13, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(0, 12)
        )

        ttk.Label(khung, text="Tên đăng nhập:").grid(row=1, column=0, sticky="w", pady=4)
        self.entry_username = ttk.Entry(khung, width=26)
        self.entry_username.grid(row=1, column=1, pady=4)

        ttk.Label(khung, text="Mật khẩu:").grid(row=2, column=0, sticky="w", pady=4)
        self.entry_password = ttk.Entry(khung, width=26, show="*")
        self.entry_password.grid(row=2, column=1, pady=4)
        self.entry_password.bind("<Return>", lambda _sk: self._dang_nhap())

        khung_nut = ttk.Frame(khung)
        khung_nut.grid(row=3, column=0, columnspan=2, pady=(16, 0))
        ttk.Button(khung_nut, text="Đăng nhập", command=self._dang_nhap).pack(side="left", padx=4)
        ttk.Button(khung_nut, text="Đăng ký", command=self._mo_dang_ky).pack(side="left", padx=4)

    def _mo_dang_ky(self) -> None:
        RegisterDialog(self, self.api_client)

    def _dang_nhap(self) -> None:
        username = self.entry_username.get().strip()
        password = self.entry_password.get()
        if not username or not password:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập tên đăng nhập và mật khẩu.")
            return

        try:
            ket_qua = self.api_client.login(username, password)
        except ApiError as loi:
            messagebox.showerror("Đăng nhập thất bại", str(loi))
            return

        self.dang_nhap_thanh_cong = ket_qua
        self.destroy()
