#!/usr/bin/env python3
"""Generate all image layers for the "Orbit" watch face for Huawei Watch GT 6.

Huawei Watch GT 6 (41 mm and 46 mm) uses a round 466 x 466 AMOLED panel,
so every full-screen layer is 466 x 466.

Everything is drawn at SS x resolution and downscaled with LANCZOS for
smooth anti-aliased edges.

Output (assets/):
  background.png            main dial: gradient, ticks, numerals, orbit ring
  aod_background.png        always-on-display dial (mostly black, low APL)
  hand_hour.png             hour hand   (pivot coordinates in layout.json)
  hand_minute.png           minute hand
  hand_second.png           second hand
  hand_hour_aod.png         outline hour hand for AOD
  hand_minute_aod.png       outline minute hand for AOD
  center_cap.png            cap covering the hand pivot
  digits/0.png .. 9.png     digit sprites for the date / step widgets
  preview.png               composite preview (10:09:30) for the store / Health app
  preview_aod.png           AOD composite preview
  layout.json               coordinates + pivots for assembly in Theme Studio

Usage:  python3 tools/generate_assets.py [--out assets]
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SIZE = 466
SS = 4  # supersampling factor
C = SIZE / 2

# Palette
BG_INNER = (18, 24, 38)
BG_OUTER = (4, 6, 12)
ACCENT = (255, 122, 48)      # orange
ACCENT_2 = (64, 200, 255)    # cyan
WHITE = (240, 244, 250)
GREY = (120, 132, 150)
DIM = (60, 68, 84)


# --------------------------------------------------------------------------- helpers
def canvas(w: int = SIZE, h: int = SIZE) -> Image.Image:
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def finish(img: Image.Image, w: int = SIZE, h: int = SIZE) -> Image.Image:
    return img.resize((w, h), Image.LANCZOS)


def s(v: float) -> float:
    return v * SS


def polar(cx: float, cy: float, r: float, deg: float) -> tuple[float, float]:
    """Angle 0 = 12 o'clock, clockwise."""
    a = math.radians(deg - 90)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "DejaVuSans-Bold.ttf",
        # macOS
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for c in candidates:
        try:
            return ImageFont.truetype(c, size)
        except OSError:
            continue
    return ImageFont.load_default(size)


def circle_mask() -> Image.Image:
    m = Image.new("L", (s(SIZE).__int__(), s(SIZE).__int__()), 0)
    ImageDraw.Draw(m).ellipse((0, 0, s(SIZE) - 1, s(SIZE) - 1), fill=255)
    return m


# --------------------------------------------------------------------------- dial
def radial_gradient(inner, outer) -> Image.Image:
    n = int(s(SIZE))
    img = Image.new("RGBA", (n, n), outer + (255,))
    d = ImageDraw.Draw(img)
    steps = 120
    for i in range(steps, 0, -1):
        t = i / steps
        r = t * n / 2 * 1.02
        col = tuple(int(inner[k] + (outer[k] - inner[k]) * t) for k in range(3))
        d.ellipse((n / 2 - r, n / 2 - r, n / 2 + r, n / 2 + r), fill=col + (255,))
    return img.filter(ImageFilter.GaussianBlur(s(2)))


def draw_ticks(d: ImageDraw.ImageDraw, aod: bool) -> None:
    for i in range(60):
        deg = i * 6
        if i % 5 == 0:
            if aod and i % 15 != 0:
                p1, p2 = polar(s(C), s(C), s(222), deg), polar(s(C), s(C), s(206), deg)
                d.line([p1, p2], fill=GREY, width=int(s(3)))
                continue
            r1, r2 = s(224), s(198)
            col = ACCENT if i % 15 == 0 else WHITE
            d.line([polar(s(C), s(C), r1, deg), polar(s(C), s(C), r2, deg)],
                   fill=col, width=int(s(6 if i % 15 == 0 else 4)))
        elif not aod:
            d.line([polar(s(C), s(C), s(224), deg), polar(s(C), s(C), s(214), deg)],
                   fill=DIM, width=int(s(2)))


def draw_numerals(d: ImageDraw.ImageDraw, aod: bool) -> None:
    f = font(int(s(34)))
    for num, deg in ((12, 0), (3, 90), (6, 180), (9, 270)):
        if aod and num != 12:
            continue
        x, y = polar(s(C), s(C), s(172), deg)
        d.text((x, y), str(num), font=f, fill=WHITE if not aod else GREY, anchor="mm")


def draw_orbit(d: ImageDraw.ImageDraw) -> None:
    # thin orbit ring + small "planet" accent, gives the face its name
    r = s(150)
    d.ellipse((s(C) - r, s(C) - r, s(C) + r, s(C) + r), outline=DIM, width=int(s(1.5)))
    px, py = polar(s(C), s(C), r, 225)
    pr = s(5)
    d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=ACCENT_2)


