"""Bước 6 — Visual overlay: Gold box (xanh lá) + Predicted box (đỏ)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

GOLD_COLOR = (0, 200, 0)
PRED_COLOR = (230, 0, 0)


def norm1000_to_pixels(box, img_w: int, img_h: int) -> list[int]:
    """[xmin, ymin, xmax, ymax] 0–1000 -> pixel của ảnh kích thước (img_w, img_h)."""
    x1, y1, x2, y2 = (float(v) for v in box)
    return [
        max(0, min(img_w, int(round(x1 * img_w / 1000.0)))),
        max(0, min(img_h, int(round(y1 * img_h / 1000.0)))),
        max(0, min(img_w, int(round(x2 * img_w / 1000.0)))),
        max(0, min(img_h, int(round(y2 * img_h / 1000.0)))),
    ]


def draw_overlay(image_path, gold_box, pred_box, out_path, caption: str = "") -> Path:
    """Vẽ gold (xanh lá) và pred (đỏ) lên ảnh gốc, lưu PNG vào out_path.

    - gold_box / pred_box: box 0–1000 hoặc None (bỏ qua box None).
    - Độ dày nét tỉ lệ với kích thước ảnh (≥ 3 px), có nhãn "GOLD"/"PRED".
    - caption (tuỳ chọn) in ở góc trên trái trên nền đen.
    """
    with Image.open(image_path) as raw_im:
        im = ImageOps.exif_transpose(raw_im).convert("RGB")
    w, h = im.size
    draw = ImageDraw.Draw(im)

    line_w = max(3, int(round(min(w, h) * 0.006)))
    font_size = max(12, int(round(min(w, h) * 0.028)))
    try:
        font = ImageFont.load_default(size=font_size)
    except TypeError:
        font = ImageFont.load_default()

    def _draw_box(box, color: tuple[int, int, int], label: str, align_right: bool = False) -> None:
        if box is None or not isinstance(box, (list, tuple)) or len(box) != 4:
            return
        x1, y1, x2, y2 = norm1000_to_pixels(box, w, h)
        max_x = max(0, w - 1)
        max_y = max(0, h - 1)
        dx1 = max(0, min(max_x, min(x1, x2)))
        dy1 = max(0, min(max_y, min(y1, y2)))
        dx2 = max(0, min(max_x, max(x1, x2)))
        dy2 = max(0, min(max_y, max(y1, y2)))
        draw.rectangle([dx1, dy1, dx2, dy2], outline=color, width=line_w)

        tb = draw.textbbox((0, 0), label, font=font)
        tw = tb[2] - tb[0]
        th = tb[3] - tb[1]
        pad = max(2, line_w // 2)
        tag_w = tw + 2 * pad
        tag_h = th + 2 * pad

        tx1 = max(0, min(max(0, w - tag_w), (dx2 - tag_w + 1) if align_right else dx1))
        ty1 = dy1 - tag_h if dy1 >= tag_h else min(max(0, h - tag_h), dy1)
        draw.rectangle([tx1, ty1, min(max_x, tx1 + tag_w), min(max_y, ty1 + tag_h)], fill=color)
        draw.text((tx1 + pad - tb[0], ty1 + pad - tb[1]), label, fill=(255, 255, 255), font=font)

    _draw_box(gold_box, GOLD_COLOR, "GOLD", align_right=False)
    _draw_box(pred_box, PRED_COLOR, "PRED", align_right=True)

    if caption:
        tb = draw.textbbox((0, 0), caption, font=font)
        tw = tb[2] - tb[0]
        th = tb[3] - tb[1]
        pad = max(4, line_w)
        bg_w = min(max(0, w - 1), tw + 2 * pad)
        bg_h = min(max(0, h - 1), th + 2 * pad)
        draw.rectangle([0, 0, bg_w, bg_h], fill=(0, 0, 0))
        draw.text((pad - tb[0], pad - tb[1]), caption, fill=(255, 255, 255), font=font)

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, format="PNG")
    return out
