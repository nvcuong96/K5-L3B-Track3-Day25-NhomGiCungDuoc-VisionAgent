"""Bước 6 — Visual overlay: Gold box (xanh lá) + Predicted box (đỏ)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

GOLD_COLOR = (0, 200, 0)
PRED_COLOR = (230, 0, 0)


def norm1000_to_pixels(box, img_w: int, img_h: int) -> list[int]:
    """[xmin, ymin, xmax, ymax] 0–1000 -> pixel của ảnh kích thước (img_w, img_h)."""
    x1, y1, x2, y2 = map(float, box)
    px1 = max(0, min(img_w, int(round(x1 * img_w / 1000.0))))
    py1 = max(0, min(img_h, int(round(y1 * img_h / 1000.0))))
    px2 = max(0, min(img_w, int(round(x2 * img_w / 1000.0))))
    py2 = max(0, min(img_h, int(round(y2 * img_h / 1000.0))))
    return [min(px1, px2), min(py1, py2), max(px1, px2), max(py1, py2)]


def draw_overlay(image_path, gold_box, pred_box, out_path, caption: str = "") -> Path:
    """Vẽ gold (xanh lá) và pred (đỏ) lên ảnh gốc, lưu PNG vào out_path.

    - gold_box / pred_box: box 0–1000 hoặc None (bỏ qua box None).
    - Độ dày nét tỉ lệ với kích thước ảnh (≥ 3 px), có nhãn "GOLD"/"PRED".
    - caption (tuỳ chọn) in ở góc trên trái trên nền đen.
    """
    with Image.open(image_path) as src:
        im = ImageOps.exif_transpose(src).convert("RGB")

    img_w, img_h = im.size
    draw = ImageDraw.Draw(im)
    font = ImageFont.load_default()
    line_w = max(3, int(round(min(img_w, img_h) / 200)))

    def _draw_labeled_box(box, color, label: str):
        if not box:
            return
        x1, y1, x2, y2 = norm1000_to_pixels(box, img_w, img_h)
        if x2 == img_w and x2 > x1:
            x2 = img_w - 1
        if y2 == img_h and y2 > y1:
            y2 = img_h - 1
        draw.rectangle([x1, y1, x2, y2], outline=color, width=line_w)
        left, top, right, bottom = draw.textbbox((0, 0), label, font=font)
        tw, th = right - left, bottom - top
        pad = 3
        tag_y1 = y1 - th - 2 * pad if y1 >= th + 2 * pad else y1
        tag_x2 = min(img_w - 1, x1 + tw + 2 * pad)
        tag_y2 = min(img_h - 1, tag_y1 + th + 2 * pad)
        draw.rectangle([x1, tag_y1, tag_x2, tag_y2], fill=color)
        draw.text((x1 + pad, tag_y1 + pad), label, fill=(255, 255, 255), font=font)

    _draw_labeled_box(gold_box, GOLD_COLOR, "GOLD")
    _draw_labeled_box(pred_box, PRED_COLOR, "PRED")

    if caption:
        left, top, right, bottom = draw.textbbox((0, 0), caption, font=font)
        tw, th = right - left, bottom - top
        pad_x, pad_y = 6, 4
        draw.rectangle([0, 0, min(img_w - 1, tw + 2 * pad_x), min(img_h - 1, th + 2 * pad_y)], fill=(0, 0, 0))
        draw.text((pad_x, pad_y), caption, fill=(255, 255, 255), font=font)

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, format="PNG")
    return out
