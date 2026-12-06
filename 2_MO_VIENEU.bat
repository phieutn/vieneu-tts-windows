@echo off
chcp 65001 >nul
if not exist "%~dp0scripts\khoi_dong.py" (
  echo.
  echo   ============================================================
  echo     BẠN CHƯA GIẢI NÉN!
  echo   ============================================================
  echo.
  echo   File này đang được mở từ bên trong file ZIP nên không chạy được.
  echo.
  echo   Cách làm:
  echo     1. Đóng cửa sổ này.
  echo     2. Bấm chuột phải vào file ZIP vừa tải về, chọn "Extract All" ^(Giải nén tất cả^).
  echo     3. Mở thư mục vừa giải nén, rồi nhấp đúp lại file 2_MO_VIENEU.bat.
  echo.
  pause
  exit /b 1
)
if not exist "%~dp0tools\venv\Scripts\pythonw.exe" (
  echo.
  echo   Chưa cài đặt. Hãy nhấp đúp file 1_CAI_DAT.bat trước nhé.
  echo.
  pause
  exit /b 1
)
start "" "%~dp0tools\venv\Scripts\pythonw.exe" "%~dp0scripts\khoi_dong.py"
