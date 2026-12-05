. "$PSScriptRoot\chung.ps1"
$Host.UI.RawUI.WindowTitle = 'VieNeu-TTS - ĐANG CHẠY (đóng cửa sổ này để tắt)'
Clear-Host
if (-not (Test-Path $PY)) { Loi 'Chưa cài đặt. Hãy nhấp đúp 1_CAI_DAT.bat trước.' }
Write-Host ''
Write-Host '  Đang khởi động VieNeu-TTS... trình duyệt sẽ tự mở sau ít giây.' -ForegroundColor Cyan
Write-Host '  GIỮ cửa sổ này mở trong lúc dùng. Đóng nó khi muốn tắt VieNeu.' -ForegroundColor Yellow
Write-Host ''
$env:HF_HUB_OFFLINE = '1'
& $PY "$R\scripts\giao_dien.py"
if ($LASTEXITCODE -ne 0) { Loi 'VieNeu-TTS dừng do lỗi (xem dòng chữ phía trên).' }
