. "$PSScriptRoot\chung.ps1"
$Host.UI.RawUI.WindowTitle = 'Giọng Đọc AI - ĐANG CHẠY (đóng cửa sổ này để tắt)'
Clear-Host
if (-not (Test-Path $PY)) { Loi 'Chưa cài đặt. Hãy nhấp đúp 1_CAI_DAT.bat trước.' }
Write-Host ''
Write-Host '  Đang khởi động Giọng Đọc AI... trình duyệt sẽ tự mở sau ít giây.' -ForegroundColor Cyan
Write-Host '  Nếu trình duyệt không tự mở, hãy mở Chrome và vào địa chỉ:  http://127.0.0.1:7860' -ForegroundColor White
Write-Host '  GIỮ cửa sổ này mở trong lúc dùng. Đóng nó khi muốn tắt app.' -ForegroundColor Yellow
Write-Host ''
& $PY "$R\scripts\giao_dien.py"
if ($LASTEXITCODE -ne 0) { Loi 'App dừng do lỗi (xem dòng chữ phía trên).' }
