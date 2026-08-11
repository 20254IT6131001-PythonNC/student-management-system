# -*- coding: utf-8 -*-
"""Tab Thống kê: vẽ biểu đồ Matplotlib từ dữ liệu đã tổng hợp (GET /statistics)."""

import tkinter as tk
from tkinter import messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from gui.api_client import ApiClient, ApiError
from utils.chart_generator import (
    class_bar_chart,
    gender_pie_chart,
    grade_bar_chart,
    score_distribution_chart,
)


class ChartsTab(ttk.Frame):
    """Hiển thị 4 biểu đồ thống kê sinh viên theo lưới 2x2."""

    def __init__(self, master: tk.Misc, api_client: ApiClient) -> None:
        super().__init__(master, padding=16)
        self.api_client = api_client
        self._khung_bieu_do = ttk.Frame(self)
        self._canvases = []
        self._tao_giao_dien()

    def _tao_giao_dien(self) -> None:
        thanh_cong_cu = ttk.Frame(self)
        thanh_cong_cu.pack(fill="x")
        ttk.Label(thanh_cong_cu, text="Thống kê", font=("Segoe UI", 14, "bold")).pack(side="left")
        ttk.Button(thanh_cong_cu, text="Làm mới", command=self.refresh).pack(side="right")

        self._khung_bieu_do.pack(fill="both", expand=True, pady=(12, 0))

    def refresh(self) -> None:
        try:
            thong_ke = self.api_client.get_statistics()
        except ApiError as loi:
            messagebox.showerror("Lỗi tải dữ liệu", str(loi))
            return

        for canvas in self._canvases:
            canvas.get_tk_widget().destroy()
        self._canvases.clear()

        by_gender = thong_ke.get("by_gender", {})
        by_class = thong_ke.get("by_class", [])
        by_grade = thong_ke.get("by_grade", [])

        cac_bieu_do = [
            gender_pie_chart(by_gender),
            class_bar_chart(by_class),
            score_distribution_chart(by_grade),
            grade_bar_chart(by_grade),
        ]
        for vi_tri, fig in enumerate(cac_bieu_do):
            hang, cot = divmod(vi_tri, 2)
            canvas = FigureCanvasTkAgg(fig, master=self._khung_bieu_do)
            canvas.draw()
            canvas.get_tk_widget().grid(row=hang, column=cot, padx=8, pady=8)
            self._canvases.append(canvas)
