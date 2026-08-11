# -*- coding: utf-8 -*-
"""Tab Nhập liệu: thêm / cập nhật / xóa sinh viên."""

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, Optional

from gui.api_client import ApiClient, ApiError
from utils.validators import Validator

CAC_TRUONG = [
    ("MaSV", "Mã sinh viên"),
    ("HoTen", "Họ tên"),
    ("NgaySinh", "Ngày sinh (dd/mm/yyyy)"),
    ("Email", "Email"),
    ("SoDienThoai", "Số điện thoại"),
    ("DiaChi", "Địa chỉ"),
    ("MaLop", "Mã lớp"),
    ("TenLop", "Tên lớp"),
    ("Diem", "Điểm (0-10, có thể để trống)"),
]


class InputTab(ttk.Frame):
    """Form nhập thông tin sinh viên và các nút Thêm/Cập nhật/Xóa/Làm mới."""

    def __init__(
        self,
        master: tk.Misc,
        api_client: ApiClient,
        on_thay_doi: Optional[Callable[[], None]] = None,
    ) -> None:
        super().__init__(master, padding=16)
        self.api_client = api_client
        self.on_thay_doi = on_thay_doi
        self.entries = {}
        self._tao_giao_dien()

    def _tao_giao_dien(self) -> None:
        ttk.Label(self, text="Thêm / Sửa sinh viên", font=("Segoe UI", 14, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 12)
        )

        for hang, (khoa, nhan) in enumerate(CAC_TRUONG, start=1):
            ttk.Label(self, text=f"{nhan}:").grid(row=hang, column=0, sticky="w", pady=3)
            if khoa == "GioiTinh":
                widget = ttk.Combobox(self, values=["Nam", "Nữ"], width=27, state="readonly")
            else:
                widget = ttk.Entry(self, width=30)
            widget.grid(row=hang, column=1, pady=3, sticky="w")
            self.entries[khoa] = widget

        hang_gioitinh = len(CAC_TRUONG) + 1
        ttk.Label(self, text="Giới tính:").grid(row=hang_gioitinh, column=0, sticky="w", pady=3)
        self.entries["GioiTinh"] = ttk.Combobox(self, values=["Nam", "Nữ"], width=27, state="readonly")
        self.entries["GioiTinh"].grid(row=hang_gioitinh, column=1, pady=3, sticky="w")

        khung_nut = ttk.Frame(self)
        khung_nut.grid(row=hang_gioitinh + 1, column=0, columnspan=2, pady=(16, 0))
        ttk.Button(khung_nut, text="Thêm mới", command=self.on_add).pack(side="left", padx=4)
        self.nut_cap_nhat = ttk.Button(khung_nut, text="Cập nhật", command=self.on_update)
        self.nut_cap_nhat.pack(side="left", padx=4)
        self.nut_xoa = ttk.Button(khung_nut, text="Xóa", command=self.on_delete)
        self.nut_xoa.pack(side="left", padx=4)
        ttk.Button(khung_nut, text="Làm mới form", command=self.clear_form).pack(side="left", padx=4)

    def _lay_du_lieu_form(self) -> dict:
        du_lieu = {}
        for khoa, widget in self.entries.items():
            gia_tri = widget.get().strip()
            du_lieu[khoa] = gia_tri if gia_tri else None
        return du_lieu

    def clear_form(self) -> None:
        for widget in self.entries.values():
            if isinstance(widget, ttk.Combobox):
                widget.set("")
            else:
                widget.delete(0, tk.END)

    def _bao_thay_doi(self) -> None:
        if self.on_thay_doi:
            self.on_thay_doi()

    def on_add(self) -> None:
        du_lieu = self._lay_du_lieu_form()
        loi = Validator.validate_all(du_lieu)
        if loi:
            messagebox.showwarning("Dữ liệu chưa hợp lệ", "\n".join(loi))
            return
        if du_lieu.get("Diem") is not None:
            du_lieu["Diem"] = float(du_lieu["Diem"])

        try:
            self.api_client.create_student(du_lieu)
        except ApiError as loi_api:
            messagebox.showerror("Thêm sinh viên thất bại", str(loi_api))
            return

        messagebox.showinfo("Thành công", f"Đã thêm sinh viên '{du_lieu['MaSV']}'.")
        self.clear_form()
        self._bao_thay_doi()

    def on_update(self) -> None:
        """Cập nhật sinh viên: gửi mọi trường (trừ MaSV) đang có dữ liệu trên form."""
        masv = self.entries["MaSV"].get().strip()
        if not masv:
            messagebox.showwarning("Thiếu mã sinh viên", "Vui lòng nhập Mã sinh viên cần cập nhật.")
            return

        du_lieu = {
            "HoTen": self.entries["HoTen"].get().strip() or None,
            "NgaySinh": self.entries["NgaySinh"].get().strip() or None,
            "GioiTinh": self.entries["GioiTinh"].get().strip() or None,
            "Email": self.entries["Email"].get().strip() or None,
            "SoDienThoai": self.entries["SoDienThoai"].get().strip() or None,
            "DiaChi": self.entries["DiaChi"].get().strip() or None,
            "MaLop": self.entries["MaLop"].get().strip() or None,
            "TenLop": self.entries["TenLop"].get().strip() or None,
            "Diem": self.entries["Diem"].get().strip() or None,
        }
        du_lieu = {k: v for k, v in du_lieu.items() if v is not None}
        if not du_lieu:
            messagebox.showwarning("Thiếu dữ liệu", "Vui lòng nhập ít nhất một trường để cập nhật.")
            return
        if "Diem" in du_lieu:
            loi_diem = Validator.check_diem(du_lieu["Diem"])
            if loi_diem:
                messagebox.showwarning("Dữ liệu chưa hợp lệ", loi_diem)
                return
            du_lieu["Diem"] = float(du_lieu["Diem"])

        try:
            self.api_client.update_student(masv, du_lieu)
        except ApiError as loi_api:
            messagebox.showerror("Cập nhật thất bại", str(loi_api))
            return

        messagebox.showinfo("Thành công", f"Đã cập nhật sinh viên '{masv}'.")
        self._bao_thay_doi()

    def on_delete(self) -> None:
        masv = self.entries["MaSV"].get().strip()
        if not masv:
            messagebox.showwarning("Thiếu mã sinh viên", "Vui lòng nhập Mã sinh viên cần xóa.")
            return
        if not messagebox.askyesno("Xác nhận", f"Bạn có chắc muốn xóa sinh viên '{masv}'?"):
            return

        try:
            self.api_client.delete_student(masv)
        except ApiError as loi_api:
            messagebox.showerror("Xóa thất bại", str(loi_api))
            return

        messagebox.showinfo("Thành công", f"Đã xóa sinh viên '{masv}'.")
        self.clear_form()
        self._bao_thay_doi()

    def load_student(self, sinh_vien: dict) -> None:
        """Đổ dữ liệu một sinh viên lên form (dùng khi chọn dòng ở tab Lịch sử)."""
        self.clear_form()
        for khoa, widget in self.entries.items():
            gia_tri = sinh_vien.get(khoa)
            if gia_tri is None:
                continue
            if isinstance(widget, ttk.Combobox):
                widget.set(str(gia_tri))
            else:
                widget.insert(0, str(gia_tri))
