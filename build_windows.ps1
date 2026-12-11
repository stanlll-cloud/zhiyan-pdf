$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$AppName = "纸砚PDF-Windows-x64"

Write-Host "==> [1/4] 准备独立打包虚拟环境..."
if (-not (Test-Path ".venv-build")) {
    python -m venv .venv-build
}
.\.venv-build\Scripts\python.exe -m pip install --upgrade pip -q
.\.venv-build\Scripts\pip.exe install -r requirements-desktop.txt -q

Write-Host "==> [2/4] 生成应用图标..."
.\.venv-build\Scripts\python.exe scripts\generate_icons.py

Write-Host "==> [3/4] 使用 PyInstaller 构建单文件 EXE..."
if (Test-Path "build") { Remove-Item -Recurse -Force "build" }
if (Test-Path "dist\$AppName.exe") { Remove-Item -Force "dist\$AppName.exe" }

.\.venv-build\Scripts\pyinstaller.exe `
    --onefile `
    --windowed `
    --noconfirm `
    --clean `
    --name "$AppName" `
    --icon "assets\icon.ico" `
    --add-data "static;static" `
    --collect-all webview `
    desktop_app.py

Write-Host "==> [4/4] 执行冻结二进制自检..."
$proc = Start-Process -FilePath ".\dist\$AppName.exe" -ArgumentList "--smoke-test" -Wait -PassThru -NoNewWindow
if ($proc.ExitCode -ne 0) {
    throw "自检失败，退出码：$($proc.ExitCode)"
}

Write-Host "打包完成：dist\$AppName.exe"
Get-Item "dist\$AppName.exe" | Select-Object Name, Length
