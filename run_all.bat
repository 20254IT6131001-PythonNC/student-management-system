@echo off
chcp 65001 >nul
setlocal

rem Khoi chay dong thoi FastAPI (uvicorn) va GUI (Tkinter) tren Windows.
rem Kiem tra MongoDB da chay chua truoc khi khoi dong.

cd /d "%~dp0"

echo ============================================
echo   Quan ly sinh vien - Khoi chay ung dung
echo ============================================
echo.

echo [1/3] Kiem tra MongoDB (mongod) dang chay...
tasklist /FI "IMAGENAME eq mongod.exe" 2>nul | find /I "mongod.exe" >nul
if errorlevel 1 (
    echo.
    echo LOI: Khong tim thay tien trinh mongod.exe dang chay.
    echo Hay khoi dong MongoDB truoc ^(vi du: mo MongoDB Compass,
    echo hoac chay lenh "net start MongoDB" neu ban da cai dat MongoDB
    echo nhu mot Windows Service^).
    echo.
    pause
    exit /b 1
)
echo     -^> MongoDB dang chay. OK.
echo.

if not exist ".venv\Scripts\python.exe" (
    echo LOI: Khong tim thay .venv\Scripts\python.exe
    echo Hay tao virtual environment va cai dat requirements.txt truoc.
    pause
    exit /b 1
)

echo [2/3] Khoi dong FastAPI ^(uvicorn^) trong cua so rieng...
start "API - Quan ly sinh vien" cmd /k ".venv\Scripts\python.exe -m uvicorn api:app --host 127.0.0.1 --port 8000"

echo     -^> Doi FastAPI khoi dong xong...
timeout /t 4 /nobreak >nul

echo [3/3] Khoi dong GUI...
".venv\Scripts\python.exe" main.py

echo.
echo Da dong GUI. Cua so FastAPI van con chay o cua so rieng,
echo dong cua so do thu cong neu khong con dung nua.
endlocal
