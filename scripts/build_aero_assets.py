import math
import os
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageOps

OUT_DIR = "Bellagio_FrutigerAero_Assets"
os.makedirs(OUT_DIR, exist_ok=True)

EXPECTED_ASSETS = {
    "wallpaper_480x360.png": (480, 360),
    "top_banner_480x32.png": (480, 32),
    "bottom_dock_480x74.png": (480, 74),
    "focus_highlight_64x68.png": (64, 68),
    "dialog_bg_400x240.png": (400, 240),
    "list_highlight_460x32.png": (460, 32),
    "clock_face_82x82.png": (82, 82),
    "clock_hour_82x82.png": (82, 82),
    "clock_minute_82x82.png": (82, 82),
    "orb_menu_44x44.png": (44, 44),
    "icon_bbm_44x44.png": (44, 44),
    "icon_messages_44x44.png": (44, 44),
    "icon_browser_44x44.png": (44, 44),
    "icon_music_44x44.png": (44, 44),
    "icon_options_44x44.png": (44, 44),
}


def save_clean_png(img, filename, is_opaque=False):
    path = os.path.join(OUT_DIR, filename)
    clean = img.convert("RGB") if is_opaque else img.convert("RGBA")
    clean.save(path, format="PNG")


def vertical_gradient(w, h, top_rgba, bottom_rgba):
    img = Image.new("RGBA", (w, h))
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(top_rgba[0] + (bottom_rgba[0] - top_rgba[0]) * t)
        g = int(top_rgba[1] + (bottom_rgba[1] - top_rgba[1]) * t)
        b = int(top_rgba[2] + (bottom_rgba[2] - top_rgba[2]) * t)
        a = int(top_rgba[3] + (bottom_rgba[3] - top_rgba[3]) * t)
        for x in range(w):
            px[x, y] = (r, g, b, a)
    return img


