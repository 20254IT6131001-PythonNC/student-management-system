# -*- coding: utf-8 -*-
"""Tab Lịch sử: danh sách sinh viên dạng bảng, có tìm kiếm."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Callable, List, Optional

from gui.api_client import ApiClient, ApiError
from utils.exporter import export_students_to_csv, read_students_from_csv
from utils.validators import Validator

SO_LOI_TOI_DA_HIEN_THI = 10

COLUMNS = ("MaSV", "HoTen", "NgaySinh", "GioiTinh", "Email", "SoDienThoai", "MaLop", "Diem")
COLUMN_LABELS = {
    "MaSV": "Mã SV",
    "HoTen": "Họ tên",
    "NgaySinh": "Ngày sinh",
    "GioiTinh": "Giới tính",
    "Email": "Email",
    "SoDienThoai": "SĐT",
    "MaLop": "Mã lớp",
    "Diem": "Điểm",
}
COLUMN_WIDTHS = {
    "MaSV": 80,
    "HoTen": 160,
    "NgaySinh": 90,
    "GioiTinh": 70,
    "Email": 180,
    "SoDienThoai": 100,
    "MaLop": 80,
    "Diem": 60,
}


class HistoryTab(ttk.Frame):
    """Danh sách toàn bộ sinh viên với ô tìm kiếm theo Mã SV / Họ tên."""

    def __init__(
        self,
        master: tk.Misc,
        api_client: ApiClient,
        on_select: Optional[Callable[[dict], None]] = None,
        on_thay_doi: Optional[Callable[[], None]] = None,
    ) -> None:
        super().__init__(master, padding=16)
        self.api_client = api_client
        self.on_select = on_select
        self.on_thay_doi = on_thay_doi
        self.students_cache: List[dict] = []
        self._tao_giao_dien()

    def _tao_giao_dien(self) -> None:
        thanh_cong_cu = ttk.Frame(self)
        thanh_cong_cu.pack(fill="x")

        ttk.Label(thanh_cong_cu, text="Lịch sử sinh viên", font=("Segoe UI", 14, "bold")).pack(
            side="left"
        )
        ttk.Button(thanh_cong_cu, text="Xuất CSV", command=self.on_export_csv).pack(
            side="right", padx=4
        )
        ttk.Button(thanh_cong_cu, text="Nhập CSV", command=self.on_import_csv).pack(
            side="right", padx=4
        )

        khung_tim = ttk.Frame(self)
        khung_tim.pack(fill="x", pady=(12, 8))
        ttk.Label(khung_tim, text="Tìm kiếm (Mã SV / Họ tên):").pack(side="left")
        self.entry_tim = ttk.Entry(khung_tim, width=30)
        self.entry_tim.pack(side="left", padx=6)
        self.entry_tim.bind("<Return>", lambda _sk: self.on_search())
        ttk.Button(khung_tim, text="Tìm kiếm", command=self.on_search).pack(side="left", padx=4)
        ttk.Button(khung_tim, text="Làm mới", command=self.refresh).pack(side="left", padx=4)

        khung_bang = ttk.Frame(self)
        khung_bang.pack(fill="both", expand=True)

        self.tree = ttk.Treeview(khung_bang, columns=COLUMNS, show="headings")
        for cot in COLUMNS:
            self.tree.heading(cot, text=COLUMN_LABELS[cot])
            self.tree.column(cot, width=COLUMN_WIDTHS[cot])
        self.tree.pack(side="left", fill="both", expand=True)

        thanh_cuon = ttk.Scrollbar(khung_bang, orient="vertical", command=self.tree.yview)
        thanh_cuon.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=thanh_cuon.set)

        self.tree.bind("<<TreeviewSelect>>", self._khi_chon_dong)

    def _nap_du_lieu(self, sinh_vien: List[dict]) -> None:
        self.students_cache = sinh_vien
        self.tree.delete(*self.tree.get_children())
        for sv in sinh_vien:
            gia_tri = [sv.get(cot, "") if sv.get(cot) is not None else "" for cot in COLUMNS]
            self.tree.insert("", "end", iid=sv["MaSV"], values=gia_tri)

    def refresh(self) -> None:
        try:
            sinh_vien = self.api_client.get_students()
        except ApiError as loi:
            messagebox.showerror("Lỗi tải dữ liệu", str(loi))
            return
        self._nap_du_lieu(sinh_vien)

    def on_search(self) -> None:
        """Tìm kiếm sinh viên qua GET /students/search; rỗng thì lấy toàn bộ."""
        tu_khoa = self.entry_tim.get().strip()
        try:
            if tu_khoa:
                sinh_vien = self.api_client.search_students(tu_khoa)
            else:
                sinh_vien = self.api_client.get_students()
        except ApiError as loi:
            messagebox.showerror("Lỗi tải dữ liệu", str(loi))
            return

        self._nap_du_lieu(sinh_vien)

    def _get_selected_student(self) -> Optional[dict]:
        """Trả về sinh viên đang được chọn, tra cứu theo MaSV trong cache."""
        lua_chon = self.tree.selection()
        if not lua_chon:
            return None
        masv = lua_chon[0]
        for sv in self.students_cache:
            if sv.get("MaSV") == masv:
                return sv
        return None

    def _khi_chon_dong(self, _sự_kiện=None) -> None:
        sv = self._get_selected_student()
        if sv and self.on_select:
            self.on_select(sv)

    def on_export_csv(self) -> None:
        """Xuất danh sách sinh viên ĐANG hiển thị trên bảng (đã tôn trọng bộ lọc) ra CSV."""
        if not self.students_cache:
            messagebox.showinfo("Không có dữ liệu", "Không có sinh viên nào để xuất.")
            return

        duong_dan = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("Tệp CSV", "*.csv")],
            title="Chọn nơi lưu file CSV",
        )
        if not duong_dan:
            return

        try:
            export_students_to_csv(self.students_cache, duong_dan)
        except OSError as loi:
            messagebox.showerror("Xuất CSV thất bại", f"Không thể ghi file: {loi}")
            return

        messagebox.showinfo(
            "Xuất CSV thành công", f"Đã xuất {len(self.students_cache)} sinh viên ra file CSV."
        )

    def on_import_csv(self) -> None:
        """Đọc file CSV, validate từng dòng rồi gọi POST /students. Lỗi ở một dòng không dừng cả tiến trình."""
        duong_dan = filedialog.askopenfilename(
            defaultextension=".csv",
            filetypes=[("Tệp CSV", "*.csv")],
            title="Chọn file CSV để nhập",
        )
        if not duong_dan:
            return

        try:
            danh_sach = read_students_from_csv(duong_dan)
        except OSError as loi:
            messagebox.showerror("Nhập CSV thất bại", f"Không thể đọc file: {loi}")
            return

        so_thanh_cong = 0
        danh_sach_loi: List[str] = []

        for so_thu_tu, sv in enumerate(danh_sach, start=2):  # dòng 1 là header
            loi_hop_le = Validator.validate_all(sv)
            if loi_hop_le:
                danh_sach_loi.append(f"Dòng {so_thu_tu} (Mã SV '{sv.get('MaSV', '?')}'): {'; '.join(loi_hop_le)}")
                continue
            try:
                self.api_client.create_student(sv)
                so_thanh_cong += 1
            except ApiError as loi_api:
                danh_sach_loi.append(f"Dòng {so_thu_tu} (Mã SV '{sv.get('MaSV', '?')}'): {loi_api}")

        thong_diep = f"Nhập thành công {so_thanh_cong} sinh viên. Bỏ qua {len(danh_sach_loi)} dòng lỗi."
        if danh_sach_loi:
            chi_tiet = "\n".join(danh_sach_loi[:SO_LOI_TOI_DA_HIEN_THI])
            if len(danh_sach_loi) > SO_LOI_TOI_DA_HIEN_THI:
                chi_tiet += f"\n... và {len(danh_sach_loi) - SO_LOI_TOI_DA_HIEN_THI} lỗi khác."
            thong_diep += f"\n\nChi tiết lỗi:\n{chi_tiet}"

        messagebox.showinfo("Kết quả nhập CSV", thong_diep)

        self.refresh()
        if self.on_thay_doi:
            self.on_thay_doi()
