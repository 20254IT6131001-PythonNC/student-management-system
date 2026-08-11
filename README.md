# Student Management System — Tkinter + FastAPI + MongoDB

Ứng dụng quản lý sinh viên: Tkinter (GUI), FastAPI (REST API), MongoDB (dữ liệu).

## 1. Giới thiệu

Chức năng:

- Đăng nhập / Đăng ký tài khoản (mật khẩu băm bằng PBKDF2, không lưu plaintext).
- Phân quyền admin/user bằng token lưu bộ nhớ: mọi người dùng đăng nhập được thêm/sửa
  sinh viên, chỉ admin được xóa. Đổi mật khẩu ngay trong ứng dụng.
- Dashboard: tổng số sinh viên, số lớp, thống kê giới tính, số sinh viên xếp loại Giỏi —
  toàn bộ số liệu do MongoDB Aggregation Pipeline tính sẵn (không đếm bằng Python).
- Thêm / Sửa (đầy đủ các trường, trừ Mã SV) / Xóa sinh viên.
- Lịch sử: danh sách + tìm kiếm (gọi thẳng `GET /students/search`) bằng `ttk.Treeview`.
- Xuất danh sách đang hiển thị ra CSV (tôn trọng bộ lọc tìm kiếm) và nhập sinh viên
  hàng loạt từ CSV, có báo cáo dòng lỗi mà không dừng cả quá trình.
- Thống kê bằng biểu đồ Matplotlib (giới tính, theo lớp, xếp loại học lực — 4 biểu đồ
  dạng lưới 2x2), dữ liệu lấy từ `GET /statistics`.
- REST API đầy đủ CRUD + tìm kiếm + thống kê + auth (token, đổi mật khẩu).
- Ghi log ra console và file `app.log` cho mọi thao tác thêm/sửa/xóa và lỗi (không log
  mật khẩu/password_hash).

## 2. Hướng dẫn cài đặt và chạy (dành cho người mới bắt đầu)

Mục này viết cho người **chưa từng cài Python/MongoDB bao giờ**. Nếu bạn đã quen thuộc,
có thể bỏ qua và dùng các lệnh tóm tắt ở mục 6-9 bên dưới.

### Bước 1 — Cài MongoDB Community Server

1. Vào trang tải MongoDB Community Server, chọn phiên bản cho Windows, tải file `.msi`.
2. Chạy file `.msi` vừa tải, chọn kiểu cài đặt **Complete**.
3. Ở màn hình "Service Configuration", để nguyên mặc định:
   - Chạy MongoDB như một **Windows Service** (tự khởi động cùng máy).
   - Tên service mặc định là `MongoDB`.
4. Có thể bỏ chọn cài **MongoDB Compass** (công cụ xem dữ liệu bằng giao diện) nếu muốn,
   không bắt buộc để chạy ứng dụng này, nhưng khá hữu ích để xem thử dữ liệu.
5. Sau khi cài xong, MongoDB sẽ tự chạy nền. Kiểm tra bằng cách mở PowerShell và gõ:

   ```powershell
   Get-Service -Name MongoDB
   ```

   Nếu cột `Status` hiện `Running` là MongoDB đã sẵn sàng. Nếu hiện `Stopped`, chạy:

   ```powershell
   net start MongoDB
   ```

   (Cửa sổ PowerShell/CMD cần mở với quyền Administrator để chạy `net start`.)

### Bước 2 — Cài Python

1. Vào trang tải Python chính thức, tải bản Python 3.11 trở lên cho Windows.
2. Khi cài đặt, **nhớ tích chọn "Add python.exe to PATH"** ở màn hình đầu tiên trước khi
   bấm Install — bước này rất hay bị bỏ sót và gây lỗi "python không phải lệnh nội bộ".
3. Kiểm tra lại bằng PowerShell:

   ```powershell
   python --version
   ```

   Phải hiện ra số phiên bản (ví dụ `Python 3.12.4`), không phải lỗi.

### Bước 3 — Tải project và cài thư viện

Dự án này đã có sẵn virtual environment `.venv` trong thư mục. Mở PowerShell tại thư mục
dự án (nhấn giữ Shift rồi chuột phải trong thư mục → "Open PowerShell window here"):

