. "$PSScriptRoot\chung.ps1"
$Host.UI.RawUI.WindowTitle = 'Giọng Đọc AI - Cài đặt'
Clear-Host
Write-Host ''
Write-Host '  ==================================================' -ForegroundColor Cyan
Write-Host '   CÀI ĐẶT GIỌNG ĐỌC AI TIẾNG VIỆT (kênh Tech Dễ Hiểu)' -ForegroundColor Cyan
Write-Host '   Miễn phí - Mã nguồn mở - Chạy offline trên máy bạn' -ForegroundColor Cyan
Write-Host '  ==================================================' -ForegroundColor Cyan
Write-Host "  Thư mục cài: $R" -ForegroundColor DarkGray
Write-Host '  Mọi thứ nằm gọn trong thư mục này. Muốn gỡ: xóa thư mục là xong.' -ForegroundColor DarkGray
function Buoc($n, $t) { Write-Host ''; Write-Host "  [$n/6] $t" -ForegroundColor Green }

Buoc 1 'Tải công cụ uv (khoảng 20 MB)...'
if (-not (Test-Path $UV)) {
  New-Item -ItemType Directory -Force "$R\tools" | Out-Null
  curl.exe -L --fail --progress-bar -o "$R\tools\uv.zip" 'https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip'
  if ($LASTEXITCODE -ne 0) { Loi 'Không tải được uv. Kiểm tra kết nối mạng rồi chạy lại.' }
  Expand-Archive -Force "$R\tools\uv.zip" "$R\tools\uv"
  Remove-Item "$R\tools\uv.zip"
}
if (-not (Test-Path $UV)) { Loi 'Không tìm thấy uv.exe sau khi giải nén.' }
Write-Host '        OK' -ForegroundColor DarkGreen

Buoc 2 'Tải Python 3.12 riêng cho app (không ảnh hưởng máy)...'
if (-not (Test-Path $PY)) {
  & $UV venv "$R\tools\venv" --python 3.12
  if ($LASTEXITCODE -ne 0) { Loi 'Không tạo được môi trường Python.' }
}
Write-Host '        OK' -ForegroundColor DarkGreen

Buoc 3 'Cài mô hình VieNeu-TTS và thư viện (vài phút, tùy tốc độ mạng)...'
& $UV pip install --python $PY vieneu msvc-runtime av send2trash
if ($LASTEXITCODE -ne 0) { Loi 'Cài VieNeu-TTS không thành công.' }
Write-Host '        OK' -ForegroundColor DarkGreen

Buoc 4 'Tự sửa lỗi Visual C++ trên máy cũ...'
$pth = "import os,sys,ctypes; [ctypes.WinDLL(os.path.join(sys.prefix,n)) for n in ('vcruntime140.dll','vcruntime140_1.dll','msvcp140.dll') if os.path.exists(os.path.join(sys.prefix,n))]"
[IO.File]::WriteAllText("$R\tools\venv\Lib\site-packages\00_msvc_fix.pth", $pth + "`n")
Write-Host '        OK' -ForegroundColor DarkGreen

Buoc 5 'Tải mô hình giọng (khoảng 600 MB) và thử tạo giọng...'
& $PY "$R\scripts\kiem_tra.py"
if ($LASTEXITCODE -ne 0) { Loi 'Chạy thử không thành công.' }

Buoc 6 'Tạo biểu tượng "Giọng Đọc AI" ngoài Desktop...'
try {
  & "$PSScriptRoot\loi_tat.ps1"
  Write-Host '        OK' -ForegroundColor DarkGreen
} catch {
  Write-Host '        Không tạo được biểu tượng. Bạn vẫn mở app bằng file 2_MO_VIENEU.bat nhé.' -ForegroundColor Yellow
}

Write-Host ''
Write-Host '  ==================================================' -ForegroundColor Green
Write-Host '   CÀI ĐẶT XONG!' -ForegroundColor Green
Write-Host '   Lần sau: nhấp đúp biểu tượng "Giọng Đọc AI" ngoài Desktop' -ForegroundColor Green
Write-Host '   (hoặc file 2_MO_VIENEU.bat trong thư mục này).' -ForegroundColor Green
Write-Host '  ==================================================' -ForegroundColor Green
Write-Host ''
Write-Host '  Đang mở app lần đầu... (cửa sổ này sẽ tự đóng)' -ForegroundColor Cyan
Start-Process -FilePath "$R\tools\venv\Scripts\pythonw.exe" -ArgumentList "`"$R\scripts\khoi_dong.py`"" -WorkingDirectory $R
Start-Sleep -Seconds 5
