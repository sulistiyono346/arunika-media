"""Renderer ARN-73 "THR cuma ada di Indonesia?" (Jum 11 Des 2026 10.00 WIB) -- Flat 2D latar terang (PRB-31),
VO Maliq Nganjuk 52,72 dtk (bicara berakhir 52,44), dipakai apa adanya. Helper disalin dari render_flat_kabel.py
dan render_flat_telur.py (cek area aman 2 sumbu).
Netral platform (PRB-75): teks penting di x 130..950 dan y <= 1632 (15% bawah & 12% kanan kosong), tanpa UI aplikasi.
- frame 0 (PRB-29/34/36/46): Aru + HP besar (notifikasi umum "THR masuk"), Si Bocor mengendus koin,
  counter "+1x GAJI" bergerak & berhenti dtk ~2,0; dtk 1,5 visual ganti ke bola dunia (Indonesia menyala, sisanya "?").
  Judul layar = pill "THR, ada di NEGARA LAIN?" (5 kata). Tanpa label seri/logo/progress bar dtk 0-3.
- 10 adegan; follow dtk 10-15; kartu layak simpan dtk ~15,5 (<25, PRB-62/65); ajakan kirim di puncak A8;
  jawaban "tetap dapat" dtk ~32,2 (±60%); dua kubu + komentar di A10; logo penutup 1,5 dtk.
Waktu dari timing.json (align_thr.py, jeda VO nyata, tanpa Scribe). Jalankan dari pagi/build_thr:
  TOTAL=53.5 python3 ../render_flat_thr.py events | check | stills 0,1.6,... | video out.mp4 A B
"""
import json, math, os, sys, subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_gaya_frame0 import F, clamp, eio, NAVY, TEAL, YEL, WHITE, CREAM, GREY_T, RED, SAFE_X

W, H, FPS = 1080, 1920, 30
LEAD = 0.3
TOTAL = float(os.environ.get("TOTAL", "53.5"))
MEDIA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
INK = (60, 66, 92); GREEN = (46, 160, 110); SK = (246, 200, 164)
OCEAN = (150, 205, 240); LAND = (196, 222, 186); LAND_D = (150, 186, 140)
MAXW = 800; XMIN, XMAX = SAFE_X, 950          # 12% kanan = x > 950
YMIN, YMAX = 250, 1632                        # 15% bawah = y > 1632

TIM = json.load(open("timing.json"))
def cs(i): return TIM[i]["start"] + LEAD
def ce(i): return TIM[i]["end"] + LEAD
def sg(si): return next(c["start"] for c in TIM if c["seg"] == si) + LEAD
def sge(si): return [c["end"] for c in TIM if c["seg"] == si][-1] + LEAD


# ---------- easing ----------
def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def pop(t, t0, d=0.35): return 0.0 if t < t0 else back((t - t0) / d)
def fade(t, t0, d=0.25): return clamp((t - t0) / d)


BOXES = []
def track(tag, x0, x1, y0, y1): BOXES.append((tag, x0, x1, y0, y1))


def trim(im): return im.crop(im.getbbox())
ARU = trim(Image.open(MEDIA + "/maskot/aru-syal-bendera.png").convert("RGBA"))
LOGO = trim(Image.open(MEDIA + "/brand/arunika-logo.png").convert("RGBA"))


@lru_cache(None)
def aru_h(h, flip=False):
    r = h / ARU.height
    im = ARU.resize((int(ARU.width * r), h), Image.LANCZOS)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im


@lru_cache(None)
def logo_w(w):
    r = w / LOGO.width
    return LOGO.resize((w, int(LOGO.height * r)), Image.LANCZOS)


def paste_c(dst, im, cx, cy, scale=1.0, angle=0.0, alpha=1.0, tag=None):
    if scale <= 0.01 or alpha <= 0.01: return
    nw0 = im.info.get("nw", im.width); nh0 = im.info.get("nh", im.height)
    if tag and scale > 1.0:                                  # overshoot pop tetap di dalam area aman
        cap = min((cx - XMIN) / (nw0 / 2), (XMAX - cx) / (nw0 / 2), MAXW / nw0,
                  (cy - YMIN) / (nh0 / 2), (YMAX - cy) / (nh0 / 2))
        scale = max(1.0, min(scale, cap))
    if abs(scale - 1) > 1e-3:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if abs(angle) > 0.05:
        im = im.rotate(angle, Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    if tag:
        nw = nw0 * scale; nh = nh0 * scale
        track(tag, cx - nw / 2, cx + nw / 2, cy - nh / 2, cy + nh / 2)
    dst.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def draw_aru(img, cx, bottom, h, t, amp=2.0, flip=False):
    im = aru_h(h, flip)
    b = 6 * math.sin(2 * math.pi * 1.1 * t)
    paste_c(img, im, cx, bottom - h / 2 + b, 1.0, amp * math.sin(2 * math.pi * 0.7 * t))


def fit(name, size, s, maxw):
    f = F(name, size)
    while f.getlength(s) > maxw and size > 14:
        size -= 2; f = F(name, size)
    return f


def text_c(d, xy, s, font, fill, anchor="mm"):
    d.text(xy, s, font=font, fill=fill, anchor=anchor)


EMOJI_F = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
@lru_cache(None)
def emoji_img(ch, h):
    f = ImageFont.truetype(EMOJI_F, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    im = trim(im); r = h / im.height
    return im.resize((max(1, int(im.width * r)), h), Image.LANCZOS)


def check_mark(d, x, cy, sz, col=GREEN):
    w_ = max(5, int(sz * 0.16))
    d.line([(x + sz * 0.12, cy + 2), (x + sz * 0.4, cy + sz * 0.3), (x + sz * 0.92, cy - sz * 0.32)],
           fill=col, width=w_, joint="curve")


# ---------- elemen teks ----------
def card(w, h, fill=WHITE, r=30, outline=NAVY, ow=5):
    assert w <= MAXW, ("kartu", w)
    im = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 12, w + 10, h + 12), r, fill=(20, 33, 91, 45))
    d.rounded_rectangle((0, 0, w, h), r, fill=fill, outline=outline, width=ow)
    im.info["nw"] = w; im.info["nh"] = h
    return im, d