```powershell
cd "C:\Users\ADMIN\Desktop\Add API"
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

- Nếu PowerShell báo lỗi không cho chạy script (`... cannot be loaded because running
  scripts is disabled ...`), mở PowerShell với quyền Administrator và chạy một lần:

  ```powershell
  Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
  ```

  rồi thử lại `Activate.ps1`.
- Khi kích hoạt thành công, đầu dòng lệnh sẽ hiện `(.venv)`.
- Nếu chưa có sẵn `.venv`, tạo mới bằng: `python -m venv .venv` rồi lặp lại các bước trên.

### Bước 4 — Sinh dữ liệu mẫu (khuyến nghị, để không thấy Dashboard/Thống kê trống)

```powershell
python scripts\seed_data.py --count 100
```

### Bước 5 — Chạy ứng dụng

Cách đơn giản nhất: bấm đúp vào file `run_all.bat` trong thư mục dự án (xem mục 10). Nó
sẽ tự kiểm tra MongoDB, mở FastAPI, rồi mở giao diện Tkinter.

Hoặc chạy thủ công bằng 2 cửa sổ PowerShell riêng (xem chi tiết ở mục 7 và 9):

1. Cửa sổ 1: chạy FastAPI (`python -m uvicorn api:app --reload`).
2. Cửa sổ 2: chạy GUI (`python main.py`).

### Bước 6 — Dùng thử

1. Ở màn hình đăng nhập, bấm "Đăng ký" để tạo tài khoản đầu tiên.
2. Đăng nhập lại bằng tài khoản vừa tạo.
3. Xem Dashboard, thử thêm/sửa/xóa sinh viên, xem Thống kê, thử Xuất/Nhập CSV ở tab
   Lịch sử.

Lưu ý: tài khoản đăng ký qua GUI mặc định có quyền `user` (không xóa được sinh viên).
Để có tài khoản `admin`, gọi `POST /auth/register` với `"role": "admin"` qua Swagger
(`http://127.0.0.1:8000/docs`) — xem mục 8.

## 3. Kiến trúc

```text
Tkinter GUI
     │ HTTP (requests)
     ▼
FastAPI (api.py)
     │
     ▼
database/db_manager.py
     │
     ▼
MongoDB (QuanLySinhVien.students / QuanLySinhVien.users)
```

GUI **không truy cập MongoDB trực tiếp** — mọi thao tác đi qua FastAPI.

## 4. Cấu trúc project

```text
student-management/
│
├── main.py                    # Điểm khởi chạy GUI (Login -> MainWindow, vòng lặp đăng xuất)
├── api.py                     # FastAPI REST API
├── build.spec                 # Cấu hình PyInstaller (đóng gói GUI thành .exe)
├── run_all.bat                # Khởi chạy FastAPI + GUI, kiểm tra MongoDB trước
│
├── database/
│   ├── __init__.py
│   └── db_manager.py          # Toàn bộ thao tác MongoDB (kể cả aggregation thống kê)
│
├── gui/
│   ├── login_window.py        # Đăng nhập / Đăng ký
│   ├── main_window.py         # Sidebar + điều hướng tab + Đổi mật khẩu + Đăng xuất
│   ├── api_client.py          # HTTP client dùng chung cho GUI (tự gắn token)
│   └── components/
│       ├── dashboard_tab.py
│       ├── input_tab.py
│       ├── charts_tab.py
│       └── history_tab.py     # Có nút Xuất CSV / Nhập CSV
│
├── models/
│   ├── student.py              # Student (dataclass) + Pydantic models
│   └── user.py                 # User (dataclass) + hashing mật khẩu
│
├── utils/
│   ├── validators.py
│   ├── chart_generator.py      # Vẽ biểu đồ từ dữ liệu /statistics đã tổng hợp
│   ├── exporter.py             # Xuất/đọc CSV
│   ├── logger.py               # Cấu hình logging (console + app.log)
│   └── helpers.py
│
├── scripts/
│   └── seed_data.py            # Sinh dữ liệu sinh viên mẫu để demo
│
├── tests/
│   ├── conftest.py             # Fixture mongomock dùng chung
│   ├── test_basic.py
│   ├── test_api.py
│   └── test_exporter.py
│
├── requirements.txt
└── README.md
```

## 5. MongoDB

MongoDB local mặc định:

```text
mongodb://localhost:27017/
```

Database: `QuanLySinhVien` — Collections: `students`, `users`.

Có thể đổi bằng biến môi trường (hoặc file `.env`, xem `.env.example`):

```powershell
$env:MONGO_URI="mongodb://localhost:27017/"
```

## 6. Virtual environment (Windows PowerShell)

```powershell
cd "C:\Users\ADMIN\Desktop\Add API"
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Nếu báo `No module named uvicorn`:

```powershell
python -m pip install uvicorn
```

## 7. Chạy FastAPI

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn api:app --reload
```

- API: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

## 8. API

Xác thực dùng token lưu trong bộ nhớ: đăng nhập (`POST /auth/login`) trả về `token`,
gắn vào header `Authorization: Bearer <token>` cho các request cần quyền. Đây là giải
pháp đơn giản phù hợp bài tập lớn — hệ thống thực tế nên dùng JWT.

