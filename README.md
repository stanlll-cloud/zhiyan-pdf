# 纸砚 PDF · 本地离线 PDF & 图片编辑工作台

[![Release](https://img.shields.io/badge/Release-v1.0.1-e06c4e?style=flat-square)](https://github.com/stanlll-cloud/zhiyan-pdf/releases/latest)
[![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-2f2b28?style=flat-square)](https://github.com/stanlll-cloud/zhiyan-pdf/releases)
[![Offline](https://img.shields.io/badge/Privacy-100%25%20%E6%9C%AC%E5%9C%B0%E7%A6%BB%E7%BA%BF-16a34a?style=flat-square)](#%E6%A0%B8%E5%BF%83%E8%83%BD%E5%8A%9B)
[![Python](https://img.shields.io/badge/Python-3.12%2B-3776ab?style=flat-square)](requirements-desktop.txt)

全离线本地运行的桌面端（独立窗口）与网页版 PDF / 图片编辑工具。所有文档和图片均在本机处理，不上传任何外网服务器，适合改对账单、发票、合同、报价表、截图数字与日常版面文字。

> [!TIP]
> ### 🌐 稳定跨境网络与海外主机推荐（作者自用底座）
>
> [![Just My Socks 专线](https://img.shields.io/badge/%E6%90%AC%E7%93%A6%E5%B7%A5%E5%AE%98%E6%96%B9%E4%B8%93%E7%BA%BF-Just%20My%20Socks%20(CN2%20GIA)-e06c4e?style=for-the-badge)](https://justmysocks.net/members/aff.php?aff=39372)
> [![BandwagonHost VPS](https://img.shields.io/badge/%E6%90%AC%E7%93%A6%E5%B7%A5%E5%AE%98%E6%96%B9%20VPS-BandwagonHost-2563eb?style=for-the-badge)](https://bandwagonhost.com/aff.php?aff=85048)
>
> - **✈️ 搬瓦工官方自营专线 — Just My Socks**：👉 [https://justmysocks.net/members/aff.php?aff=39372](https://justmysocks.net/members/aff.php?aff=39372)
>   三网 CN2 GIA / 联通 AS9929 专线直连，稳定访问 GitHub Releases 下载与跨境办公，IP 异常自动无缝切换。
> - **🖥️ 搬瓦工官方主机 — BandwagonHost VPS**：👉 [https://bandwagonhost.com/aff.php?aff=85048](https://bandwagonhost.com/aff.php?aff=85048)
>   老牌稳定海外云服务器，自建出海办公服务、长期托管与高速网络首选。
>
> *通过上方链接购买可支持本项目持续免费更新与维护。*

---

## 一、桌面版直接下载（Linux / macOS / Windows）

前往 **[Releases 下载页面](https://github.com/stanlll-cloud/zhiyan-pdf/releases/latest)** 或点击下方直链下载对应平台安装包：

| 平台 | 适用架构 | 安装包文件 | 下载链接 |
| :--- | :--- | :--- | :--- |
| **Linux** | x86_64 | `纸砚PDF-Linux-x64` | [下载 Linux 版](https://github.com/stanlll-cloud/zhiyan-pdf/releases/latest) |
| **macOS** | Apple Silicon (`arm64`) | `PDF-macOS-arm64.dmg` | [下载 macOS 版 (.dmg)](https://github.com/stanlll-cloud/zhiyan-pdf/releases/download/v1.0.1/PDF-macOS-arm64.dmg) |
| **Windows** | Windows 10 / 11 (`x64`) | `PDF-Windows-x64.exe` | [下载 Windows 版 (.exe)](https://github.com/stanlll-cloud/zhiyan-pdf/releases/download/v1.0.1/PDF-Windows-x64.exe) |

Linux 版本以单文件程序发布，需要系统提供 GTK 3、WebKit2GTK 4.1 和 Python GI 运行库。Ubuntu / Debian 可安装 `gir1.2-gtk-3.0`、`gir1.2-webkit2-4.1` 与 `python3-gi`。

### 首次打开系统提示说明

因安装包未购买商业代码签名证书，首次启动系统会进行安全拦截：

- **macOS**：
  1. 双击 `.dmg` 挂载后，将 `纸砚PDF.app` 拖入「应用程序（Applications）」；
  2. 右键（或按住 `Control` 点击）`纸砚PDF.app` → 选择「打开」→ 在弹窗中再次点击「打开」；
  3. 或在终端执行一行命令解除隔离属性后即可直接双击打开：
     ```bash
     xattr -cr /Applications/纸砚PDF.app
     ```
- **Windows**：双击 `.exe` 后若弹出 SmartScreen 蓝屏提示，点击 **「更多信息」→「仍要运行」** 即可。

---

## 二、核心能力

1. **Excel 式单击改字**
   - 纸面自动标出所有可编辑文字与数字方框；**单击任意框直接全选文字**，像填 Excel 表格一样输入即替换，左侧字段清单与右侧纸面双向实时同步。
   - 字号、字体、颜色、背景遮盖色与对齐方式固定在顶部单行格式栏，不遮挡纸面上下的文字和数字。
2. **自动平面对齐 & 双字号金额合并**
   - 自动识别页面中的左对齐、居中对齐与右对齐列。
   - 像 `£2,786`（大字号）+ `.70`（小字号）这类银行对账单拆分金额，导入时会自动合并为**同一个字段 `£2,786.70`**；改长或改短后自动锁死列右边缘向左延伸，并继续保持「大号整数 + 小号小数」的原始视觉比例。
   - 正文与表单文字加长时，自动推开同行及下方字段并贴边折行，避免覆盖和重叠。
3. **JPG / PNG 等多格式图片直接改字与高清导出**
   - 支持直接拖入 `.jpg`、`.jpeg`、`.png`、`.webp`、`.bmp`、`.gif`、`.tif`、`.tiff`，默认按**原图尺寸**导入（不强加 A4 白边）。
   - **macOS 内置 Apple Vision 离线 OCR**（中英文 + 金额，无需下载额外模型）：自动识别图片上的文字与金额、采样前景文字颜色和背景底色；改字后自动用背景色无缝覆盖原文字并重绘新字。
   - 顶栏支持直接导出为 **PDF**，或通过 **「导出图片 ▾」** 将当前页导出为高清 **PNG / JPG**。
4. **完整页面与批注工具**
   - 多页预览、拖拽排序、旋转、复制、插入空白页、按页码区间拆分导出、全文关键词搜索。
   - 支持手动涂白遮罩、荧光高亮、自由画笔、几何图形、手写签名板、中文印章、全页斜向文字水印与 JSON 数据批量填表，全程支持撤销/重做（`Cmd/Ctrl + Z`）。

---

## 三、支持格式与快捷键

| 类别 | 说明 |
| :--- | :--- |
| **支持导入** | `.pdf`、`.jpg` / `.jpeg` / `.png` / `.webp` / `.bmp` / `.gif` / `.tif` / `.tiff`、`.md`、`.txt`、`.html`、`.json`（批量填表） |
| **支持导出** | 标准 `.pdf`（带字体子集压缩）、高清 `.png`、高清 `.jpg`、`.json` 字段结构数据 |
| **Excel 式操作** | **单击纸面框**：全选文字直接修改 · `Enter`：确认并自动对齐 · `Tab` / `Shift+Tab`：跳到下一格 / 上一格 · `Esc`：取消编辑 |
| **位置微调** | `Option/Alt + 拖动` 字段框即可触发磁吸对齐导轨，或用方向键 `↑ ↓ ← →` 像素微调（`Shift + 方向键` 加大步长） |
| **撤销 / 重做** | `Cmd/Ctrl + Z` 撤销，`Cmd/Ctrl + Shift + Z` 重做 |

---

## 四、使用边界说明

- **图片背景复杂度**：对于白底/纯色背景的银行账单、发票、表格和网页截图，实色背景采样覆盖效果自然；若图片包含照片纹理、强烈渐变或斜拍阴影，纯色遮盖会出现色差，可在顶部编辑栏手动微调「背景遮盖色」或配合右侧标注工具使用。
- **Linux / Windows 纯图片 OCR**：Linux 与 Windows 端会在本机 PATH 存在 `tesseract` 时调用 Tesseract 执行图片 OCR；未安装 Tesseract 时，PDF 编辑、双字号金额对齐、图片导入与 PNG/JPG 导出等其余功能均可使用。

---

## 五、从源码运行与自主打包

```bash
git clone https://github.com/stanlll-cloud/zhiyan-pdf.git
cd zhiyan-pdf
```

### 本地直接运行（网页工作台 / 独立桌面窗口）
```bash
pip install -r requirements-desktop.txt

# 方式 1：启动独立原生桌面窗口
python3 desktop_app.py

# 方式 2：启动本地网页工作台（或双击 start.command）
python3 server.py --port 8765
```

### 自主打包桌面安装包
- **macOS**（生成 `.app` 与 `.dmg`）：
  ```bash
  chmod +x build_macos.sh
  ./build_macos.sh
  ```
- **Linux**（生成 x86_64 单文件桌面程序）：
  ```bash
  chmod +x build_linux.sh
  ./build_linux.sh
  ```
  Ubuntu / Debian 构建机需要先安装 GTK 3、WebKit2GTK 4.1 和 Python GI 开发依赖：
  ```bash
  sudo apt install python3-venv python3-gi gir1.2-gtk-3.0 gir1.2-webkit2-4.1 libgtk-3-dev libwebkit2gtk-4.1-dev
  ```
- **Windows**（生成单文件 `.exe`，在 PowerShell 中运行）：
  ```powershell
  .\build_windows.ps1
  ```
- **GitHub Actions 云端自动打包**：仓库已配置 `.github/workflows/build-release.yml`，推送 `v*` 标签或手动触发 `workflow_dispatch` 即可构建 Linux、macOS 与 Windows 桌面程序。

---

## 六、出海与 AI 订阅常用配套工具（作者自用实测）

很多朋友用完本地 PDF 工具处理完日常文件后，在注册海外服务、绑 AI 订阅或做跨境收付时，常会卡在网络出口、海外手机号或外币卡这三关。这里顺手整理几篇本人长期自用的实测长文供按需查阅：

- **纯净网络出口（防 Claude / PayPal / 券商风控）**：[搬瓦工 Just My Socks 6 年实测](https://x.com/Stanllll6o/status/2131736950172226003)
- **低成本海外接码（一年不到 $7 美国 +1 号）**：[Saily 与国行 Xesim 写卡实测边界](https://x.com/Stanllll6o/status/2131737329903833099)
- **AI 订阅与日常外币消费（0 货转 + 3% 订阅返现）**：[Cashi 虚拟 Visa U 卡实测](https://x.com/Stanllll6o/status/2130464661049123319)
- **欧英合规低损出入金**：[国区 Kraken + 英国 Krak 卡实测](https://x.com/Stanllll6o/status/2126901051387482160)
- **更多美股与跨境实操更新**：关注作者 X 主页 [@Stanllll6o](https://x.com/Stanllll6o)

> 注：以上部分实测长文含个人推广邀请链接，按需参考，不构成任何投资或金融建议。