@lru_cache(None)
def rich_pill(parts, size=50, fill=NAVY, fg=WHITE, padx=32):
    """pill satu baris; parts = ((teks, sorot), ...)."""
    f = F("pb", size)
    tw = sum(f.getlength(s) for s, _ in parts)
    while tw + 2 * padx > MAXW:
        f = F("pb", f.size - 2); tw = sum(f.getlength(s) for s, _ in parts)
    w = int(tw + 2 * padx); h = f.size + 44
    im = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 10, w + 8, h + 10), h // 2, fill=(20, 33, 91, 55))
    d.rounded_rectangle((0, 0, w, h), h // 2, fill=fill, outline=NAVY, width=5)
    x = padx
    for s, k in parts:
        lw = f.getlength(s.rstrip())
        if k:
            d.rounded_rectangle((x - 8, 10, x + lw + 8, h - 10), 14, fill=YEL)
        d.text((x, h / 2 + 2), s, font=f, fill=NAVY if (k or fill in (YEL, WHITE)) else fg, anchor="lm")
        x += f.getlength(s)
    im.info["nw"] = w; im.info["nh"] = h
    return im


def pill(text, fill=NAVY, fg=WHITE, size=50):
    return rich_pill(((text, False),), size, fill, fg)


@lru_cache(None)
def text_block(lines, size=60, col=NAVY):
    """beberapa baris teks tebal berpinggir putih (di atas latar), kata sorot kuning."""
    f = F("pb", size)
    while max(sum(f.getlength(s) for s, _ in ln) for ln in lines) > MAXW - 30:
        f = F("pb", f.size - 2)
    lh = int(f.size * 1.3)
    w = int(max(sum(f.getlength(s) for s, _ in ln) for ln in lines)) + 30
    h = lh * len(lines) + 20
    L = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for j, ln in enumerate(lines):
        cy = h / 2 + (j - (len(lines) - 1) / 2) * lh
        x = w / 2 - sum(f.getlength(s) for s, _ in ln) / 2
        for s, k in ln:
            lw = f.getlength(s.rstrip())
            if k:
                d.rounded_rectangle((x - 8, cy - f.size * 0.62, x + lw + 8, cy + f.size * 0.62), 14, fill=YEL)
                d.text((x, cy + 2), s, font=f, fill=NAVY, anchor="lm")
            else:
                d.text((x, cy + 2), s, font=f, fill=col, anchor="lm", stroke_width=6, stroke_fill=WHITE)
            x += f.getlength(s)
    L.info["nw"] = w; L.info["nh"] = h
    return L


@lru_cache(None)
def bubble(s, fg=NAVY, fill=WHITE, size=48, tail="mid"):
    f = F("pb", size); w = int(f.getlength(s) + 56); h = size + 42
    assert w <= MAXW
    L = Image.new("RGBA", (w + 14, h + 44), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((8, 10, w + 8, h + 10), 28, fill=(20, 33, 91, 45))
    d.rounded_rectangle((0, 0, w, h), 28, fill=fill, outline=NAVY, width=5)
    tx = {"mid": w / 2, "left": 60, "right": w - 60}[tail]
    d.polygon([(tx - 16, h - 3), (tx + 16, h - 3), (tx - 6, h + 34)], fill=fill, outline=NAVY)
    d.line((tx - 13, h - 3, tx + 13, h - 3), fill=fill, width=7)
    d.text((w / 2, h / 2 + 2), s, font=f, fill=fg, anchor="mm")
    L.info["nw"] = w; L.info["nh"] = h + 34
    return L


@lru_cache(None)
def stamp(text, col=GREEN, size=72, tick=True):
    f = F("pb", size); tw = f.getlength(text) + (size * 1.1 if tick else 0)
    w = int(tw + 70); h = size + 56
    L = Image.new("RGBA", (w + 10, h + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((5, 5, w + 5, h + 5), 26, fill=WHITE, outline=col, width=10)
    d.text((40, h / 2 + 6), text, font=f, fill=col, anchor="lm")
    if tick:
        check_mark(d, 40 + f.getlength(text) + 18, h / 2 + 4, size * 0.95, col)
    L.info["nw"] = w; L.info["nh"] = h
    return L


def source(img, lines, y0=1548, a=1.0):
    if a <= 0: return
    L = Image.new("RGBA", (W, 40 * len(lines) + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for j, s in enumerate(lines):
        f = fit("pm", 28, s, MAXW)
        d.text((W / 2, 20 + j * 38), s, font=f, fill=INK if j == 0 else GREY_T, anchor="mm")
        lw = f.getlength(s); track("sumber", W / 2 - lw / 2, W / 2 + lw / 2, y0 + j * 38 - 18, y0 + j * 38 + 18)
    paste_c(img, L, W / 2, y0 + L.height / 2 - 20, 1, 0, a)


# ---------- ilustrasi ----------
@lru_cache(None)
def coin(r=30):
    im = Image.new("RGBA", (2 * r + 6, 2 * r + 6), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((3, 3, 2 * r + 3, 2 * r + 3), fill=(255, 194, 60), outline=(217, 154, 31), width=4)
    text_c(d, (r + 3, r + 3), "Rp", F("pb", int(r * 0.75)), (154, 106, 16))
    return im


@lru_cache(None)
def bocor_img(s=1.0):
    """Si Bocor (tikus abu) dengan karung "Rp" bolong; hidung mengendus ke kiri."""
    im = Image.new("RGBA", (300, 270), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(60, 200), (30, 185), (12, 150), (22, 125)], fill=(244, 163, 184), width=7, joint="curve")
    d.line([(170, 150), (205, 120)], fill=(150, 110, 60), width=6)
    d.polygon([(150, 70), (255, 88), (246, 238), (142, 228)], fill=(201, 162, 107), outline=NAVY)
    d.line([(150, 70), (255, 88), (246, 238), (142, 228), (150, 70)], fill=NAVY, width=5)
    text_c(d, (200, 150), "Rp", F("pb", 46), (122, 90, 46))
    d.ellipse((210, 206, 236, 226), fill=NAVY)
    d.ellipse((40, 110, 190, 250), fill=(142, 138, 156), outline=NAVY, width=5)
    d.ellipse((72, 160, 158, 245), fill=(185, 181, 198))
    d.line([(80, 245), (64, 266)], fill=NAVY, width=6); d.line([(150, 245), (166, 266)], fill=NAVY, width=6)
    for ex in (40, 135):
        d.ellipse((ex, 8, ex + 58, 66), fill=(142, 138, 156), outline=NAVY, width=5)
        d.ellipse((ex + 12, 20, ex + 46, 54), fill=(244, 163, 184))
    d.ellipse((55, 38, 175, 150), fill=(142, 138, 156), outline=NAVY, width=5)
    d.ellipse((86, 78, 101, 97), fill=NAVY); d.ellipse((129, 78, 144, 97), fill=NAVY)
    d.line([(78, 68), (103, 78)], fill=NAVY, width=6); d.line([(152, 68), (127, 78)], fill=NAVY, width=6)
    d.ellipse((107, 102, 123, 116), fill=(196, 52, 140))
    d.arc((92, 104, 140, 134), 20, 150, fill=NAVY, width=4)
    im = im.transpose(Image.FLIP_LEFT_RIGHT)          # menghadap kiri (ke koin)
    if s != 1.0: im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    return im


@lru_cache(None)
def envelope(w=200, label="THR"):
    h = int(w * 0.66)
    im = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 10, w + 8, h + 10), 14, fill=(20, 33, 91, 50))
    d.rounded_rectangle((0, 0, w, h), 14, fill=(255, 226, 120), outline=NAVY, width=6)
    d.polygon([(4, 4), (w / 2, h * 0.55), (w - 4, 4)], fill=(255, 210, 80), outline=NAVY)
    d.line([(4, 4), (w / 2, h * 0.55), (w - 4, 4)], fill=NAVY, width=6)
    if label:
        f = F("pb", int(w * 0.2))
        d.rounded_rectangle((w / 2 - w * 0.26, h * 0.6, w / 2 + w * 0.26, h * 0.92), 10, fill=GREEN)
        d.text((w / 2, h * 0.76), label, font=f, fill=WHITE, anchor="mm")
    im.info["nw"] = w; im.info["nh"] = h
    return im


@lru_cache(None)
def phone_notif(w=340):
    """HP generik dengan kartu pemberitahuan sederhana (bukan UI aplikasi mana pun)."""
    h = int(w * 1.8)
    im = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 12, w + 10, h + 12), 44, fill=(20, 33, 91, 50))
    d.rounded_rectangle((0, 0, w, h), 44, fill=(40, 44, 64), outline=NAVY, width=7)
    d.rounded_rectangle((16, 40, w - 16, h - 40), 30, fill=(214, 236, 252))
    d.rounded_rectangle((w / 2 - 40, 18, w / 2 + 40, 30), 6, fill=(20, 22, 30))
    # kartu pemberitahuan
    d.rounded_rectangle((30, 120, w - 30, 330), 26, fill=WHITE, outline=NAVY, width=5)
    env = envelope(70, None)
    im.alpha_composite(env, (46, 150))
    d.text((130, 172), "THR masuk", font=fit("pb", 36, "THR masuk", w - 30 - 130 - 14), fill=NAVY, anchor="lm")
    d.text((130, 214), "hari raya", font=F("pm", 28), fill=GREY_T, anchor="lm")
    d.rounded_rectangle((52, 256, w - 52, 312), 20, fill=GREEN)
    d.text((w / 2, 286), "+ Rp", font=F("pb", 36), fill=WHITE, anchor="mm")
    return im


# bola dunia sederhana: benua = gumpalan; Indonesia = deret pulau kecil (menyala kuning)
CONTS = {"asia": [(-0.55, -0.55), (0.25, -0.75), (0.65, -0.45), (0.5, -0.1), (0.05, -0.05), (-0.25, -0.2), (-0.6, -0.25)],
         "aus": [(0.35, 0.45), (0.75, 0.4), (0.8, 0.7), (0.45, 0.75)],
         "afr": [(-0.95, -0.15), (-0.62, -0.1), (-0.55, 0.3), (-0.75, 0.62), (-0.92, 0.3)]}
ISLANDS = [(-0.18, 0.12, 0.13, 0.05), (0.0, 0.2, 0.16, 0.045), (0.1, 0.07, 0.1, 0.09), (0.24, 0.14, 0.06, 0.08),
           (0.4, 0.18, 0.11, 0.07)]
PHIL = (0.28, -0.12, 0.05, 0.1)
QPOS = [(-0.25, -0.5), (0.45, -0.45), (-0.78, 0.2), (0.6, 0.58)]


def globe(img, cx, cy, r, t, lit=1.0, ph=0.0, show_q=0.0, phil=0.0):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r - 6, cy - r + 10, cx + r + 6, cy + r + 22), fill=(20, 33, 91, 40))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=OCEAN, outline=NAVY, width=8)
    for pts in CONTS.values():
        P = [(cx + r * x, cy + r * y) for x, y in pts]
        d.polygon(P, fill=LAND, outline=LAND_D)
        d.line(P + [P[0]], fill=LAND_D, width=4)
    glow = int(255 * lit)
    for x, y, a, b in ISLANDS:
        X, Y = cx + r * x, cy + r * y
        if lit > 0:
            gr = 1.6 + 0.15 * math.sin(t * 6)
            d.ellipse((X - r * a * gr, Y - r * b * gr * 1.4, X + r * a * gr, Y + r * b * gr * 1.4), fill=(255, 236, 150))
        d.ellipse((X - r * a, Y - r * b, X + r * a, Y + r * b), fill=(255, 184, 0) if lit > 0 else LAND,
                  outline=NAVY, width=4)
    x, y, a, b = PHIL
    X, Y = cx + r * x, cy + r * y
    if phil > 0:
        gr = 1.8 + 0.2 * math.sin(t * 6)
        d.ellipse((X - r * a * gr, Y - r * b * gr, X + r * a * gr, Y + r * b * gr), fill=(170, 240, 220))
    d.ellipse((X - r * a, Y - r * b, X + r * a, Y + r * b), fill=TEAL if phil > 0 else LAND, outline=NAVY, width=4)
    d.arc((cx - r * 0.8, cy - r * 0.8, cx + r * 0.2, cy + r * 0.2), 200, 250, fill=(235, 248, 255), width=10)
    if show_q > 0:
        for j, (qx, qy) in enumerate(QPOS):
            s = pop(show_q, 0.0 + j * 0.18, 0.3)
            if s > 0:
                paste_c(img, qbadge(46), cx + r * qx, cy + r * qy + 4 * math.sin(t * 5 + j), s, 6 * math.sin(t * 4 + j))


