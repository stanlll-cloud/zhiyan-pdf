#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

APP_NAME="纸砚PDF-Linux-x64"
VENV_DIR="${ROOT_DIR}/.venv-build"

echo "==> 检查 Linux 桌面运行依赖..."
if ! command -v pkg-config >/dev/null 2>&1 \
    || ! pkg-config --exists gtk+-3.0 webkit2gtk-4.1 \
    || ! python3 -c 'import gi; gi.require_version("Gtk", "3.0"); gi.require_version("WebKit2", "4.1"); from gi.repository import Gtk, WebKit2' >/dev/null 2>&1; then
    echo "缺少 GTK 3 / WebKit2GTK 4.1 / Python GI 开发依赖。" >&2
    echo "Ubuntu / Debian 可安装：" >&2
    echo "sudo apt install python3-venv python3-gi gir1.2-gtk-3.0 gir1.2-webkit2-4.1 libgtk-3-dev libwebkit2gtk-4.1-dev" >&2
    exit 1
fi

echo "==> [1/4] 准备构建虚拟环境..."
if [[ ! -x "${VENV_DIR}/bin/python" ]]; then
    python3 -m venv --system-site-packages "$VENV_DIR"
fi
"${VENV_DIR}/bin/python" -m pip install --upgrade pip -q
"${VENV_DIR}/bin/python" -m pip install -r requirements-desktop.txt -q

echo "==> [2/4] 清理旧构建..."
rm -rf build "dist/${APP_NAME}"
mkdir -p dist

echo "==> [3/4] 使用 PyInstaller 构建 Linux 桌面程序..."
"${VENV_DIR}/bin/pyinstaller" \
    --onefile \
    --windowed \
    --noconfirm \
    --clean \
    --name "$APP_NAME" \
    --add-data "static:static" \
    --collect-all webview \
    desktop_app.py

echo "==> [4/4] 执行冻结程序自检..."
"dist/${APP_NAME}" --smoke-test

echo "打包完成：dist/${APP_NAME}"
ls -lh "dist/${APP_NAME}"
