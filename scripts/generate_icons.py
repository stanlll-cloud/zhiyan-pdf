#!/usr/bin/env python3
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")


def draw_icon(size: int = 1024) -> Image.Image:
    """Draw a high-contrast squircle app icon: dark charcoal base + folded white page + coral edit accent."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Outer rounded squircle background
    pad = int(size * 0.05)
    radius = int(size * 0.22)
    draw.rounded_rectangle(
        [pad, pad, size - pad, size - pad],
        radius=radius,
        fill=(24, 22, 21, 255),
        outline=(54, 48, 44, 255),
        width=max(2, size // 128),
    )

    # Inner white document sheet with dog-ear corner
    px0 = int(size * 0.23)
    py0 = int(size * 0.16)
    px1 = int(size * 0.77)
    py1 = int(size * 0.84)
    fold = int(size * 0.14)
    sheet_r = int(size * 0.04)

    # Subtle drop shadow
    sh_off = int(size * 0.018)
    draw.rounded_rectangle(
        [px0 + sh_off, py0 + sh_off, px1 + sh_off, py1 + sh_off],
        radius=sheet_r,
        fill=(10, 9, 8, 120),
    )

    # Main paper polygon with folded top-right corner
    poly = [
        (px0 + sheet_r, py0),
        (px1 - fold, py0),
        (px1, py0 + fold),
        (px1, py1 - sheet_r),
        (px0, py1 - sheet_r),
        (px0, py0 + sheet_r),
    ]
    draw.rounded_rectangle([px0, py0, px1, py1], radius=sheet_r, fill=(249, 247, 244, 255))
    # Carve corner & draw fold flap
    draw.polygon([(px1 - fold, py0), (px1, py0), (px1, py0 + fold)], fill=(24, 22, 21, 255))
    draw.polygon(
        [(px1 - fold, py0), (px1 - fold, py0 + fold), (px1, py0 + fold)],
        fill=(218, 212, 205, 255),
    )

    # Coral editable field highlight box + signature bars
    cx0 = int(size * 0.30)
    cx1 = int(size * 0.70)
    bar_h = max(4, int(size * 0.032))

    # Highlighted editable field frame (coral dashed feel -> crisp solid/tint box)
    box_y0 = int(size * 0.34)
    box_y1 = int(size * 0.48)
    draw.rounded_rectangle(
        [cx0, box_y0, cx1, box_y1],
        radius=max(4, size // 64),
        fill=(224, 108, 78, 36),
        outline=(224, 108, 78, 255),
        width=max(3, size // 64),
    )
    # Coral active text bar inside box
    draw.rounded_rectangle(
        [cx0 + int(size * 0.035), box_y0 + int(size * 0.045), cx1 - int(size * 0.07), box_y1 - int(size * 0.045)],
        radius=max(2, size // 128),
        fill=(224, 108, 78, 255),
    )

    # Neutral document lines below
    for idx, frac in enumerate([0.56, 0.64, 0.72]):
        y = int(size * frac)
        end_x = cx1 if idx < 2 else int(size * 0.56)
        draw.rounded_rectangle(
            [cx0, y, end_x, y + bar_h],
            radius=bar_h // 2,
            fill=(158, 149, 141, 200),
        )

    return img


def main() -> int:
    os.makedirs(ASSETS_DIR, exist_ok=True)
    master = draw_icon(1024)

    png_path = os.path.join(ASSETS_DIR, "icon.png")
    master.save(png_path, format="PNG")

    ico_path = os.path.join(ASSETS_DIR, "icon.ico")
    master.save(
        ico_path,
        format="ICO",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )

    if sys.platform == "darwin" and shutil.which("iconutil"):
        iconset_dir = os.path.join(ASSETS_DIR, "icon.iconset")
        if os.path.isdir(iconset_dir):
            shutil.rmtree(iconset_dir)
        os.makedirs(iconset_dir, exist_ok=True)
        for sz in (16, 32, 128, 256, 512):
            master.resize((sz, sz), Image.Resampling.LANCZOS).save(
                os.path.join(iconset_dir, f"icon_{sz}x{sz}.png")
            )
            master.resize((sz * 2, sz * 2), Image.Resampling.LANCZOS).save(
                os.path.join(iconset_dir, f"icon_{sz}x{sz}@2x.png")
            )
        icns_path = os.path.join(ASSETS_DIR, "icon.icns")
        subprocess.run(["iconutil", "-c", "icns", iconset_dir, "-o", icns_path], check=True)
        shutil.rmtree(iconset_dir)
        print("Generated:", png_path, ico_path, icns_path)
    else:
        print("Generated:", png_path, ico_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
