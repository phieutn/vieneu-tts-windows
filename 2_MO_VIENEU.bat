@echo off
chcp 65001 >nul
if not exist "%~dp0scripts\mo_vieneu.ps1" (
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
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\mo_vieneu.ps1"