def make_glass_tile(size, top_col, bot_col, border_col=(190, 246, 255, 235)):
    badge = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle([2, 2, size - 3, size - 3], radius=10, fill=255)

    grad = vertical_gradient(size, size, top_col, bot_col)
    badge.paste(grad, (0, 0), mask)

    d = ImageDraw.Draw(badge)
    d.rounded_rectangle([4, 4, size - 5, size // 2], radius=7, fill=(255, 255, 255, 90))
    d.rounded_rectangle([1, 1, size - 2, size - 2], radius=11, outline=border_col, width=2)
    d.rounded_rectangle([3, 3, size - 4, size - 4], radius=9, outline=(255, 255, 255, 135), width=1)
    return badge


def draw_water_droplet(canvas, cx, cy, r):
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - r + 1, cy - r + 2, cx + r + 2, cy + r + 3], fill=(0, 18, 32, 95))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(195, 248, 255, 58), outline=(225, 252, 255, 215), width=1)
    sr = max(1, r // 3)
    d.ellipse([cx - r // 2, cy - r // 2, cx - r // 2 + sr, cy - r // 2 + sr], fill=(255, 255, 255, 240))
    d.arc([cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2], start=20, end=110, fill=(115, 255, 212, 195), width=1)
    return Image.alpha_composite(canvas, layer)


def build_wallpaper():
    raw_candidates = ["assets_raw/wallpaper_raw.jpg", "assets_raw/wallpaper_raw.png", "wallpaper_raw.jpg"]
    found = next((p for p in raw_candidates if os.path.exists(p)), None)
    if found:
        src = Image.open(found).convert("RGB")
        wp = ImageOps.fit(src, (480, 360), method=Image.Resampling.LANCZOS)
        save_clean_png(wp, "wallpaper_480x360.png", is_opaque=True)
        return

    w, h = 480, 360
    base = vertical_gradient(w, h, (7, 54, 86, 255), (10, 114, 108, 255))

    # Top sunbeam glow
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for rad in range(180, 10, -10):
        alpha = int(15 * (1 - rad / 180))
        gd.ellipse([240 - rad * 2, -rad, 240 + rad * 2, rad], fill=(145, 248, 255, alpha))
    base = Image.alpha_composite(base, glow.filter(ImageFilter.GaussianBlur(8)))

    # Flowing Cyan & Emerald Aurora Waves
    aurora = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ad = ImageDraw.Draw(aurora)
    pts_cyan = [(x, int(182 + 46 * math.sin(x * 0.013))) for x in range(0, w + 10, 10)]
    pts_green = [(x, int(194 + 40 * math.cos(x * 0.011 + 0.8))) for x in range(0, w + 10, 10)]
    ad.line(pts_cyan, fill=(72, 234, 255, 195), width=26)
    ad.line(pts_green, fill=(68, 242, 154, 170), width=20)
    base = Image.alpha_composite(base, aurora.filter(ImageFilter.GaussianBlur(10)))

    # Glossy glass ribbon contours
    ribbon = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ribbon)
    rd.line([(x, y - 10) for x, y in pts_cyan], fill=(238, 253, 255, 185), width=2)
    rd.line([(x, y + 10) for x, y in pts_cyan], fill=(120, 242, 255, 145), width=2)
    base = Image.alpha_composite(base, ribbon)

    # Water droplets
    for cx, cy, r in [(78, 152, 9), (136, 214, 6), (208, 172, 11), (312, 150, 8), (370, 202, 10), (420, 140, 6)]:
        base = draw_water_droplet(base, cx, cy, r)

    save_clean_png(base, "wallpaper_480x360.png", is_opaque=True)


def build_ui_chrome():
    # 1. Top Status Banner (480x32)
    bar = vertical_gradient(480, 32, (26, 76, 110, 200), (8, 26, 44, 220))
    d = ImageDraw.Draw(bar)
    d.rectangle([0, 0, 480, 14], fill=(255, 255, 255, 42))
    d.line([(0, 30), (480, 30)], fill=(150, 236, 255, 200), width=1)
    d.line([(0, 31), (480, 31)], fill=(0, 14, 26, 230), width=1)
    save_clean_png(bar, "top_banner_480x32.png")

    # 2. Windows 7 Superbar Dock + System Tray + Show Desktop (480x74)
    dock = vertical_gradient(480, 74, (34, 98, 138, 175), (10, 36, 60, 218))
    d = ImageDraw.Draw(dock)
    # Top glass rim
    d.line([(0, 0), (480, 0)], fill=(190, 246, 255, 230), width=1)
    d.line([(0, 1), (480, 1)], fill=(255, 255, 255, 105), width=1)
    d.rectangle([0, 2, 480, 34], fill=(255, 255, 255, 30))

    # Right-side System Tray divider (x = 386)
    d.line([(386, 4), (386, 70)], fill=(165, 238, 255, 130), width=1)
    d.rectangle([387, 2, 471, 73], fill=(8, 28, 46, 75))

    # Mini Tray Speaker & Network glyph at (408, 18)
    d.polygon([(408, 22), (412, 22), (416, 18), (416, 30), (412, 26), (408, 26)], fill=(235, 250, 255, 230))
    d.arc([417, 19, 423, 29], start=-50, end=50, fill=(235, 250, 255, 230), width=1)
    for idx, bar_h in enumerate([4, 7, 10, 13]):
        bx = 428 + idx * 4
        d.rectangle([bx, 30 - bar_h, bx + 2, 30], fill=(235, 250, 255, 235))

    # Windows 7 "Show Desktop" glass sliver on extreme right (x = 472..479)
    d.rectangle([472, 1, 479, 73], fill=(255, 255, 255, 48), outline=(195, 246, 255, 210), width=1)
    save_clean_png(dock, "bottom_dock_480x74.png")

    # 3. Focus Highlight Box (64x68)
    w, h = 64, 68
    focus = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([2, 2, w - 3, h - 3], radius=9, fill=255)
    grad = vertical_gradient(w, h, (115, 226, 255, 175), (20, 132, 208, 205))
    focus.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(focus)
    d.rounded_rectangle([4, 4, w - 5, h // 2], radius=6, fill=(255, 255, 255, 80))
    d.rounded_rectangle([1, 1, w - 2, h - 2], radius=10, outline=(145, 240, 255, 245), width=1)
    d.rounded_rectangle([2, 2, w - 3, h - 3], radius=9, outline=(255, 255, 255, 165), width=1)
    save_clean_png(focus, "focus_highlight_64x68.png")

    # 4. Frosted Aero Dialog Box (400x240)
    w, h = 400, 240
    box = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([2, 2, w - 3, h - 3], radius=12, fill=255)
    grad = vertical_gradient(w, h, (20, 68, 102, 230), (8, 30, 48, 245))
    box.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(box)
    d.rounded_rectangle([4, 4, w - 5, 40], radius=9, fill=(255, 255, 255, 38))
    d.rounded_rectangle([1, 1, w - 2, h - 2], radius=12, outline=(165, 240, 255, 235), width=2)
    save_clean_png(box, "dialog_bg_400x240.png")

    # 5. Explorer Menu Highlight (460x32)
    w, h = 460, 32
    hl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([1, 1, w - 2, h - 2], radius=6, fill=255)
    grad = vertical_gradient(w, h, (74, 200, 255, 210), (0, 120, 215, 230))
    hl.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(hl)
    d.rectangle([2, 2, w - 3, h // 2], fill=(255, 255, 255, 70))
    d.rounded_rectangle([1, 1, w - 2, h - 2], radius=6, outline=(175, 242, 255, 240), width=1)
    save_clean_png(hl, "list_highlight_460x32.png")


def build_vista_analog_clock():
    # Windows Vista Sidebar Analog Clock Gadget (82x82)
    size = 82
    cx = cy = size // 2

    face = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(face)
    # Outer metallic & cyan Aero bezel
    d.ellipse([2, 2, size - 3, size - 3], fill=(16, 56, 82, 165), outline=(215, 248, 255, 235), width=2)
    d.ellipse([5, 5, size - 6, size - 6], fill=(12, 42, 66, 145), outline=(110, 218, 245, 190), width=1)

    # 12 hour tick marks
    for i in range(12):
        ang = i * math.pi / 6
        r1 = 29 if i % 3 == 0 else 31
        r2 = 34
        x1, y1 = cx + int(r1 * math.cos(ang)), cy + int(r1 * math.sin(ang))
        x2, y2 = cx + int(r2 * math.cos(ang)), cy + int(r2 * math.sin(ang))
        d.line([(x1, y1), (x2, y2)], fill=(240, 252, 255, 235), width=2 if i % 3 == 0 else 1)

    # Top glass reflection arc
    shine = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(shine).ellipse([12, 7, size - 13, 38], fill=(255, 255, 255, 65))
    face = Image.alpha_composite(face, shine)
    d = ImageDraw.Draw(face)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(245, 252, 255, 255))
    save_clean_png(face, "clock_face_82x82.png")

    # Hour hand pointing straight up at 12 o'clock (default orientation required by BBOS)
    hour = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hour)
    hd.rounded_rectangle([cx - 2, cy - 20, cx + 2, cy + 4], radius=1, fill=(255, 255, 255, 245), outline=(15, 45, 70, 200), width=1)
    save_clean_png(hour, "clock_hour_82x82.png")

    # Minute hand pointing straight up at 12 o'clock
    minute = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    md = ImageDraw.Draw(minute)
    md.rounded_rectangle([cx - 1, cy - 28, cx + 1, cy + 5], radius=1, fill=(215, 248, 255, 250))
    save_clean_png(minute, "clock_minute_82x82.png")


def build_vista_icons():
    size = 44

    # 1. Windows Vista / 7 Start Orb (44x44)
    orb = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(orb)
    d.ellipse([1, 1, 42, 42], fill=(24, 178, 235, 115))
    d.ellipse([3, 3, 40, 40], fill=(12, 108, 168, 255), outline=(185, 248, 255, 245), width=2)
    bounce = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(bounce).ellipse([9, 21, 34, 39], fill=(68, 238, 148, 175))
    orb = Image.alpha_composite(orb, bounce.filter(ImageFilter.GaussianBlur(2)))

    # 4-color Windows flag inside Orb
    fd = ImageDraw.Draw(orb)
    fd.polygon([(12, 15), (20, 13), (20, 20), (12, 21)], fill=(242, 80, 34, 250))    # Red
    fd.polygon([(22, 13), (31, 15), (31, 21), (22, 20)], fill=(127, 186, 0, 250))    # Green
    fd.polygon([(12, 23), (20, 22), (20, 29), (12, 30)], fill=(0, 164, 239, 250))    # Blue
    fd.polygon([(22, 22), (31, 23), (31, 30), (22, 29)], fill=(255, 185, 0, 250))    # Yellow

    shine = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(shine).ellipse([9, 5, 34, 20], fill=(255, 255, 255, 155))
    orb = Image.alpha_composite(orb, shine)
    save_clean_png(orb, "orb_menu_44x44.png")

    # 2. BBM Icon (Glossy Dark-Slate Aero Speech Bubble with White BB Dots)
    bbm = make_glass_tile(size, (42, 74, 102, 245), (12, 26, 42, 255))
    d = ImageDraw.Draw(bbm)
    d.rounded_rectangle([9, 11, 35, 28], radius=5, fill=(18, 28, 38, 245), outline=(225, 248, 255, 235), width=1)
    d.polygon([(15, 28), (21, 28), (13, 34)], fill=(18, 28, 38, 245))
    # Classic 7 BlackBerry dots
    dots = [(15, 16), (19, 16), (15, 20), (19, 20), (24, 17), (28, 17), (24, 21), (28, 21), (26, 24)]
    for dx, dy in dots:
        d.rectangle([dx, dy, dx + 2, dy + 1], fill=(255, 255, 255, 250))
    save_clean_png(bbm, "icon_bbm_44x44.png")

    # 3. Messages Icon (Glossy White Aero Envelope)
    msg = make_glass_tile(size, (58, 194, 248, 240), (14, 104, 182, 250))
    d = ImageDraw.Draw(msg)
    d.rounded_rectangle([9, 13, 35, 31], radius=3, fill=(248, 253, 255, 250))
    d.line([(10, 14), (22, 23), (34, 14)], fill=(22, 128, 205, 255), width=2)
    save_clean_png(msg, "icon_messages_44x44.png")

    # 4. Browser Icon (Windows 7 / IE9 Style Blue 'e' Globe with Gold Ring)
    brw = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(brw)
    d.ellipse([4, 4, 39, 39], fill=(24, 154, 235, 255), outline=(185, 246, 255, 240), width=2)
    # White 'e' letterform
    d.arc([11, 11, 32, 32], start=35, end=345, fill=(255, 255, 255, 250), width=4)
    d.line([(12, 21), (31, 21)], fill=(255, 255, 255, 250), width=3)
    # Golden orbital swoosh
    d.arc([2, 13, 41, 31], start=145, end=330, fill=(255, 212, 68, 245), width=3)
    shine = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ImageDraw.Draw(shine).ellipse([9, 6, 34, 19], fill=(255, 255, 255, 145))
    brw = Image.alpha_composite(brw, shine)
    save_clean_png(brw, "icon_browser_44x44.png")

    # 5. Music Icon (Windows Media Player / Aero Glass Disc + Note)
    mus = make_glass_tile(size, (48, 198, 236, 240), (14, 108, 168, 250))
    d = ImageDraw.Draw(mus)
    d.ellipse([9, 9, 35, 35], fill=(28, 148, 218, 220), outline=(210, 248, 255, 235), width=2)
    d.ellipse([14, 24, 20, 29], fill=(255, 255, 255, 250))
    d.ellipse([23, 22, 29, 27], fill=(255, 255, 255, 250))
    d.rectangle([18, 14, 20, 27], fill=(255, 255, 255, 250))
    d.rectangle([27, 12, 29, 25], fill=(255, 255, 255, 250))
    d.polygon([(18, 14), (29, 12), (29, 15), (18, 17)], fill=(255, 255, 255, 250))
    save_clean_png(mus, "icon_music_44x44.png")

    # 6. Options Icon (Windows Control Panel Metallic-Glass Gear)
    cfg = make_glass_tile(size, (52, 134, 184, 240), (16, 56, 96, 250))
    d = ImageDraw.Draw(cfg)
    cx = cy = 22
    for i in range(8):
        ang = i * math.pi / 4
        gx = cx + int(11 * math.cos(ang))
        gy = cy + int(11 * math.sin(ang))
        d.ellipse([gx - 3, gy - 3, gx + 3, gy + 3], fill=(238, 250, 255, 250))
    d.ellipse([13, 13, 31, 31], fill=(238, 250, 255, 250))
    d.ellipse([18, 18, 26, 26], fill=(24, 86, 134, 255))
    save_clean_png(cfg, "icon_options_44x44.png")


def verify_all_assets():
    errors = []
    for fname, expected_size in EXPECTED_ASSETS.items():
        fpath = os.path.join(OUT_DIR, fname)
        if not os.path.exists(fpath):
            errors.append(f"Hilang: {fname}")
            continue
        with Image.open(fpath) as im:
            if im.size != expected_size:
                errors.append(f"Ukuran salah pada {fname}: {im.size}, seharusnya {expected_size}")
    if errors:
        for e in errors:
            print("ERROR:", e)
        sys.exit(1)
    print(f"SUKSES: Seluruh {len(EXPECTED_ASSETS)} aset PNG lolos verifikasi dimensi & format!")


if __name__ == "__main__":
    build_wallpaper()
    build_ui_chrome()
    build_vista_analog_clock()
    build_vista_icons()
    verify_all_assets()
