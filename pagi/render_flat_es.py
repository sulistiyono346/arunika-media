"""Renderer ARN-70 "Esmu CAIR duluan di mana?" -- REEL PENDEK BISU 20 dtk tanpa VO (eksperimen 1/4, PRB-73),
Flat 2D latar terang. Acuan: render_flat_kaleng.py (reel bisu 26 Nov). Nampan = ALUMINIUM (215 vs kayu ek 0,17 W/m.K).
Netral platform (PRB-75): teks penting di x 130..950 dan y 300..1632 (di luar 15% bawah & 12% kanan), tanpa UI aplikasi.

  python3 render_flat_es.py events                 -> events.json (sfx untuk mix_es.py)
  python3 render_flat_es.py check                  -> cek area aman
  python3 render_flat_es.py stills 0,1.6,...       -> still_*.png + sheet.png
  python3 render_flat_es.py video out.mp4 0 20
"""
import json, math, os, sys, subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_gaya_frame0 import F, clamp, eio, NAVY, TEAL, YEL, WHITE, CREAM, GREY_T, RED, SAFE_X

W, H, FPS = 1080, 1920, 30
TOTAL = 20.0
MEDIA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
INK = (60, 66, 92)
WATER = (150, 205, 240); ICE_F = (234, 247, 255); ICE_O = (100, 160, 215)
HOT = (240, 120, 40); SKIN = (254, 212, 176)
ALU = (198, 205, 214); ALU_L = (232, 237, 243); WOOD = (206, 150, 96); WOOD_D = (168, 112, 66)
MAXW = 800; XMIN, XMAX = SAFE_X, 950          # 12% kanan = x > 950
YMIN, YMAX = 300, 1632                        # 15% bawah = y > 1632

# adegan sesuai naskah final: [1]0-1,5 [2]1,5-3,5 [3]3,5-6 [4]6-10 [5]10-14 [6]14-16,5 [7]16,5-18,5 [8]18,5-20
SC = [0.0, 1.5, 3.5, 6.0, 10.0, 14.0, 16.5, 18.5, TOTAL]
NS = len(SC) - 1
T_ANS = 14.0                   # jawaban = 70% durasi
LX, RX = 335, 745              # pusat nampan / talenan
SY, TY = 1180, 1220            # permukaan benda / meja
T_DROP = 0.32                  # es mendarat ("tuk-tuk")


def scene_of(t):
    for k in range(NS):
        if t < SC[k + 1]: return k
    return NS - 1


def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def pop(t, t0, d=0.35): return 0.0 if t < t0 else back((t - t0) / d)
def fade(t, t0, d=0.2): return clamp((t - t0) / d)
def win(t, a, b, d=0.15): return min(fade(t, a, d), clamp((b - t) / d))


BOXES = []
def track(tag, x0, x1, y0, y1): BOXES.append((tag, x0, x1, y0, y1))


def trim(im): return im.crop(im.getbbox())
ARU = trim(Image.open(MEDIA + "/maskot/aru-syal-bendera.png").convert("RGBA"))   # 629x984
LOGO = trim(Image.open(MEDIA + "/brand/arunika-logo.png").convert("RGBA"))
HAND_UP = (52, 369); SHOULDER_R = (447, 481)   # koordinat di ARU (belum di-flip)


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
    nw0 = im.info.get("nw", im.width); nh0 = im.height
    if tag and nw0 * scale > MAXW:
        scale = max(1.0, MAXW / nw0)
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


def fit(name, size, s, maxw):
    f = F(name, size)
    while f.getlength(s) > maxw and size > 14:
        size -= 2; f = F(name, size)
    return f