| Method | Endpoint | Chức năng | Yêu cầu quyền |
|---|---|---|---|
| GET | `/students` | Lấy danh sách | Công khai |
| GET | `/students/search?q=` | Tìm kiếm theo MaSV/HoTen | Công khai |
| GET | `/students/{masv}` | Lấy một sinh viên | Công khai |
| POST | `/students` | Thêm sinh viên | Đăng nhập |
| PUT | `/students/{masv}` | Cập nhật (mọi trường trừ MaSV) | Đăng nhập |
| DELETE | `/students/{masv}` | Xóa sinh viên | Admin |
| GET | `/statistics` | Thống kê tổng hợp (MongoDB Aggregation) | Công khai |
| POST | `/auth/register` | Đăng ký tài khoản | Công khai |
| POST | `/auth/login` | Đăng nhập, trả về token | Công khai |
| POST | `/auth/logout` | Hủy token hiện tại | Đăng nhập |
| POST | `/auth/change-password` | Đổi mật khẩu | Đăng nhập |
| GET | `/health` | Kiểm tra API + MongoDB | Công khai |

## 9. Chạy GUI

```powershell
.\.venv\Scripts\Activate.ps1
python main.py
```

Phải chạy FastAPI trước khi chạy GUI. Nếu FastAPI hoặc MongoDB không chạy, GUI hiển thị `messagebox` báo lỗi thay vì crash.

Vai trò tài khoản hiển thị trên sidebar; người dùng không phải admin sẽ bị vô hiệu hóa
nút Xóa. Đổi mật khẩu và Đăng xuất cũng nằm trên sidebar.

## 10. Đóng gói ứng dụng

### 10.1. Chạy nhanh bằng run_all.bat

Bấm đúp `run_all.bat` (hoặc chạy từ PowerShell/CMD). Script sẽ:

1. Kiểm tra tiến trình `mongod.exe` có đang chạy không — nếu không, báo lỗi và dừng lại
   thay vì mở GUI rồi mới báo lỗi kết nối.
2. Mở FastAPI (`uvicorn`) trong một cửa sổ CMD riêng, cổng 8000.
3. Chờ vài giây rồi mở GUI (`python main.py`) trong cửa sổ hiện tại.

Đóng cửa sổ GUI sẽ không tự đóng cửa sổ FastAPI — đóng thủ công cửa sổ đó nếu không
dùng nữa.

### 10.2. Đóng gói GUI thành .exe bằng PyInstaller

`build.spec` đóng gói riêng phần GUI (`main.py`) thành một file `.exe` duy nhất
(onefile), không hiện cửa sổ console, có gộp sẵn dữ liệu matplotlib. **Lưu ý**: file
`.exe` này chỉ thay thế `python main.py` — FastAPI (`api.py`) và MongoDB vẫn phải được
khởi động riêng (dùng `run_all.bat`, hoặc build thêm một `.exe` khác cho `api.py`).

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install pyinstaller
pyinstaller build.spec
```

Kết quả nằm ở `dist\QuanLySinhVien.exe`. Thư mục `build\` và file `QuanLySinhVien.spec`
tự sinh (nếu có, khác với `build.spec` mà ta tự viết) có thể xóa sau khi build xong.

## 11. Sinh dữ liệu mẫu (seed_data.py)

Dùng để demo Dashboard/Thống kê không bị rỗng, không cần FastAPI đang chạy (gọi thẳng MongoDB):

```powershell
.\.venv\Scripts\Activate.ps1
python scripts/seed_data.py --count 100
python scripts/seed_data.py --count 50 --reset   # xóa sạch sinh viên cũ trước khi seed
```

## 12. Testing

```powershell
python -m compileall .
python -m pytest
```

- `tests/test_basic.py` — validation, model Student/User, hashing mật khẩu, tìm kiếm
  (`database.search_students()` với MongoDB giả lập `mongomock`) — không cần MongoDB thật.
- `tests/test_api.py` — gọi thẳng FastAPI bằng `TestClient` + `mongomock`: thêm/sửa/xóa
  sinh viên, các mã lỗi 404/409/422, và cấu trúc `GET /statistics`.
- `tests/test_exporter.py` — xuất/đọc CSV bằng `tmp_path`.

## 13. Kiểm tra nhanh

1. `python -m uvicorn api:app --reload` rồi mở `http://127.0.0.1:8000/docs`.
2. `python scripts/seed_data.py --count 100 --reset` để có dữ liệu demo.
3. Test `POST /auth/register`, `POST /auth/login` (lấy token), `POST /auth/change-password`.
4. Test `GET /students`, `POST /students`, `PUT /students/{masv}`, `DELETE /students/{masv}`
   (dán token vào nút Authorize trên Swagger để test các endpoint cần quyền).
5. Test `GET /statistics`.
6. `python main.py` → đăng ký/đăng nhập → thử Dashboard, Nhập liệu, Thống kê, Lịch sử
   (kể cả Xuất CSV / Nhập CSV), Đổi mật khẩu, Đăng xuất.
