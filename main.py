# -*- coding: utf-8 -*-
"""Điểm khởi chạy GUI: LoginWindow -> MainWindow."""

from gui.login_window import LoginWindow
from gui.main_window import MainWindow


class App:
    """Điều phối vòng đời GUI: đăng nhập rồi mở cửa sổ chính."""

    def __init__(self) -> None:
        self.root = None

    def run(self) -> None:
        while True:
            dang_nhap = LoginWindow()
            dang_nhap.mainloop()

            if not dang_nhap.dang_nhap_thanh_cong:
                return

            self.root = MainWindow(dang_nhap.dang_nhap_thanh_cong, dang_nhap.api_client)
            self.root.mainloop()

            if not self.root.dang_xuat:
                return


if __name__ == "__main__":
    App().run()