EMOJI_F = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
@lru_cache(None)
def emoji_img(ch, h):
    f = ImageFont.truetype(EMOJI_F, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    im = trim(im); r = h / im.height
    return im.resize((max(1, int(im.width * r)), h), Image.LANCZOS)


def rich_line(d, cx, cy, parts, f, base=NAVY, hl=YEL, hl_fg=NAVY, on_dark=False):
    widths = [f.getlength(s) for s, _ in parts]
    x = cx - sum(widths) / 2
    for (s, k), w_ in zip(parts, widths):
        if k:
            d.rounded_rectangle((x - 8, cy - f.size * 0.62, x + w_ + 8, cy + f.size * 0.62), 14, fill=hl)
            d.text((x, cy + 2), s, font=f, fill=hl_fg, anchor="lm")
        else:
            d.text((x, cy + 2), s, font=f, fill=(WHITE if on_dark else base), anchor="lm")
        x += w_
    return sum(widths)


@lru_cache(None)
def pill(text, fill=NAVY, fg=WHITE, size=50, padx=34):
    f = F("pb", size); w = int(f.getlength(text) + 2 * padx); h = size + 44
    im = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 10, w + 8, h + 10), h // 2, fill=(20, 33, 91, 55))
    d.rounded_rectangle((0, 0, w, h), h // 2, fill=fill, outline=NAVY, width=5)
    d.text((w / 2, h / 2 + 2), text, font=f, fill=fg, anchor="mm")
    im.info["nw"] = w
    return im


@lru_cache(None)
def text_block(lines, size=66, on_card=False, stroke=False, col=NAVY):
    """lines: tuple of tuple(parts) -> lapisan teks besar terpusat (maks 800 px)."""
    f = F("pb", size)
    for ln in lines:
        while sum(f.getlength(s) for s, _ in ln) > (MAXW - 64 if on_card else MAXW - 26):
            size -= 2; f = F("pb", size)
    lh = int(size * 1.32)
    w = int(max(sum(f.getlength(s) for s, _ in ln) for ln in lines)) + (60 if on_card else 20)
    h = lh * len(lines) + (40 if on_card else 16)
    L = Image.new("RGBA", (w + 14, h + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if on_card:
        d.rounded_rectangle((8, 10, w + 8, h + 10), 36, fill=(20, 33, 91, 60))
        d.rounded_rectangle((0, 0, w, h), 36, fill=NAVY)
    for j, ln in enumerate(lines):
        cy = h / 2 + (j - (len(lines) - 1) / 2) * lh
        if stroke:
            x = w / 2 - sum(f.getlength(s) for s, _ in ln) / 2
            for s, k in ln:
                d.text((x, cy), s, font=f, fill=(YEL if k else col), anchor="lm", stroke_width=5, stroke_fill=NAVY)
                x += f.getlength(s)
        else:
            rich_line(d, w / 2, cy, list(ln), f, base=col, on_dark=on_card)
    L.info["nw"] = w
    return L


def small_note(img, s, cx, cy, size=34, col=INK, fill=WHITE, tag=None, alpha=1.0, scale=1.0):
    f = fit("pb", size, s, 600)
    w = int(f.getlength(s) + 36); h = size + 26
    L = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w, h), h // 2, fill=fill, outline=NAVY, width=4)
    d.text((w / 2, h / 2 + 2), s, font=f, fill=col, anchor="mm")
    L.info["nw"] = w
    paste_c(img, L, cx, cy, scale, 0, alpha, tag=tag)


def source(img, lines, y0=1548, a=1.0):
    if a <= 0: return
    L = Image.new("RGBA", (W, 40 * len(lines) + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for j, s in enumerate(lines):
        f = fit("pm", 28, s, MAXW)
        d.text((W / 2, 20 + j * 38), s, font=f, fill=INK if j == 0 else GREY_T, anchor="mm")
        lw = f.getlength(s); track("sumber", W / 2 - lw / 2, W / 2 + lw / 2, y0 + j * 38 - 18, y0 + j * 38 + 18)
    paste_c(img, L, W / 2, y0 + L.height / 2 - 20, 1, 0, a)


# ---------- latar & benda ----------
@lru_cache(None)
def bg_split():
    img = Image.new("RGBA", (W, H), CREAM); d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W // 2, TY), fill=(228, 239, 252))       # sisi LOGAM: biru muda
    d.rectangle((W // 2, 0, W, TY), fill=(255, 238, 218))       # sisi KAYU: krem hangat
    # meja
    d.rectangle((0, TY, W, TY + 34), fill=(246, 236, 220)); d.line((0, TY, W, TY), fill=NAVY, width=6)
    d.rectangle((0, TY + 34, W, H), fill=(226, 212, 190)); d.line((0, TY + 34, W, TY + 34), fill=NAVY, width=5)
    return img


def tray(img, cx):
    d = ImageDraw.Draw(img)
    poly = [(cx - 180, SY), (cx + 180, SY), (cx + 160, TY + 2), (cx - 160, TY + 2)]
    d.polygon([(x + 8, y + 8) for x, y in poly], fill=(20, 33, 91, 40))
    d.polygon(poly, fill=ALU)
    d.line((cx - 168, SY + 7, cx + 168, SY + 7), fill=ALU_L, width=6)
    d.line(poly + [poly[0]], fill=NAVY, width=6)
    d.text((cx, (SY + TY) / 2 + 4), "aluminium", font=F("pm", 22), fill=(110, 118, 132), anchor="mm")


def board(img, cx):
    d = ImageDraw.Draw(img)
    x0, x1 = cx - 180, cx + 180
    d.rounded_rectangle((x0 + 8, SY + 8, x1 + 8, TY + 10), 12, fill=(20, 33, 91, 40))
    d.rounded_rectangle((x0, SY - 10, x1, TY + 2), 12, fill=WOOD)
    for j, yy in enumerate((SY + 2, SY + 14, SY + 26)):
        d.arc((x0 + 30 + j * 40, yy - 6, x1 - 60 - j * 20, yy + 10), 190, 350, fill=WOOD_D, width=3)
    d.ellipse((x1 - 40, SY + 1, x1 - 20, SY + 17), fill=(255, 238, 218), outline=NAVY, width=4)
    d.rounded_rectangle((x0, SY - 10, x1, TY + 2), 12, outline=NAVY, width=6)


def surf(cx): return SY - (10 if cx > W / 2 else 0)


def ice(img, cx, m, base=None, S0=150, dy=0.0):
    """m = 0 (kotak utuh) .. 1 (tinggal genangan)."""
    base = surf(cx) if base is None else base
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    pw = S0 * (0.95 + 1.45 * m); ph = 10 + 16 * m
    if m > 0.03:
        d.ellipse((cx - pw / 2, base - ph / 2, cx + pw / 2, base + ph / 2), fill=WATER + (230,), outline=ICE_O + (255,), width=3)
        d.arc((cx - pw / 3, base - ph / 3, cx, base + ph / 4), 190, 300, fill=WHITE, width=3)
    if m < 0.98:
        s = S0 * (1 - 0.42 * m); hgt = s * (1 - 0.15 * m)
        r = min(s / 2 - 1, 10 + 46 * m)
        y1 = base + dy; y0 = y1 - hgt
        d.rounded_rectangle((cx - s / 2, y0, cx + s / 2, y1), int(r), fill=ICE_F, outline=ICE_O, width=6)
        d.line((cx - s / 2 + r * 0.6 + 12, y0 + 18, cx + s / 4, y0 + 18), fill=WHITE, width=7)
        d.line((cx - s / 2 + 16, y0 + r * 0.6 + 16, cx - s / 2 + 16, y1 - r * 0.6 - 14), fill=WHITE, width=6)
        d.line((cx + s / 2 - 22, y0 + s * 0.45, cx + s / 2 - 22, y1 - r * 0.5 - 14), fill=(200, 228, 248), width=5)
    img.alpha_composite(L)


# meleleh (ilustrasi time-lapse): sebelum dtk 14 keduanya mirip (mulai membulat), dtk 14 kiri genangan
def melt_L(t):
    if t < T_ANS: return 0.24 * eio((t - 1.5) / 12.5)
    return 0.24 + 0.76 * eout((t - T_ANS) / 0.35)
def melt_R(t):
    if t < T_ANS: return 0.17 * eio((t - 1.5) / 12.5)
    return 0.17 + 0.08 * eout((t - T_ANS) / 0.35)


def sim_sec(t):
    """jam time-lapse (ilustrasi): 0 di dtk 1,5 -> 40:00 di dtk 14, makin cepat di adegan 5."""
    if t < 1.5: return 0
    if t < 10: return (t - 1.5) / 8.5 * 12 * 60
    x = clamp((t - 10) / 4.0)
    return 12 * 60 + 28 * 60 * x ** 1.6


def clock(img, t, cy=372, big=False):
    s = int(min(sim_sec(t), 40 * 60)); txt = f"{s // 60:02d}:{s % 60:02d}"
    f = F("pb", 84 if big else 74)
    w = 360 if big else 330; h = 124 if big else 112
    L = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((8, 10, w + 8, h + 10), 28, fill=(20, 33, 91, 50))
    d.rounded_rectangle((0, 0, w, h), 28, fill=WHITE, outline=NAVY, width=6)
    cx0, cy0, r = 52, h / 2, 28
    d.ellipse((cx0 - r, cy0 - r, cx0 + r, cy0 + r), outline=NAVY, width=6)
    a = t * (14 if t < 10 else 30)
    d.line((cx0, cy0, cx0 + 20 * math.sin(a), cy0 - 20 * math.cos(a)), fill=RED, width=5)
    d.text((w / 2 + 34, h / 2 + 4), txt, font=f, fill=NAVY, anchor="mm")
    L.info["nw"] = w
    paste_c(img, L, W / 2, cy, pop(t, 1.5, 0.3) if t < 2 else 1.0, tag="jam")
    small_note(img, "time-lapse · ilustrasi", W / 2, cy + (96 if big else 90), 28, col=GREY_T, tag="label ilustrasi",
               alpha=fade(t, 1.6, 0.2) if t < 2 else 1.0)


def labels(img, t, t0=0.15):
    a = 1.0                                   # label sisi tampil sejak frame 0
    paste_c(img, pill("LOGAM", NAVY, WHITE, 60), LX, 1330, a, tag="label LOGAM")
    paste_c(img, pill("KAYU", NAVY, YEL, 60), RX, 1330, a, tag="label KAYU")


def aru_behind(img, t, flip=False, cx=540, top=740, h=640):
    im = aru_h(h, flip); r = h / ARU.height
    bob = 5 * math.sin(2 * math.pi * 1.2 * t)
    x0 = cx - im.width / 2; y0 = top + bob
    img.alpha_composite(im, (int(x0), int(y0)))
    return x0, y0, r


def aru_pt(pt, x0, y0, r, flip):
    px = (ARU.width - pt[0]) if flip else pt[0]
    return x0 + px * r, y0 + pt[1] * r


def arm(img, p0, p1):
    d = ImageDraw.Draw(img)
    d.line((p0, p1), fill=NAVY, width=44); d.line((p0, p1), fill=SKIN, width=30)
    d.ellipse((p0[0] - 30, p0[1] - 30, p0[0] + 30, p0[1] + 30), fill=NAVY)        # lengan baju
    x, y = p1
    d.ellipse((x - 30, y - 30, x + 30, y + 30), fill=SKIN, outline=NAVY, width=6)


def ir_gun(img, hx, hy, tx, ty, t, flip):
    d = ImageDraw.Draw(img)
    s = -1 if flip else 1
    # sinar
    d.line((hx, hy + 10, tx, ty), fill=(255, 60, 60), width=5)
    d.ellipse((tx - 12, ty - 12, tx + 12, ty + 12), fill=(255, 60, 60), outline=WHITE, width=3)
    ang = math.atan2(ty - hy, tx - hx)
    L = Image.new("RGBA", (200, 140), (0, 0, 0, 0)); g = ImageDraw.Draw(L)
    g.rounded_rectangle((20, 30, 170, 76), 16, fill=YEL, outline=NAVY, width=6)
    g.rounded_rectangle((40, 66, 86, 130), 12, fill=(70, 78, 100), outline=NAVY, width=6)
    g.rectangle((160, 40, 184, 66), fill=NAVY)
    paste_c(img, L, hx, hy + 10, 1.0, -math.degrees(ang))


@lru_cache(None)
def screen_card(s="SUHU RUANG"):
    f = F("pb", 36); w = int(f.getlength(s) + 50); h = 78
    L = Image.new("RGBA", (w + 10, h + 34), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w, h), 18, fill=(26, 40, 60), outline=NAVY, width=5)
    d.text((w / 2, h / 2 + 2), s, font=f, fill=(120, 240, 200), anchor="mm")
    d.polygon([(w / 2 - 16, h), (w / 2 + 16, h), (w / 2, h + 26)], fill=NAVY)
    L.info["nw"] = w
    return L


def shiver(img, cx, cy, t):
    d = ImageDraw.Draw(img)
    for j in range(3):
        r = 46 + j * 22 + 4 * math.sin(t * 30 + j)
        d.arc((cx - r, cy - r, cx + r, cy + r), 200, 250, fill=(52, 132, 220), width=6)
        d.arc((cx - r, cy - r, cx + r, cy + r), 290, 340, fill=(52, 132, 220), width=6)


@lru_cache(None)
def bubble(s, fg=NAVY, fill=WHITE, size=52):
    f = F("pb", size); w = int(f.getlength(s) + 50); h = size + 40
    L = Image.new("RGBA", (w + 12, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w, h), 26, fill=fill, outline=NAVY, width=5)
    d.polygon([(w / 2 - 14, h - 3), (w / 2 + 14, h - 3), (w / 2 + 4, h + 30)], fill=fill, outline=NAVY)
    d.line((w / 2 - 12, h - 3, w / 2 + 12, h - 3), fill=fill, width=6)
    d.text((w / 2, h / 2 + 2), s, font=f, fill=fg, anchor="mm")
    L.info["nw"] = w
    return L


def heat_arrow(d, x0, y0, x1, y1, ph, col=HOT, w=8):
    """panah panas bergelombang dari (x0,y0) ke (x1,y1); ph = fase gerak 0..1 (kepala berjalan)."""
    pts = []
    n = 24
    L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; px, py = -uy, ux
    k = clamp(ph)
    for i in range(n + 1):
        s = i / n * k
        a = 9 * math.sin(s * 14 + ph * 6)
        pts.append((x0 + ux * L * s + px * a, y0 + uy * L * s + py * a))
    if len(pts) > 1:
        d.line(pts, fill=col, width=w, joint="curve")
        hx, hy = pts[-1]
        d.polygon([(hx + ux * 20, hy + uy * 20), (hx - ux * 6 + px * 15, hy - uy * 6 + py * 15),
                   (hx - ux * 6 - px * 15, hy - uy * 6 - py * 15)], fill=col)


# ---------- teks per adegan ----------
TITLE = ((("Esmu ", False), ("CAIR", True)), (("duluan di mana?", False),))
GUESS = ((("Tebak dulu:", False),), (("LOGAM", True), ("  atau  ", False), ("KAYU", True), ("?", False)))
SAMA = ((("Suhunya ", False), ("SAMA.", True)),)
DINGIN = ((("Logam terasa ", False), ("DINGIN", True), ("…", False)),)
AWET = ((("…jadi es di logam", False),), (("lebih ", False), ("AWET", True), ("?", False)))
TUNGGU = ((("Tunggu…", False),),)
ANS = ((("LOGAM,", True),), (("jauh lebih cepat!", True),))
WHY1 = ((("Logam mengalirkan panas", False),), ((">1.000× lebih cepat", True), (" dari kayu", False)))
WHY2 = ((("Makanya logam terasa ", False), ("DINGIN:", True)), (("panas tanganmu yang tersedot.", False),))
LAST = ((("Tadi kamu tebak", False),), (("LOGAM", True), ("  atau  ", False), ("KAYU", True), ("?", False)))
FOLLOW = ((("Follow Arunika: tiap Senin, Rabu, Jumat", False),), (("kami bongkar benda di rumahmu", False),))


def put_text(img, lines, cy, t, t0, size=66, tag="teks", **kw):
    a = pop(t, t0, 0.3)
    paste_c(img, text_block(lines, size, **kw), W / 2, cy, a, tag=tag)


def table_scene(img, t, aru=True):
    img.alpha_composite(bg_split())
    k = scene_of(t)
    flip = False; hand_target = None; gun = None
    if k == 2:                                           # termometer inframerah: nampan lalu talenan
        flip = t >= 4.75
    if k == 3:                                           # sentuh nampan (6-7,6) lalu talenan (7,6-9,2)
        if t < 7.6: flip = True; hand_target = (LX - 120, SY + 6)
        elif t < 9.2: flip = False; hand_target = (RX + 120, SY - 4)
    if k == 6:                                           # panah dari tangan ke nampan (17,6-18,5)
        if t >= 17.6: flip = True; hand_target = (LX - 120, SY + 6)
    if aru:
        x0, y0, r = aru_behind(img, t, flip)
        img.alpha_composite(bg_split().crop((0, TY - 3, W, H)), (0, TY - 3))   # meja depan menutupi kaki Aru
    tray(img, LX); board(img, RX)
    # es: jatuh bersamaan di dtk 0..T_DROP
    dy = 0.0
    if t < T_DROP:
        dy = -340 * (1 - eio(t / T_DROP) ** 1.6)
    elif t < T_DROP + 0.18:
        dy = -14 * math.sin(math.pi * (t - T_DROP) / 0.18)
    ice(img, LX, melt_L(t), dy=dy); ice(img, RX, melt_R(t), dy=dy)
    if aru and hand_target is not None:
        sh = aru_pt(SHOULDER_R, x0, y0, r, flip)
        e = eout((t - (6.0 if t < 7.6 else 7.6 if t < 16 else 17.6)) / 0.3)
        p1 = (sh[0] + (hand_target[0] - sh[0]) * e, sh[1] + (hand_target[1] - sh[1]) * e)
        arm(img, sh, p1)
    if aru and k == 2:
        hx, hy = aru_pt(HAND_UP, x0, y0, r, flip)
        tgt = (LX + 70, SY - 6) if t < 4.75 else (RX - 70, SY - 16)
        if 3.65 <= t < 5.75:
            ir_gun(img, hx, hy, tgt[0], tgt[1], t, flip)
    return k


def scene_table(img, t):
    k = table_scene(img, t, aru=(k_of := scene_of(t)) not in (5,))
    labels(img, t)
    if k == 0:
        paste_c(img, text_block(TITLE, 96), W / 2, 450 + 2 * math.sin(t * 6), 1.0, tag="judul")
        if T_DROP <= t:
            a = pop(t, T_DROP, 0.25)
            paste_c(img, bubble("tuk!", size=40), LX + 120, 1010, a, tag="tuk kiri")
            paste_c(img, bubble("tuk!", size=40), RX - 110, 1000, a, tag="tuk kanan")
        return
    clock(img, t)
    if k == 1:
        put_text(img, GUESS, 630, t, 1.6, 64, on_card=True, tag="pill tebak")
    elif k == 2:
        put_text(img, SAMA, 620, t, 3.6, 72, tag="teks sama")
        if t >= 3.95: paste_c(img, screen_card(), LX - 30, 985, pop(t, 3.95, 0.3), tag="layar kiri")
        if t >= 4.95: paste_c(img, screen_card(), RX + 40, 975, pop(t, 4.95, 0.3), tag="layar kanan")
    elif k == 3:
        if t < 8.6:
            put_text(img, DINGIN, 620, t, 6.1, 66, tag="teks dingin")
        else:
            put_text(img, AWET, 610, t, 8.6, 70, tag="teks awet")
        if 6.25 <= t < 7.6:
            shiver(img, LX - 120, SY - 20, t)
            paste_c(img, bubble("brr!", fg=(52, 132, 220)), LX - 20, 930 + 3 * math.sin(t * 40), pop(t, 6.3, 0.25), tag="brr")
        if t >= 7.85:
            small_note(img, "kayu biasa aja", 790, 1000, 34, tag="kayu biasa", scale=pop(t, 7.85, 0.3))
    elif k == 5:
        ans_scene(img, t)
    elif k == 6:
        why_scene(img, t)


def ans_scene(img, t):
    paste_c(img, text_block(ANS, 92, stroke=True), W / 2, 610, pop(t, 14.05, 0.35), tag="jawaban")
    # "plik!" tetesan di nampan
    if t >= 14.2:
        paste_c(img, bubble("plik!", fg=(40, 120, 200), size=44), LX - 60, 1040 + 2 * math.sin(t * 20), pop(t, 14.2, 0.25), tag="plik")
    if t >= 14.4:
        s = 0.85 + 0.15 * back((t - 14.4) / 0.35)
        paste_c(img, share_card(), W / 2, 850 + 3 * math.sin(t * 5), s, 0, fade(t, 14.4, 0.15), tag="kartu kirim")
    source(img, ["uji es di logam vs kayu · Thermtest", "demo es di aluminium · UCSC Physics"], a=fade(t, 14.1))


@lru_cache(None)
def share_card():
    f = F("pb", 46)
    l1 = "Kirim ke teman yang selalu"; l2 = "taruh es di nampan"
    w = int(f.getlength(l1) + 70); h = 160
    L = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((10, 12, w + 10, h + 12), 30, fill=(20, 33, 91, 45))
    d.rounded_rectangle((0, 0, w, h), 30, fill=NAVY, outline=NAVY, width=5)
    d.text((w / 2, 50), l1, font=f, fill=WHITE, anchor="mm")
    e = emoji_img("📤", 54); tw = f.getlength(l2)
    x0 = (w - tw - 68) / 2
    d.text((x0, 112), l2, font=f, fill=YEL, anchor="lm")
    L.alpha_composite(e, (int(x0 + tw + 14), int(112 - e.height / 2)))
    L.info["nw"] = w
    return L


def why_scene(img, t):
    d = ImageDraw.Draw(img)
    if t < 17.6:
        put_text(img, WHY1, 610, t, 16.55, 60, tag="teks kenapa")
        # kiri: banyak panah cepat dari udara -> nampan -> bawah es; kanan: 1-2 panah pelan
        for j in range(5):
            ph = ((t - 16.5) * 1.6 + j * 0.2) % 1.0
            x = LX - 150 + j * 75
            heat_arrow(d, x, 900, x + 0.3 * (LX - x), SY - 4, ph)
        for j in range(2):
            ph = ((t - 16.5) * 0.45 + j * 0.5) % 1.0
            x = RX - 70 + j * 140
            heat_arrow(d, x, 900, x + 0.2 * (RX - x), SY - 16, ph, w=6)
        source(img, ["aluminium 215 vs kayu ek 0,17 W/m·K", "Engineering ToolBox"], a=fade(t, 16.6))
    else:
        put_text(img, WHY2, 610, t, 17.6, 56, tag="teks tangan")
        hx, hy = LX - 120, SY + 6
        for j in range(3):
            ph = ((t - 17.6) * 1.8 + j * 0.33) % 1.0
            heat_arrow(d, hx - 40 + j * 40, hy - 150, hx - 30 + j * 30, hy - 30, ph, w=7)
        small_note(img, "panas tanganmu", LX + 40, 900, 32, col=HOT, tag="lbl panas", scale=pop(t, 17.7, 0.3))


# ---------- adegan 5: menahan jawaban (close-up Aru) ----------
def inset(img, cx, cy, kind, m, a):
    if a <= 0: return
    R = 110
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sub = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sub).rectangle((0, 0, W, H), fill=(228, 239, 252) if kind == "L" else (255, 238, 218))
    # gambar benda kecil di sekitar (cx, cy)
    bx = LX if kind == "L" else RX
    tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    (tray if kind == "L" else board)(tmp, bx); ice(tmp, bx, m)
    crop = tmp.crop((bx - 200, SY - 250, bx + 200, TY + 150)).resize((220, 220), Image.LANCZOS)
    mask = Image.new("L", (W, H), 0); ImageDraw.Draw(mask).ellipse((cx - R, cy - R, cx + R, cy + R), fill=255)
    sub.alpha_composite(crop, (int(cx - 110), int(cy - 90)))
    L.paste(sub, (0, 0), mask)
    if a < 0.999:
        L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(L)
    ImageDraw.Draw(img).ellipse((cx - R, cy - R, cx + R, cy + R), outline=NAVY, width=7)
    small_note(img, "LOGAM" if kind == "L" else "KAYU", cx, cy + R + 4, 30, col=NAVY, tag="lbl inset", alpha=a)


def scene_wait(img, t):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, H), fill=(255, 246, 232))
    for j in range(14):                                   # garis tegang memusat
        aa = j * math.pi / 7 + t * 0.6
        d.line((W / 2 + 300 * math.cos(aa), 1060 + 300 * math.sin(aa), W / 2 + 1300 * math.cos(aa), 1060 + 1300 * math.sin(aa)),
               fill=(255, 232, 196), width=40)
    flip = int((t - 10.0) / 0.55) % 2 == 1                # menoleh kiri-kanan
    hgt = 1250
    im = aru_h(hgt, flip)
    shake = 3 * math.sin(t * 50) if t > 12.5 else 0
    img.alpha_composite(im, (int(W / 2 - im.width / 2 + shake), 660))
    clock(img, t, cy=376, big=True)
    put_text(img, TUNGGU, 590, t, 10.05, 76, tag="tunggu")
    a1 = max(win(t, 11.0, 11.9), win(t, 12.7, 13.6))
    inset(img, 250, 1230, "L", melt_L(t), a1)
    inset(img, 830, 1230, "R", melt_R(t), a1)
    if 10.0 <= t < 13.0:
        a = min(pop(t, 10.1, 0.3), clamp((13.0 - t) / 0.2))
        paste_c(img, text_block(FOLLOW, 40, on_card=True), W / 2, 1520, a, tag="ajakan follow")


# ---------- adegan 8: penutup ----------
def scene_end(img, t):
    table_scene(img, t, aru=False)
    labels(img, t)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(L).rectangle((0, 0, W, H), fill=(255, 250, 240, 175))
    img.alpha_composite(L)
    paste_c(img, text_block(LAST, 74, on_card=True), W / 2, 760 + 4 * math.sin(t * 4), pop(t, 18.5, 0.4), tag="pill akhir")
    paste_c(img, logo_w(240), W / 2, 1480, 0.9 + 0.1 * back((t - 18.6) / 0.3), 0, fade(t, 18.6, 0.3), tag="logo")


def frame(t):
    BOXES.clear()
    k = scene_of(t)
    img = Image.new("RGBA", (W, H), CREAM)
    if k == 4:
        scene_wait(img, t)
    elif k == 7:
        scene_end(img, t)
    else:
        scene_table(img, t)
    ts = t - SC[k]
    if k > 0 and ts < 0.25:
        s = 1.04 - 0.04 * eout(ts / 0.25)
        big = img.resize((int(W * s), int(H * s)), Image.BICUBIC)
        img = big.crop(((big.width - W) // 2, (big.height - H) // 2, (big.width - W) // 2 + W, (big.height - H) // 2 + H))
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
        print(f"{tag:18s} lebar maks {widest[tag]:6.0f}")
    if bad:
        for tag, v in bad.items(): print("PELANGGARAN", tag, len(v), v[:3])
        sys.exit(1)
    print("OK: teks/kartu <= 800 px, di dalam x 130..950 dan y 300..1632")


def events():
    ev = [{"t": T_DROP, "sfx": "tuk", "gain": 0.6}, {"t": T_DROP + 0.07, "sfx": "tuk", "gain": 0.5}]
    ev += [{"t": SC[k] - 0.12, "sfx": "whoosh", "gain": 0.28} for k in range(1, NS)]
    ev.append({"t": 1.5, "sfx": "pop", "gain": 0.3})
    tt = 1.75
    while tt < 10.0:                                     # tik-tik jam time-lapse
        ev.append({"t": round(tt, 3), "sfx": "tik", "gain": 0.22}); tt += 0.5
    ev.append({"t": 1.6, "sfx": "pop", "gain": 0.26})
    ev += [{"t": 3.65, "sfx": "beep", "gain": 0.3}, {"t": 3.95, "sfx": "pop", "gain": 0.26},
           {"t": 4.8, "sfx": "beep", "gain": 0.3}, {"t": 4.95, "sfx": "pop", "gain": 0.26}]
    ev.append({"t": 6.3, "sfx": "brr", "gain": 0.4})
    ev.append({"t": 7.85, "sfx": "pop", "gain": 0.24})
    ev.append({"t": 8.6, "sfx": "pop", "gain": 0.28})
    ev.append({"t": 10.1, "sfx": "klik", "gain": 0.3})
    ev.append({"t": 10.0, "sfx": "drumroll", "gain": 0.5})
    ev.append({"t": 14.0, "sfx": "ding", "gain": 0.45})
    ev.append({"t": 14.2, "sfx": "plik", "gain": 0.6})
    ev.append({"t": 14.4, "sfx": "pop", "gain": 0.26})
    ev.append({"t": 17.6, "sfx": "pop", "gain": 0.24})
    ev.append({"t": 18.5, "sfx": "pop", "gain": 0.28})
    json.dump(sorted(ev, key=lambda e: e["t"]), open("events.json", "w"), indent=1)
    print(len(ev), "events")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "events":
        events()
    elif cmd == "check":
        check()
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