def draw_labels(d: ImageDraw.ImageDraw) -> None:
    f = font(int(s(13)))
    d.text((s(C), s(C) - s(62)), "ORBIT", font=f, fill=GREY, anchor="mm")
    f2 = font(int(s(11)), bold=False)
    d.text((s(C) - s(62), s(C) + s(60)), "STEPS", font=f2, fill=GREY, anchor="mm")
    d.text((s(C) + s(62), s(C) + s(60)), "BPM", font=f2, fill=GREY, anchor="mm")
    # date window frame on the right (between 3 and centre)
    x, y = s(C) + s(108), s(C)
    w, h = s(26), s(17)
    d.rounded_rectangle((x - w, y - h, x + w, y + h), radius=s(6), outline=DIM, width=int(s(2)))


def make_background(aod: bool = False) -> Image.Image:
    if aod:
        img = Image.new("RGBA", (int(s(SIZE)),) * 2, (0, 0, 0, 255))
    else:
        img = radial_gradient(BG_INNER, BG_OUTER)
    d = ImageDraw.Draw(img)
    draw_ticks(d, aod)
    draw_numerals(d, aod)
    if not aod:
        draw_orbit(d)
        draw_labels(d)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(img, (0, 0), circle_mask())
    return finish(out)


# --------------------------------------------------------------------------- hands
def make_hand(length: int, tail: int, width: float, color, tip_color=None,
              outline_only: bool = False) -> tuple[Image.Image, tuple[int, int]]:
    """Vertical hand pointing up. Returns (image, pivot) in final pixels."""
    w = int(max(width, 8) + 8)
    h = length + tail + 8
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    cx = s(w / 2)
    py = s(4 + length)          # pivot y
    top = s(4)
    half = s(width / 2)
    poly = [(cx - half * 0.55, top + s(4)), (cx, top), (cx + half * 0.55, top + s(4)),
            (cx + half, py - s(18)), (cx + half * 0.6, py + s(tail)),
            (cx - half * 0.6, py + s(tail)), (cx - half, py - s(18))]
    if outline_only:
        d.polygon(poly, outline=color, width=int(s(2)))
    else:
        d.polygon(poly, fill=color)
        if tip_color:
            tip = [(cx - half * 0.55, top + s(4)), (cx, top), (cx + half * 0.55, top + s(4)),
                   (cx + half * 0.75, top + s(length * 0.28)),
                   (cx - half * 0.75, top + s(length * 0.28))]
            d.polygon(tip, fill=tip_color)
    return finish(img, w, h), (w // 2, 4 + length)


def make_second_hand() -> tuple[Image.Image, tuple[int, int]]:
    length, tail = 214, 40
    w, h = 16, length + tail + 8
    img = canvas(w, h)
    d = ImageDraw.Draw(img)
    cx, py = s(w / 2), s(4 + length)
    d.line([(cx, s(4)), (cx, py + s(tail))], fill=ACCENT, width=int(s(2.5)))
    r = s(5)
    ty = py + s(tail) - s(6)
    d.ellipse((cx - r, ty - r, cx + r, ty + r), fill=ACCENT)
    return finish(img, w, h), (w // 2, 4 + length)


def make_center_cap() -> Image.Image:
    n = 24
    img = canvas(n, n)
    d = ImageDraw.Draw(img)
    d.ellipse((s(1), s(1), s(n - 1), s(n - 1)), fill=ACCENT)
    d.ellipse((s(8), s(8), s(n - 8), s(n - 8)), fill=BG_OUTER)
    return finish(img, n, n)


# --------------------------------------------------------------------------- digits
def make_digits(out: Path) -> tuple[int, int]:
    w, h = 16, 24
    f = font(int(s(22)))
    (out / "digits").mkdir(parents=True, exist_ok=True)
    for i in range(10):
        img = canvas(w, h)
        ImageDraw.Draw(img).text((s(w / 2), s(h / 2)), str(i), font=f, fill=WHITE, anchor="mm")
        finish(img, w, h).save(out / "digits" / f"{i}.png")
    return w, h


# --------------------------------------------------------------------------- preview
def paste_hand(base: Image.Image, hand: Image.Image, pivot: tuple[int, int], deg: float) -> None:
    # pad so the pivot is the exact centre, then rotate about it
    w, h = hand.size
    px, py = pivot
    side = 2 * max(px, w - px, py, h - py)
    pad = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    pad.paste(hand, (side // 2 - px, side // 2 - py))
    rot = pad.rotate(-deg, resample=Image.BICUBIC)
    base.alpha_composite(rot, (int(C - side / 2), int(C - side / 2)))


def render_text_digits(base: Image.Image, text: str, center: tuple[float, float],
                       digits_dir: Path, dw: int, dh: int) -> None:
    x = int(center[0] - len(text) * dw / 2)
    y = int(center[1] - dh / 2)
    for ch in text:
        base.alpha_composite(Image.open(digits_dir / f"{ch}.png"), (x, y))
        x += dw


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "assets"))
    out = Path(ap.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)

    bg = make_background(False)
    aod = make_background(True)
    bg.save(out / "background.png")
    aod.save(out / "aod_background.png")

    hour, hour_p = make_hand(118, 22, 14, WHITE, ACCENT)
    minute, minute_p = make_hand(178, 22, 10, WHITE, ACCENT)
    second, second_p = make_second_hand()
    hour_a, _ = make_hand(118, 22, 14, GREY, outline_only=True)
    minute_a, _ = make_hand(178, 22, 10, GREY, outline_only=True)
    cap = make_center_cap()
    for name, im in (("hand_hour", hour), ("hand_minute", minute), ("hand_second", second),
                     ("hand_hour_aod", hour_a), ("hand_minute_aod", minute_a),
                     ("center_cap", cap)):
        im.save(out / f"{name}.png")

    dw, dh = make_digits(out)

    widgets = {
        "date": {"center": [C + 108, C], "digits": 2, "source": "Day of month"},
        "steps": {"center": [C - 62, C + 80], "digits": 5, "source": "Steps"},
        "heart_rate": {"center": [C + 62, C + 80], "digits": 3, "source": "Heart rate"},
    }

    # previews -------------------------------------------------------------
    h, m, sec = 10, 9, 30
    prev = bg.copy()
    render_text_digits(prev, "17", widgets["date"]["center"], out / "digits", dw, dh)
    render_text_digits(prev, "8432", widgets["steps"]["center"], out / "digits", dw, dh)
    render_text_digits(prev, "72", widgets["heart_rate"]["center"], out / "digits", dw, dh)
    paste_hand(prev, hour, hour_p, (h % 12 + m / 60) * 30)
    paste_hand(prev, minute, minute_p, (m + sec / 60) * 6)
    paste_hand(prev, second, second_p, sec * 6)
    prev.alpha_composite(cap, (int(C - 12), int(C - 12)))
    prev.save(out / "preview.png")

    prev_a = aod.copy()
    paste_hand(prev_a, hour_a, hour_p, (h % 12 + m / 60) * 30)
    paste_hand(prev_a, minute_a, minute_p, m * 6)
    prev_a.save(out / "preview_aod.png")

    layout = {
        "name": "Orbit",
        "device": "HUAWEI WATCH GT 6 / GT 6 Pro",
        "resolution": [SIZE, SIZE],
        "center": [C, C],
        "layers_bottom_to_top": [
            {"type": "background", "file": "background.png", "pos": [0, 0]},
            {"type": "data_digits", "id": "date", "files": "digits/0-9.png",
             "digit_size": [dw, dh], **widgets["date"]},
            {"type": "data_digits", "id": "steps", "files": "digits/0-9.png",
             "digit_size": [dw, dh], "align": "center", **widgets["steps"]},
            {"type": "data_digits", "id": "heart_rate", "files": "digits/0-9.png",
             "digit_size": [dw, dh], "align": "center", **widgets["heart_rate"]},
            {"type": "pointer_hour", "file": "hand_hour.png", "size": list(hour.size),
             "pivot_in_image": list(hour_p), "rotation_center_on_screen": [C, C]},
            {"type": "pointer_minute", "file": "hand_minute.png", "size": list(minute.size),
             "pivot_in_image": list(minute_p), "rotation_center_on_screen": [C, C]},
            {"type": "pointer_second", "file": "hand_second.png", "size": list(second.size),
             "pivot_in_image": list(second_p), "rotation_center_on_screen": [C, C]},
            {"type": "image", "file": "center_cap.png", "pos": [C - 12, C - 12]},
        ],
        "aod": [
            {"type": "background", "file": "aod_background.png", "pos": [0, 0]},
            {"type": "pointer_hour", "file": "hand_hour_aod.png", "pivot_in_image": list(hour_p)},
            {"type": "pointer_minute", "file": "hand_minute_aod.png", "pivot_in_image": list(minute_p)},
        ],
        "preview": "preview.png",
    }
    (out / "layout.json").write_text(json.dumps(layout, indent=2) + "\n")
    print(f"Assets written to {out}")


if __name__ == "__main__":
    main()
