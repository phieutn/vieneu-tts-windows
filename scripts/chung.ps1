# Cai dat chung: moi thu nam trong thu muc nay
$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'
chcp 65001 > $null
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$R = Split-Path -Parent $PSScriptRoot
Set-Location $R
$env:UV_PYTHON_INSTALL_DIR = "$R\tools\python"
$env:UV_CACHE_DIR = "$R\tools\cache"
$env:UV_PYTHON_PREFERENCE = 'only-managed'
$env:HF_HOME = "$R\tools\models"
$env:HF_HUB_DISABLE_SYMLINKS_WARNING = '1'
$env:HF_HUB_DISABLE_TELEMETRY = '1'
$env:GRADIO_ANALYTICS_ENABLED = 'False'
$env:GRADIO_SHARE = 'False'
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONWARNINGS = 'ignore'
$UV = "$R\tools\uv\uv.exe"
$PY = "$R\tools\venv\Scripts\python.exe"
function Loi($t) {
  Write-Host ''
  Write-Host "  CÓ LỖI: $t" -ForegroundColor Red
  Write-Host '  Hãy chụp màn hình này và để lại bình luận dưới video, mình sẽ hỗ trợ nhé!' -ForegroundColor Yellow
  Write-Host ''
  Read-Host '  Nhấn Enter để đóng'
  exit 1
}
