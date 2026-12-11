"""converter.py — quy đổi box thô của model về chuẩn DUY NHẤT của Lab 25:
[xmin, ymin, xmax, ymax] trong hệ 0–1000.

Điền 2 hằng số theo KẾT QUẢ convention_probe.json (đừng đoán!), rồi hoàn thiện to_standard_box.
Script chấm của TA import file này và kiểm tra nó khớp với convention_probe.json.
"""

# Kết quả thăm dò trên Qwen3-VL-4B (xem convention_probe.json -> inferred_scale / inferred_order)
INFERRED_SCALE = "norm1000"
INFERRED_ORDER = "xyxy"


def to_standard_box(raw_box, img_w, img_h):
    """raw_box (4 số theo quy ước của model) -> [xmin, ymin, xmax, ymax] 0–1000 (float).

    - Đổi thứ tự trục theo INFERRED_ORDER, đổi thang đo theo INFERRED_SCALE
      (absolute_pixels: chia cho img_w / img_h rồi × 1000).
    - Sắp xếp lại để xmin <= xmax, ymin <= ymax; clip vào [0, 1000].
    """
    if raw_box is None or len(raw_box) != 4:
        raise ValueError("raw_box cần đúng 4 tọa độ")
    if img_w <= 0 or img_h <= 0:
        raise ValueError("kích thước ảnh phải dương")
    a, b, c, d = map(float, raw_box)
    if INFERRED_ORDER == "xyxy":
        x1, y1, x2, y2 = a, b, c, d
    elif INFERRED_ORDER == "yxyx":
        x1, y1, x2, y2 = b, a, d, c
    else:
        raise ValueError("INFERRED_ORDER không hợp lệ")
    if INFERRED_SCALE == "relative01":
        x1, y1, x2, y2 = (v * 1000 for v in (x1, y1, x2, y2))
    elif INFERRED_SCALE == "absolute_pixels":
        x1, x2 = x1 * 1000 / img_w, x2 * 1000 / img_w
        y1, y2 = y1 * 1000 / img_h, y2 * 1000 / img_h
    elif INFERRED_SCALE != "norm1000":
        raise ValueError("INFERRED_SCALE không hợp lệ")
    clip = lambda v: max(0.0, min(1000.0, v))
    return [round(clip(v), 1) for v in (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))]