@lru_cache(None)
def qbadge(r=60):
    L = Image.new("RGBA", (2 * r + 10, 2 * r + 10), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
    ld.ellipse((4, 4, 2 * r + 4, 2 * r + 4), fill=WHITE, outline=NAVY, width=6)
    text_c(ld, (r + 4, r + 2), "?", F("pb", int(r * 1.3)), NAVY)
    return L


@lru_cache(None)
def coworker(h=520):
    """teman kantor: kemeja toska muda, dasi, kacamata, ekspresi menunggu."""
    im = Image.new("RGBA", (320, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x in (112, 168):
        d.rounded_rectangle((x, 400, x + 42, 520), 16, fill=(70, 74, 96), outline=NAVY, width=6)
        d.ellipse((x - 14, 500, x + 56, 540), fill=(60, 50, 40), outline=NAVY, width=6)
    SH = (120, 200, 220)
    d.line([(96, 270), (40, 330)], fill=NAVY, width=34); d.line([(96, 270), (40, 330)], fill=SH, width=22)
    d.line([(226, 270), (280, 330)], fill=NAVY, width=34); d.line([(226, 270), (280, 330)], fill=SH, width=22)
    d.ellipse((22, 314, 58, 350), fill=SK, outline=NAVY, width=5); d.ellipse((262, 314, 298, 350), fill=SK, outline=NAVY, width=5)
    d.rounded_rectangle((86, 240, 236, 420), 40, fill=SH, outline=NAVY, width=6)
    d.polygon([(152, 248), (170, 248), (176, 330), (161, 350), (146, 330)], fill=RED, outline=NAVY)
    d.ellipse((76, 60, 246, 240), fill=SK, outline=NAVY, width=6)
    d.chord((76, 50, 246, 170), 180, 360, fill=(52, 42, 40), outline=NAVY)
    d.ellipse((104, 128, 150, 170), outline=NAVY, width=6); d.ellipse((172, 128, 218, 170), outline=NAVY, width=6)
    d.line([(150, 148), (172, 148)], fill=NAVY, width=5)
    d.ellipse((122, 144, 134, 156), fill=NAVY); d.ellipse((190, 144, 202, 156), fill=NAVY)
    d.arc((136, 186, 186, 214), 200, 340, fill=NAVY, width=6)
    im = trim(im); r = h / im.height
    return im.resize((int(im.width * r), h), Image.LANCZOS)


@lru_cache(None)
def suitcase(w=210):
    h = int(w * 1.15)
    im = Image.new("RGBA", (w + 12, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((w * 0.32, 0, w * 0.68, 60), 14, outline=NAVY, width=10)
    d.rounded_rectangle((0, 40, w, 40 + h), 26, fill=(224, 82, 63), outline=NAVY, width=7)
    for k in (0.3, 0.7):
        d.line((w * k, 50, w * k, 30 + h), fill=(176, 56, 44), width=10)
    for k in (0.2, 0.8):
        d.ellipse((w * k - 16, 40 + h - 8, w * k + 16, 40 + h + 24), fill=NAVY)
    return im


@lru_cache(None)
def doc_card():
    w, h = 720, 470
    L, d = card(w, h, fill=WHITE)
    d.rounded_rectangle((0, 0, w, 110), 30, fill=NAVY); d.rectangle((0, 60, w, 110), fill=NAVY)
    d.rounded_rectangle((0, 0, w, h), 30, outline=NAVY, width=5)
    d.text((w / 2, 56), "PERMENAKER", font=F("pb", 52), fill=WHITE, anchor="mm")
    d.rounded_rectangle((w / 2 - 210, 150, w / 2 + 210, 250), 24, fill=YEL)
    d.text((w / 2, 202), "No. 6 / 2016", font=F("pb", 64), fill=NAVY, anchor="mm")
    d.text((w / 2, 300), "tentang THR Keagamaan", font=F("pb", 40), fill=NAVY, anchor="mm")
    d.text((w / 2, 350), "bagi Pekerja/Buruh di Perusahaan", font=F("pm", 32), fill=INK, anchor="mm")
    for k in range(3):
        d.line((90, 395 + k * 22, w - 90 - k * 80, 395 + k * 22), fill=(214, 220, 232), width=8)
    return L


SAVE_ROWS = [("Kerja 12 bulan atau lebih", "= 1× upah sebulan"),
             ("Kerja 1 s.d. kurang dari 12 bulan", "= (bulan kerja ÷ 12) × upah"),
             ("Cair paling lambat", "H-7 sebelum hari rayamu")]


@lru_cache(None)
def save_card(n, hl):
    w, h = 800, 690
    L, d = card(w, h, fill=WHITE)
    d.rounded_rectangle((0, 0, w, 140), 30, fill=NAVY); d.rectangle((0, 80, w, 140), fill=NAVY)
    d.rounded_rectangle((0, 0, w, h), 30, outline=NAVY, width=5)
    f = F("pb", 50); a, b = "PATOKAN ", "THR"
    x = w / 2 - (f.getlength(a) + f.getlength(b)) / 2
    d.text((x, 52), a, font=f, fill=WHITE, anchor="lm")
    d.rounded_rectangle((x + f.getlength(a) - 8, 22, x + f.getlength(a) + f.getlength(b) + 8, 84), 14, fill=YEL)
    d.text((x + f.getlength(a), 52), b, font=f, fill=NAVY, anchor="lm")
    d.text((w / 2, 112), "Permenaker No. 6/2016", font=F("pm", 30), fill=(200, 210, 240), anchor="mm")
    y = 210
    for j, (r1, r2) in enumerate(SAVE_ROWS):
        if j < n:
            if hl == j:
                d.rounded_rectangle((22, y - 44, w - 22, y + 104), 24, fill=(255, 236, 170))
            d.ellipse((40, y - 20, 116, y + 56), fill=TEAL, outline=NAVY, width=5)
            text_c(d, (78, y + 20), str(j + 1), F("pb", 48), WHITE)
            d.text((142, y), r1, font=fit("pm", 36, r1, w - 170), fill=INK, anchor="lm")
            d.text((142, y + 56), r2, font=fit("pb", 46, r2, w - 170), fill=NAVY, anchor="lm")
        else:
            d.rounded_rectangle((40, y - 20, w - 40, y + 76), 20, outline=(214, 220, 232), width=4)
        y += 160
    return L


@lru_cache(None)
def save_pill():
    s = "simpan video ini"; f = F("pb", 42); e = emoji_img("📌", 48)
    w = int(f.getlength(s) + e.width + 84); h = 92
    L = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((8, 10, w + 8, h + 10), h // 2, fill=(20, 33, 91, 55))
    d.rounded_rectangle((0, 0, w, h), h // 2, fill=YEL, outline=NAVY, width=5)
    L.alpha_composite(e, (32, int(h / 2 - e.height / 2)))
    d.text((32 + e.width + 18, h / 2 + 2), s, font=f, fill=NAVY, anchor="lm")
    L.info["nw"] = w; L.info["nh"] = h
    return L


@lru_cache(None)
def share_card():
    l1 = "Kirim ke teman yang tiap tahun nanya"; l2 = "“THR udah cair?”"
    e = emoji_img("📤", 52)
    w, h = 800, 150
    L, d = card(w, h, fill=TEAL)
    f1 = fit("pb", 38, l1, w - 140); f2 = F("pb", 44)
    d.text((40, 48), l1, font=f1, fill=WHITE, anchor="lm")
    d.text((40, 104), l2, font=f2, fill=YEL, anchor="lm")
    L.alpha_composite(e, (w - 40 - e.width, int(h / 2 - e.height / 2)))
    return L


@lru_cache(None)
def follow_pill():
    a, b = "Follow Arunika", "hitungan uang harian, dibongkar 1 menit"
    f1 = F("pb", 34); f2 = fit("pb", 30, b, MAXW - 70)
    w = int(max(f1.getlength(a), f2.getlength(b)) + 70); h = 104
    pl = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0)); pd = ImageDraw.Draw(pl)
    pd.rounded_rectangle((8, 10, w + 8, h + 10), 26, fill=(20, 33, 91, 50))
    pd.rounded_rectangle((0, 0, w, h), 26, fill=TEAL, outline=NAVY, width=4)
    pd.text((w / 2, 32), a, font=f1, fill=YEL, anchor="mm")
    pd.text((w / 2, 74), b, font=f2, fill=WHITE, anchor="mm")
    pl.info["nw"] = w; pl.info["nh"] = h
    return pl


@lru_cache(None)
def calendar(circle=1.0):
    w, h = 520, 560
    L, d = card(w, h, fill=WHITE, ow=7)
    d.rounded_rectangle((0, 0, w, 130), 30, fill=RED); d.rectangle((0, 80, w, 130), fill=RED)
    d.rounded_rectangle((0, 0, w, h), 30, outline=NAVY, width=7)
    for x in (130, w - 130):
        d.rounded_rectangle((x - 14, -30, x + 14, 40), 10, fill=NAVY)
    d.text((w / 2, 72), "DESEMBER", font=F("pb", 56), fill=WHITE, anchor="mm")
    d.text((w / 2, 330), "24", font=F("pb", 230), fill=NAVY, anchor="mm")
    if circle > 0:
        n = int(60 * circle)
        pts = []
        for i in range(n + 1):
            a = -math.pi * 0.6 + 2.15 * math.pi * i / 60
            rr = 1 + 0.04 * math.sin(i * 0.7)
            pts.append((w / 2 + 190 * rr * math.cos(a), 335 + 150 * rr * math.sin(a)))
        if len(pts) > 1:
            d.line(pts, fill=RED, width=14, joint="curve")
    d.text((w / 2, 505), "paling lambat", font=F("pb", 40), fill=INK, anchor="mm")
    return L


@lru_cache(None)
def camp_card(title, sub, col, fg):
    w, h = 380, 300
    L, d = card(w, h, fill=col, ow=6)
    ws = title.split(" ")
    lines = [" ".join(ws[:2]), " ".join(ws[2:])] if len(ws) > 2 else [title]
    for j, ln in enumerate(lines):
        f = fit("pb", 54, ln, w - 50)
        d.text((w / 2, 110 + (j - (len(lines) - 1) / 2) * 66), ln, font=f, fill=fg, anchor="mm")
    d.text((w / 2, 245), sub, font=fit("pb", 34, sub, w - 50), fill=fg, anchor="mm")
    return L


@lru_cache(None)
def bar_chart(p1, p2):
    w, h = 800, 600
    L, d = card(w, h, fill=WHITE)
    base = 470
    d.line((70, base, w - 70, base), fill=NAVY, width=6)
    top = 150
    for k, (p, lab, sub, col, name) in enumerate(((p1, "1×", "THR", YEL, "INDONESIA"),
                                                   (p2, "1×", "gaji ke-13", TEAL, "FILIPINA"))):
        cx = 230 + k * 340
        hh = (base - top) * p
        if hh > 4:
            d.rounded_rectangle((cx - 100, base - hh, cx + 100, base), 18, fill=col, outline=NAVY, width=5)
        if p >= 0.98:
            d.text((cx, base - hh - 52), lab + " gaji", font=F("pb", 52), fill=NAVY, anchor="mm")
            d.text((cx, base - hh / 2), sub, font=fit("pb", 38, sub, 190), fill=NAVY, anchor="mm")
        d.text((cx, base + 52), name, font=F("pb", 40), fill=NAVY, anchor="mm")
    return L


# ---------- latar ----------
@lru_cache(None)
def base_bg():
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    top, bot = (238, 241, 246), (246, 242, 236)
    for y in range(H):
        u = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[j] + (bot[j] - top[j]) * u) for j in range(3)))
    return img


@lru_cache(None)
def bg_sun():
    img = base_bg().copy(); d = ImageDraw.Draw(img)
    d.ellipse((90, 480, 990, 1380), fill=(250, 240, 214))
    d.rectangle((0, 1390, W, H), fill=(224, 228, 236)); d.line((0, 1390, W, 1390), fill=(200, 206, 220), width=5)
    return img


@lru_cache(None)
def bg_office():
    img = base_bg().copy(); d = ImageDraw.Draw(img)
    d.rounded_rectangle((640, 560, 1100, 900), 20, fill=(214, 236, 252), outline=(190, 200, 220), width=6)  # jendela
    d.line((870, 560, 870, 900), fill=(190, 200, 220), width=6)
    d.rectangle((0, 1180, W, H), fill=(226, 212, 190)); d.line((0, 1180, W, 1180), fill=NAVY, width=6)  # meja
    d.rectangle((0, 1180, W, 1215), fill=(240, 228, 208)); d.line((0, 1215, W, 1215), fill=(200, 186, 160), width=4)
    return img


# ---------- waktu adegan ----------
SCENE_SEG = [0, 4, 7, 9, 13, 14, 17, 21, 24, 26]
SC = [0.0] + [sg(i) - 0.25 for i in SCENE_SEG[1:]] + [TOTAL]
NS = len(SCENE_SEG)
T_SWAP = 1.5                       # frame 0 -> bola dunia
CT0, CT1 = 0.7, 2.0                # counter +0x -> +1x GAJI, berhenti dtk 2,0
HEADER_T = 3.2
FOLLOW = (10.2, 14.9)              # PRB-4: dtk 10-15
T_ANS = sg(18)                     # "tetap dapat" (jawaban)
SHARE_T = sg(23)                   # "Ya, sebulan gaji." -> puncak, ajakan kirim
T_END = TOTAL - 1.5                # logo penutup <= 1,5 dtk


def scene_of(t):
    for k in range(NS):
        if t < SC[k + 1]: return k
    return NS - 1


TITLE = ((("THR, ada di ", False), ("NEGARA LAIN?", True)),)


def counter(img, t, cx, cy):
    if t < CT0 - 0.3: return
    a = pop(t, CT0 - 0.3, 0.3)
    v = "+0×" if t < CT0 + 0.6 else "+1×"
    w, h = 470, 170
    done = t >= CT1
    L, d = card(w, h, fill=YEL if done else WHITE, outline=NAVY, ow=7)
    f = F("pb", 96)
    roll = 0 if t < CT0 + 0.3 or done else 22 * math.sin((t - CT0) * 30)
    d.text((40, h / 2 + roll), v, font=f, fill=NAVY, anchor="lm")
    d.text((40 + f.getlength("+1×") + 24, h / 2 + 6), "GAJI", font=F("pb", 70), fill=NAVY, anchor="lm")
    bump = 1.0 + (0.1 * math.exp(-(t - CT1) * 6) * math.cos((t - CT1) * 20) if done else 0)
    paste_c(img, L, cx, cy, a * bump if t - CT0 + 0.3 < 0.35 else bump, 0 if done else 3 * math.sin(t * 9), tag="counter")


def scene0(img, t):
    if t < T_SWAP:
        # Aru memegang HP besar, notif "THR masuk"; Si Bocor mengendus koin
        draw_aru(img, 260, 1390, 560, t, 2.5)
        ph = phone_notif(360)
        paste_c(img, ph, 600, 880 + 6 * math.sin(t * 3), 1.0, -6 + 2 * math.sin(t * 2))
        cy = 1190 + 40 * eout((t - 0.3) / 0.6)
        paste_c(img, coin(30), 800, min(cy, 1235), 1.0, t * 200)
        sniff = 6 * math.sin(t * 22)
        paste_c(img, bocor_img(0.8), 900 + sniff, 1290)
    else:
        z = eout((t - T_SWAP) / 0.35)
        globe(img, 540, 880, int(310 * (0.6 + 0.4 * z)), t, lit=1.0, show_q=(t - T_SWAP - 0.15))
        draw_aru(img, 200, 1395, 300, t, 3.0)
        paste_c(img, bocor_img(0.55), 900 + 4 * math.sin(t * 20), 1330)
        paste_c(img, coin(24), 790, 1352, 1.0, 0)
        if t >= 1.75:
            paste_c(img, pill("INDONESIA", fill=YEL, size=36), 450, 1100, pop(t, 1.75, 0.3), tag="label indonesia")
    paste_c(img, text_block(TITLE, 74), W / 2, 450 + 2 * math.sin(t * 5), 1.0, tag="judul")
    counter(img, t, 540, 1230)


def scene1(img, t):
    """teman kantor yang tiap mau hari raya nanya 'THR udah cair?'"""
    s0 = SC[1]
    paste_c(img, text_block(((("Ada satu teman ", False), ("kayak gini,", True), (" kan?", False)),), 54),
            W / 2, 450, pop(t, s0 + 0.15, 0.3), tag="teks teman")
    paste_c(img, coworker(560), 330, 1180 - 280 + 4 * math.sin(t * 4))
    draw_aru(img, 800, 1185, 380, t, 2.0, flip=True)
    ts = [sg(5) + 0.3, sg(6) - 0.05, sg(6) + 0.55]
    pos = [(560, 575), (640, 690), (560, 805)]
    for j, (tt, (x, y)) in enumerate(zip(ts, pos)):
        if t >= tt:
            paste_c(img, bubble("THR udah cair?", size=44 + 4 * j, tail="left"), x + 40, y,
                    pop(t, tt, 0.3), 0, tag=f"bubble {j}")
    if t >= sg(6):
        paste_c(img, emoji_img("😩", 80), 860, 560 + 6 * math.sin(t * 6), pop(t, sg(6), 0.3))


def scene2(img, t):
    s0 = SC[2]
    paste_c(img, doc_card(), W / 2, 760, pop(t, s0 + 0.1, 0.4), 0, tag="kartu permenaker")
    tb = cs(11) - 0.05                         # "berhak"
    if t >= tb:
        paste_c(img, stamp("BERHAK", GREEN, 64), 700, 1040, pop(t, tb, 0.3), -8, tag="stempel berhak")
    draw_aru(img, 250, 1150, 260, t, 2.0)
    source(img, ["Permenaker No. 6/2016 tentang THR Keagamaan"], a=fade(t, s0 + 0.3))


def save_state(t):
    n = 1 + (t >= sg(11)) + (t >= sg(13))
    hl = 0 if t < sg(11) else (1 if t < sg(13) else 2)
    return n, hl


def scene3(img, t):
    n, hl = save_state(t)
    paste_c(img, save_card(n, hl), W / 2, 760, pop(t, SC[3] + 0.05, 0.4), 0, tag="kartu simpan")
    if t >= SC[3] + 0.9:
        paste_c(img, save_pill(), W / 2, 1240, pop(t, SC[3] + 0.9, 0.3), tag="pill simpan")
    draw_aru(img, 170, 1395, 220, t, 2.0)
    source(img, ["Permenaker No. 6/2016, Pasal 2, 3, 5"], a=fade(t, SC[3] + 0.3))


def scene4(img, t):
    n, hl = save_state(t)
    paste_c(img, save_card(n, hl), W / 2, 760, 1.0, 0, tag="kartu simpan")
    paste_c(img, save_pill(), W / 2, 1240, 1.0, tag="pill simpan")
    if t >= cs(22):                              # "7 hari sebelum" -> chip H-7 berdenyut
        s = 1.0 + 0.06 * math.sin((t - cs(22)) * 8)
        paste_c(img, pill("H-7", fill=RED, size=56), 820, 1100, pop(t, cs(22), 0.3) * s if t - cs(22) < 0.35 else s,
                -6, tag="chip H-7")
    draw_aru(img, 170, 1395, 220, t, 2.0)
    source(img, ["Permenaker No. 6/2016, Pasal 5"], a=1.0)


def scene5(img, t):
    """Aru menarik koper ke negara tetangga; amplop THR melayang: ikut atau hilang?"""
    s0 = SC[5]
    x = 330 + 300 * eio((t - s0) / 4.5)
    draw_aru(img, x, 1300, 400, t, 3.0)
    paste_c(img, suitcase(190), x - 230, 1185 + 6 * abs(math.sin(t * 8)), 1.0, 4 * math.sin(t * 8))
    blink = 1.0 if t < sg(16) else (0.35 + 0.65 * abs(math.cos((t - sg(16)) * 6)))
    paste_c(img, envelope(200), x, 720 + 14 * math.sin(t * 3), 1.0, 8 * math.sin(t * 2), blink)
    if t >= sg(15):
        parts = (("ikut", True), (" / ", False), ("hilang?", t >= sg(16)))
        paste_c(img, text_block((parts,), 80), W / 2, 450, pop(t, sg(15), 0.3), tag="ikut/hilang")
    else:
        paste_c(img, pill("NEGARA TETANGGA", size=46), W / 2, 450, pop(t, s0 + 0.2, 0.3), tag="pill tetangga")
    if t >= sg(16):
        paste_c(img, qbadge(50), x + 150, 640, pop(t, sg(16), 0.3), 10 * math.sin(t * 5))


def scene6(img, t):
    """Filipina: tetap dapat. Wajib sejak 1975."""
    s0 = SC[6]
    globe(img, 540, 830, 250, t, lit=0.0, phil=1.0)
    paste_c(img, pill("FILIPINA", fill=TEAL, size=58), W / 2, 450, pop(t, s0 + 0.1, 0.35), tag="pill filipina")
    if t >= T_ANS:
        paste_c(img, stamp("TETAP DAPAT", GREEN, 70), W / 2, 1150, pop(t, T_ANS, 0.35), -5, tag="stempel dapat")
        paste_c(img, envelope(150, "13"), 760, 700 + 10 * math.sin(t * 3), pop(t, T_ANS + 0.2, 0.3), 8)
    if t >= sg(19):
        tw = sg(19)
        paste_c(img, pill("WAJIB", fill=RED, size=50), 300, 600, pop(t, tw, 0.3), -8, tag="pill wajib")
    if t >= sg(20):
        yr = 1975 if t >= sg(20) + 1.0 else int(1950 + 25 * eout((t - sg(20)) / 1.0))
        paste_c(img, rich_pill((("sejak ", False), (str(yr), True)), 56, WHITE), W / 2, 1300,
                pop(t, sg(20), 0.3), tag="sejak 1975")
    draw_aru(img, 205, 1395, 230, t, 2.0)
    source(img, ["Presidential Decree No. 851 · 16 Des 1975 · Filipina"], a=fade(t, s0 + 0.3))


def scene7(img, t):
    s0 = SC[7]
    paste_c(img, rich_pill((("gaji ", False), ("ke-13", True)), 58), W / 2, 450, pop(t, s0 + 0.1, 0.35), tag="pill ke-13")
    p1 = eout((t - (s0 + 0.3)) / 0.8)
    p2 = eout((t - sg(22)) / 1.2) if t >= sg(22) else 0.0
    paste_c(img, bar_chart(round(p1, 2), round(p2, 2)), W / 2, 850, 1.0, tag="grafik batang")
    if cs(34) <= t < SHARE_T + 0.4:
        paste_c(img, pill("min. 1/12 gaji pokok setahun", fill=WHITE, size=40), W / 2, 1220,
                pop(t, cs(34), 0.3), tag="pill 1/12")
    if t >= SHARE_T + 0.4:
        paste_c(img, share_card(), W / 2, 1270 + 4 * math.sin(t * 5), pop(t, SHARE_T + 0.4, 0.35), tag="kartu kirim")
    source(img, ["Presidential Decree No. 851 (1975) · DOLE Filipina"], a=fade(t, s0 + 0.3))


def scene8(img, t):
    s0 = SC[8]
    paste_c(img, rich_pill((("nggak nunggu ", False), ("hari raya", True)), 52), W / 2, 450,
            pop(t, s0 + 0.1, 0.35), tag="pill hari raya")
    circ = clamp((t - cs(40)) / 0.7) if t >= cs(40) else 0.0
    paste_c(img, calendar(round(circ, 2)), W / 2, 820, pop(t, s0 + 0.2, 0.35), tag="kalender")
    if t >= sg(25) + 0.2:
        paste_c(img, pill("apa pun agamanya", fill=TEAL, size=48), W / 2, 1180, pop(t, sg(25) + 0.2, 0.3),
                tag="pill agama")
        paste_c(img, pill("karyawan non-manajer · kerja ≥ 1 bulan", fill=WHITE, size=34), W / 2, 1290,
                pop(t, sg(25) + 0.6, 0.3), tag="pill syarat")
    source(img, ["DOLE Filipina, Revised Guidelines 13th Month Pay"], a=fade(t, s0 + 0.3))


def scene9(img, t):
    s0 = SC[9]
    tb = cs(42)
    paste_c(img, camp_card("BONUS AKHIR TAHUN", "cuma bonus?", WHITE, NAVY), 330, 760, pop(t, tb - 0.2, 0.35),
            -3, tag="kubu bonus")
    paste_c(img, camp_card("THR JUGA", "sama aja?", YEL, NAVY), 750, 760, pop(t, sg(27), 0.35), 3, tag="kubu thr")
    if t >= sg(27) - 0.2:
        paste_c(img, pill("VS", fill=RED, size=50), W / 2, 760, pop(t, sg(27) - 0.2, 0.3), tag="vs")
    paste_c(img, pill("Gaji ke-13 Filipina itu…", size=46), W / 2, 450, pop(t, s0 + 0.1, 0.3), tag="pill tanya")
    if t >= sg(28) and t < T_END:
        parts = (("SAMA", t >= sg(29)), (" / ", False), ("BEDA?", t >= sg(30)))
        paste_c(img, rich_pill(parts, 64, WHITE), W / 2, 1060, pop(t, sg(28), 0.3), tag="sama/beda")
        paste_c(img, pill("tulis di kolom komentar", fill=NAVY, size=42), W / 2, 1185, pop(t, sg(28) + 0.3, 0.3),
                tag="pill komentar")
    if t >= T_END:
        paste_c(img, rich_pill((("SAMA", True), (" / ", False), ("BEDA?", True)), 64, WHITE), W / 2, 1060, 1.0,
                tag="sama/beda")
        paste_c(img, logo_w(320), W / 2, 1230, 0.9 + 0.1 * back((t - T_END) / 0.3), 0, fade(t, T_END, 0.2), tag="logo")
    draw_aru(img, 205, 1395, 230, t, 4.0)


SCENES = [scene0, scene1, scene2, scene3, scene4, scene5, scene6, scene7, scene8, scene9]
BGS = [bg_sun, bg_office, bg_sun, bg_sun, bg_sun, bg_sun, bg_sun, bg_sun, bg_sun, bg_sun]
assert len(SCENES) == NS


@lru_cache(None)
def header():
    L = Image.new("RGBA", (W, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    f = F("pb", 32); s = "UANG SEHARI-HARI"
    w1 = f.getlength(s) + 52
    d.rounded_rectangle((XMIN, 33, XMIN + w1, 97), 32, fill=NAVY)
    d.text((XMIN + 26, 66), s, font=f, fill=WHITE, anchor="lm")
    lg = logo_w(190)
    L.alpha_composite(lg, (int(XMAX - lg.width), int(65 - lg.height / 2)))
    return L, (XMIN, XMIN + w1), (XMAX - lg.width, XMAX)


# ---------- subtitle 1 baris (PRB-37) ----------
@lru_cache(None)
def sub_img(text, keys):
    f = F("pb", 54)
    words = text.split(" ")
    parts = [(w_ + ("" if j == len(words) - 1 else " "), w_ in keys) for j, w_ in enumerate(words)]
    tw = sum(f.getlength(s) for s, _ in parts)
    while tw > MAXW - 60:
        f = F("pb", f.size - 2); tw = sum(f.getlength(s) for s, _ in parts)
    w = int(tw + 48); h = f.size + 34
    L = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w, h), 22, fill=NAVY)
    x = 24
    for s, k in parts:
        lw = f.getlength(s.rstrip())
        if k:
            d.rounded_rectangle((x - 8, 8, x + lw + 8, h - 8), 12, fill=YEL)
        d.text((x, h / 2 + 2), s, font=f, fill=NAVY if k else WHITE, anchor="lm")
        x += f.getlength(s)
    L.info["nw"] = w; L.info["nh"] = h
    return L


def subtitle(img, t):
    idx = None
    for i in range(len(TIM)):
        st = 0.0 if i == 0 else cs(i) - 0.05
        en = (cs(i + 1) - 0.05) if i + 1 < len(TIM) else ce(i) + 0.35
        if st <= t < en: idx = i; break
    if idx is None: return
    c = TIM[idx]
    st = 0.0 if idx == 0 else cs(idx) - 0.05
    s = 1.0 if idx == 0 else 0.92 + 0.08 * back((t - st) / 0.2)
    paste_c(img, sub_img(c["text"], tuple(c["keys"])), W / 2, 1460, s, tag="subtitle")


def frame(t):
    BOXES.clear()
    k = scene_of(t)
    ts = t - SC[k]
    img = BGS[k]().copy()
    if k > 0 and ts < 0.35:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        SCENES[k](layer, t)
        n = len(BOXES)
        s = min(1.0, 0.94 + 0.06 * back(ts / 0.35))
        paste_c(img, layer, W / 2, H / 2, s)
        for j in range(n):                   # skala kotak yang dilacak ikut transisi
            tag, x0, x1, y0, y1 = BOXES[j]
            BOXES[j] = (tag, W / 2 + (x0 - W / 2) * s, W / 2 + (x1 - W / 2) * s,
                        H / 2 + (y0 - H / 2) * s, H / 2 + (y1 - H / 2) * s)
    else:
        SCENES[k](img, t)
    if t >= HEADER_T:
        Hd, (p0, p1), (l0, l1) = header()
        paste_c(img, Hd, W / 2, 305, 1, 0, clamp((t - HEADER_T) / 0.3))
        track("header pill", p0, p1, 273, 337); track("header logo", l0, l1, 273, 337)
    if FOLLOW[0] <= t < FOLLOW[1]:
        a = min(clamp((t - FOLLOW[0]) / 0.25), clamp((FOLLOW[1] - t) / 0.25))
        paste_c(img, follow_pill(), W / 2, 1305, 1, 0, a, tag="pill follow")
    subtitle(img, t)
    return img.convert("RGB")


def check(step=0.1):
    bad = {}; widest = {}
    for j in range(int(TOTAL / step) + 1):
        t = min(TOTAL - 0.01, j * step)
        frame(t)
        for tag, x0, x1, y0, y1 in BOXES:
            widest[tag] = max(widest.get(tag, 0), x1 - x0)
            if (x1 - x0) > MAXW + 0.5 or x0 < XMIN - 0.5 or x1 > XMAX + 0.5 or y0 < YMIN - 0.5 or y1 > YMAX + 0.5:
                bad.setdefault(tag, []).append((round(t, 1), round(x0), round(x1), round(y0), round(y1)))
    for tag in sorted(widest, key=lambda k: -widest[k]):
        print(f"{tag:20s} lebar maks {widest[tag]:6.0f}")
    if bad:
        for tag, v in bad.items(): print("PELANGGARAN", tag, len(v), v[:3])
        sys.exit(1)
    print("OK: teks/kartu <= 800 px, di dalam x 130..950 dan y <= 1632")


def events():
    ev = [{"t": SC[k] - 0.1, "sfx": "whoosh", "gain": 0.28} for k in range(1, NS)]
    ev.append({"t": 0.3, "sfx": "pop", "gain": 0.25})                 # koin jatuh
    ev.append({"t": T_SWAP - 0.1, "sfx": "whoosh", "gain": 0.26})     # ke bola dunia
    for j in range(4):
        ev.append({"t": round(CT0 + 0.3 + j * 0.25, 3), "sfx": "klik", "gain": 0.25})
    ev.append({"t": CT1, "sfx": "cring", "gain": 0.32})               # +1x GAJI
    ev += [{"t": T_SWAP + 0.15 + j * 0.18, "sfx": "pop", "gain": 0.16} for j in range(4)]
    ev += [{"t": sg(5) + 0.3, "sfx": "pop", "gain": 0.24}, {"t": sg(6) - 0.05, "sfx": "pop", "gain": 0.24},
           {"t": sg(6) + 0.55, "sfx": "pop", "gain": 0.24}]
    ev.append({"t": FOLLOW[0], "sfx": "klik", "gain": 0.28})
    ev.append({"t": cs(11) - 0.05, "sfx": "pop", "gain": 0.32})       # stempel BERHAK
    ev += [{"t": SC[3] + 0.05, "sfx": "pop", "gain": 0.3}, {"t": sg(11), "sfx": "pop", "gain": 0.26},
           {"t": sg(13), "sfx": "pop", "gain": 0.26}, {"t": SC[3] + 0.9, "sfx": "klik", "gain": 0.26},
           {"t": cs(22), "sfx": "pop", "gain": 0.26}]
    ev += [{"t": sg(15), "sfx": "pop", "gain": 0.26}, {"t": sg(16), "sfx": "pop", "gain": 0.26}]
    ev.append({"t": T_ANS, "sfx": "ding", "gain": 0.45})              # jawaban
    ev += [{"t": sg(19), "sfx": "pop", "gain": 0.28}, {"t": sg(20), "sfx": "klik", "gain": 0.25},
           {"t": sg(20) + 1.0, "sfx": "ding", "gain": 0.22}]
    ev += [{"t": sg(22), "sfx": "whoosh", "gain": 0.18}, {"t": cs(34), "sfx": "pop", "gain": 0.24},
           {"t": SHARE_T, "sfx": "cring", "gain": 0.3}, {"t": SHARE_T + 0.4, "sfx": "pop", "gain": 0.26}]
    ev += [{"t": cs(40), "sfx": "whoosh", "gain": 0.18}, {"t": sg(25) + 0.2, "sfx": "pop", "gain": 0.24}]
    ev += [{"t": cs(42) - 0.2, "sfx": "pop", "gain": 0.28}, {"t": sg(27), "sfx": "pop", "gain": 0.28},
           {"t": sg(28), "sfx": "ding", "gain": 0.3}, {"t": T_END, "sfx": "pop", "gain": 0.22}]
    json.dump(sorted(ev, key=lambda e: e["t"]), open("events.json", "w"), indent=1)
    print(len(ev), "events")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "events":
        events()
    elif cmd == "check":
        check()
    elif cmd == "scenes":
        print([round(x, 2) for x in SC]); print("jawaban", round(T_ANS, 2), "share", round(SHARE_T, 2))
    elif cmd == "stills":
        ts = [float(x) for x in sys.argv[2].split(",")]
        ims = []
        for tt in ts:
            im = frame(tt); im.save(f"still_{tt:.2f}.png"); ims.append(im.resize((360, 640)))
        cols_ = min(6, len(ims)); rows = math.ceil(len(ims) / cols_)
        sh = Image.new("RGB", (360 * cols_, 640 * rows), WHITE)
        for j, im in enumerate(ims):
            sh.paste(im, ((j % cols_) * 360, (j // cols_) * 640))
        sh.save(os.environ.get("SHEET", "sheet.png")); print("sheet")
    elif cmd == "video":
        out, a, b = sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                              "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                              "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        n0, n1 = round(a * FPS), round(b * FPS)
        for n in range(n0, n1):
            p.stdin.write(frame(n / FPS).tobytes())
        p.stdin.close(); p.wait(); print(out, n1 - n0, "frames")
