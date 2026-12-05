. "$PSScriptRoot\chung.ps1"
$Host.UI.RawUI.WindowTitle = 'VieNeu-TTS - ĐANG CHẠY (đóng cửa sổ này để tắt)'
Clear-Host
if (-not (Test-Path "$R\tools\venv\Scripts\vieneu-web.exe")) { Loi 'Chưa cài đặt. Hãy nhấp đúp 1_CAI_DAT.bat trước.' }
Write-Host ''
Write-Host '  Đang khởi động VieNeu-TTS... trình duyệt sẽ tự mở sau ít giây.' -ForegroundColor Cyan
Write-Host '  GIỮ cửa sổ này mở trong lúc dùng. Đóng nó khi muốn tắt VieNeu.' -ForegroundColor Yellow
Write-Host ''
$job = Start-Job -ScriptBlock {
  for ($i = 0; $i -lt 300; $i++) {
    Start-Sleep 2
    foreach ($port in 7860, 7861, 7862) {
      try { $r = Invoke-WebRequest -UseBasicParsing -TimeoutSec 2 "http://127.0.0.1:$port/"; if ($r.StatusCode -eq 200) { Start-Process "http://127.0.0.1:$port/"; return } } catch {}
    }
  }
}
& "$R\tools\venv\Scripts\vieneu-web.exe"
Stop-Job $job -ErrorAction SilentlyContinue
