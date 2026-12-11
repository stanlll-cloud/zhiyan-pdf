#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")"
ROOT_DIR="$(pwd)"
VENV_DIR="${ROOT_DIR}/.venv-build"
APP_NAME="纸砚PDF"
DMG_NAME="纸砚PDF-macOS-arm64.dmg"

echo "==> [1/5] 准备独立打包虚拟环境..."
if [ ! -d "${VENV_DIR}" ]; then
  python3 -m venv "${VENV_DIR}"
fi
"${VENV_DIR}/bin/python" -m pip install --upgrade pip -q
"${VENV_DIR}/bin/pip" install -r requirements-desktop.txt -q

echo "==> [2/5] 生成应用图标..."
"${VENV_DIR}/bin/python" scripts/generate_icons.py

echo "==> [3/5] 使用 PyInstaller 构建 ${APP_NAME}.app ..."
rm -rf build "dist/${APP_NAME}" "dist/${APP_NAME}.app" "dist/${DMG_NAME}"
"${VENV_DIR}/bin/pyinstaller" \
  --onedir \
  --windowed \
  --noconfirm \
  --clean \
  --name "${APP_NAME}" \
  --icon "${ROOT_DIR}/assets/icon.icns" \
  --add-data "${ROOT_DIR}/static:static" \
  --collect-submodules webview \
  --collect-submodules Vision \
  --collect-submodules Foundation \
  --collect-submodules CoreML \
  --collect-submodules Quartz \
  --hidden-import Vision \
  --hidden-import Quartz \
  --hidden-import Foundation \
  --osx-bundle-identifier "com.zhiyan.pdfworkbench" \
  desktop_app.py

echo "==> [4/5] 进行本地 ad-hoc 签名并校验..."
codesign --force --deep --sign - "dist/${APP_NAME}.app"
codesign --verify --deep --strict "dist/${APP_NAME}.app"

echo "==> [5/5] 制作可分享 DMG 安装包..."
DMG_STAGE="$(mktemp -d)"
trap 'rm -rf "${DMG_STAGE}"' EXIT

cp -R "dist/${APP_NAME}.app" "${DMG_STAGE}/"
ln -s /Applications "${DMG_STAGE}/Applications"

cat > "${DMG_STAGE}/首次打开说明.txt" <<'EOF'
纸砚 PDF · 本地离线 PDF 编辑工作台

【安装方法】
将「纸砚PDF.app」拖入「Applications（应用程序）」文件夹即可。

【首次打开提示处理】
由于本软件未使用苹果商业开发者账号收费签名，首次打开时 macOS 可能提示“无法验证开发者”或“已损坏/来自身份不明的开发者”：

方法 1（推荐，点两下即可）：
在「应用程序」中找到「纸砚PDF」，按住 Control 键点击（或右键）它 -> 选择「打开」-> 在弹窗中再次点「打开」。之后即可正常双击使用。

方法 2（终端一行去隔离属性）：
打开「终端」，粘贴执行下面这行命令即可直接双击打开：
xattr -cr /Applications/纸砚PDF.app
EOF

hdiutil create \
  -volname "${APP_NAME}" \
  -srcfolder "${DMG_STAGE}" \
  -ov \
  -format UDZO \
  "dist/${DMG_NAME}"

hdiutil verify "dist/${DMG_NAME}"

echo "========================================"
echo "打包完成！"
ls -lh "dist/${DMG_NAME}"
du -sh "dist/${APP_NAME}.app"
