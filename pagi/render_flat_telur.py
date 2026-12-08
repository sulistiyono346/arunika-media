"""Renderer ARN-72 "Telur SEGAR: tenggelam atau mengapung?" -- REEL PENDEK VO PENDEK (eksperimen 2/4, PRB-73),
Flat 2D latar terang, VO Maliq Nganjuk 20,5 dtk. Acuan: render_flat_es.py (reel pendek 2 Des).
Satu adegan visual: dapur, dua gelas air, dua telur (kamera bergerak; A6 = potongan telur kanan).
Netral platform (PRB-75): teks penting di x 130..950 dan y 300..1632, tanpa UI aplikasi.
Waktu dari timing.json (align_telur.py, jeda VO nyata, tanpa Scribe). Jalankan dari pagi/build_telur:

  TOTAL=21.3 python3 ../render_flat_telur.py events      -> events.json (sfx untuk mix_telur.py)
  TOTAL=21.3 python3 ../render_flat_telur.py check       -> cek area aman
  TOTAL=21.3 python3 ../render_flat_telur.py stills 0,1.6,...
  TOTAL=21.3 python3 ../render_flat_telur.py video out.mp4 A B
"""
import json, math, os, sys, subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_gaya_frame0 import F, clamp, eio, NAVY, TEAL, YEL, WHITE, CREAM, GREY_T, RED, SAFE_X

W, H, FPS = 1080, 1920, 30
LEAD = 0.3
TOTAL = float(os.environ.get("TOTAL", "21.3"))
MEDIA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
INK = (60, 66, 92); GREEN = (46, 160, 110); SKIN = (254, 212, 176)
WATER = (150, 205, 240); SHELL = (236, 200, 156); SHELL_D = (196, 150, 104)
MAXW = 800; XMIN, XMAX = SAFE_X, 950          # 12% kanan = x > 950
YMIN, YMAX = 300, 1632                        # 15% bawah = y > 1632

TIM = json.load(open("timing.json"))
def cs(i): return TIM[i]["start"] + LEAD
def ce(i): return TIM[i]["end"] + LEAD

# adegan: A1 0 | close-up 1,5 | A2 cemplung | A3 tebak | A4 tahan | A5 jawaban | A6 kenapa
SC = [0.0, 1.5, cs(2) - 0.1, cs(4) - 0.1, cs(6) - 0.2, cs(11) - 0.05, cs(13) - 0.1, TOTAL]
NS = len(SC) - 1
T_ANS = SC[5]
T_DROP = cs(2) + 0.45          # telur dilepas ("…ke air")
T_PLUNG = T_DROP + 0.25
T_TG = cs(4) + 0.55            # kata "tenggelam"
T_MG = cs(5) + 0.25            # kata "mengapung"
T_3, T_2 = cs(9), cs(10)
T_END = TOTAL - 1.5            # pill penutup (<=1,5 dtk)
FOLLOW_T = (cs(6) + 0.1, cs(9) - 0.15)

TY = 1250                      # permukaan meja
LX, RX = 335, 750              # pusat gelas
GT, WS = 905, 965              # bibir gelas, permukaan air
GWT, GWB = 210, 182            # lebar gelas atas / bawah
EW, EH = 96, 124               # telur


def scene_of(t):
    for k in range(NS):
        if t < SC[k + 1]: return k
    return NS - 1


def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def ein(x): x = clamp(x); return x * x
def pop(t, t0, d=0.35): return 0.0 if t < t0 else back((t - t0) / d)
def fade(t, t0, d=0.2): return clamp((t - t0) / d)


BOXES = []
def track(tag, x0, x1, y0, y1): BOXES.append((tag, x0, x1, y0, y1))


def trim(im): return im.crop(im.getbbox())
ARU = trim(Image.open(MEDIA + "/maskot/aru-syal-bendera.png").convert("RGBA"))   # 629x984
LOGO = trim(Image.open(MEDIA + "/brand/arunika-logo.png").convert("RGBA"))
HAND_UP = (52, 369); SHOULDER_R = (447, 481)
ARU_H, ARU_TOP = 760, 650


@lru_cache(None)
def aru_h(h):
    r = h / ARU.height
    return ARU.resize((int(ARU.width * r), h), Image.LANCZOS)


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


# ---------- teks kaya: token "→" dan "✓" digambar (Poppins tidak punya glyph-nya) ----------
def tlen(f, s):
    if s in ("→", "✓"): return f.size * 1.05
    return f.getlength(s)


def draw_token(d, x, cy, s, f, col):
    sz = f.size
    if s == "→":
        y = cy + 2; x0, x1 = x + sz * 0.08, x + sz * 0.9
        d.line((x0, y, x1 - sz * 0.25, y), fill=col, width=max(4, int(sz * 0.12)))
        d.polygon([(x1, y), (x1 - sz * 0.32, y - sz * 0.22), (x1 - sz * 0.32, y + sz * 0.22)], fill=col)
    elif s == "✓":
        w_ = max(5, int(sz * 0.16))
        d.line([(x + sz * 0.12, cy + 2), (x + sz * 0.4, cy + sz * 0.3), (x + sz * 0.92, cy - sz * 0.32)],
               fill=GREEN, width=w_, joint="curve")


def rich_line(d, cx, cy, parts, f, base=NAVY, hl=YEL, hl_fg=NAVY, on_dark=False):
    widths = [tlen(f, s) for s, _ in parts]
    x = cx - sum(widths) / 2
    for (s, k), w_ in zip(parts, widths):
        col = hl_fg if k else (WHITE if on_dark else base)
        if k:
            d.rounded_rectangle((x - 8, cy - f.size * 0.62, x + w_ + 8, cy + f.size * 0.62), 14, fill=hl)
        if s in ("→", "✓"):
            draw_token(d, x, cy, s, f, col)
        else:
            d.text((x, cy + 2), s, font=f, fill=col, anchor="lm")
        x += w_
    return sum(widths)


@lru_cache(None)
def text_block(lines, size=66, on_card=False, stroke=False, col=NAVY, maxw=MAXW):
    f = F("pb", size)
    for ln in lines:
        while sum(tlen(f, s) for s, _ in ln) > (maxw - 64 if on_card else maxw - 26):
            size -= 2; f = F("pb", size)
    lh = int(size * 1.32)
    w = int(max(sum(tlen(f, s) for s, _ in ln) for ln in lines)) + (60 if on_card else 20)
    h = lh * len(lines) + (40 if on_card else 16)
    L = Image.new("RGBA", (w + 14, h + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if on_card:
        d.rounded_rectangle((8, 10, w + 8, h + 10), 36, fill=(20, 33, 91, 60))
        d.rounded_rectangle((0, 0, w, h), 36, fill=NAVY)
    for j, ln in enumerate(lines):
        cy = h / 2 + (j - (len(lines) - 1) / 2) * lh
        if stroke:
            x = w / 2 - sum(tlen(f, s) for s, _ in ln) / 2
            for s, k in ln:
                if s in ("→", "✓"):
                    draw_token(d, x, cy, s, f, YEL if k else col)
                else:
                    d.text((x, cy), s, font=f, fill=(YEL if k else col), anchor="lm", stroke_width=6, stroke_fill=NAVY)
                x += tlen(f, s)
        else:
            rich_line(d, w / 2, cy, list(ln), f, base=col, on_dark=on_card)
    L.info["nw"] = w; L.info["nh"] = h
    return L


def put_text(img, lines, cy, t, t0, size=66, tag="teks", **kw):
    paste_c(img, text_block(lines, size, **kw), W / 2, cy, pop(t, t0, 0.3), tag=tag)


@lru_cache(None)
def pill(text, fill=NAVY, fg=WHITE, size=50, padx=30):
    f = F("pb", size); w = int(f.getlength(text) + 2 * padx); h = size + 40
    im = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 10, w + 8, h + 10), h // 2, fill=(20, 33, 91, 55))
    d.rounded_rectangle((0, 0, w, h), h // 2, fill=fill, outline=NAVY, width=5)
    d.text((w / 2, h / 2 + 2), text, font=f, fill=fg, anchor="mm")
    im.info["nw"] = w; im.info["nh"] = h
    return im


@lru_cache(None)
def bubble(s, fg=NAVY, fill=WHITE, size=52):
    f = F("pb", size); w = int(f.getlength(s) + 50); h = size + 40
    L = Image.new("RGBA", (w + 12, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w, h), 26, fill=fill, outline=NAVY, width=5)
    d.polygon([(w / 2 - 14, h - 3), (w / 2 + 14, h - 3), (w / 2 + 4, h + 30)], fill=fill, outline=NAVY)
    d.line((w / 2 - 12, h - 3, w / 2 + 12, h - 3), fill=fill, width=6)
    d.text((w / 2, h / 2 + 2), s, font=f, fill=fg, anchor="mm")
    L.info["nw"] = w; L.info["nh"] = h + 30
    return L


@lru_cache(None)
def note_img(s, size=34, col=INK, fill=WHITE, maxw=760):
    f = fit("pb", size, s, maxw - 36)
    w = int(f.getlength(s) + 36); h = f.size + 26
    L = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w, h), h // 2, fill=fill, outline=NAVY, width=4)
    d.text((w / 2, h / 2 + 2), s, font=f, fill=col, anchor="mm")
    L.info["nw"] = w; L.info["nh"] = h
    return L


def small_note(img, s, cx, cy, size=34, col=INK, fill=WHITE, tag=None, alpha=1.0, scale=1.0):
    paste_c(img, note_img(s, size, col, fill), cx, cy, scale, 0, alpha, tag=tag)


def source(img, lines, y0=1548, a=1.0):
    if a <= 0: return
    L = Image.new("RGBA", (W, 40 * len(lines) + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for j, s in enumerate(lines):
        f = fit("pm", 28, s, MAXW)
        d.text((W / 2, 20 + j * 38), s, font=f, fill=INK if j == 0 else GREY_T, anchor="mm")
        lw = f.getlength(s); track("sumber", W / 2 - lw / 2, W / 2 + lw / 2, y0 + j * 38 - 18, y0 + j * 38 + 18)
    paste_c(img, L, W / 2, y0 + L.height / 2 - 20, 1, 0, a)


# ---------- telur ----------
def egg_pts(cx, cy, w, h, n=72):
    """telur tegak, ujung tumpul di ATAS (tempat kantong udara)."""
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        y = math.sin(a)                       # -1 atas .. 1 bawah
        x = math.cos(a) * (1 - 0.13 * y)      # atas lebih lebar (tumpul)
        pts.append((cx + x * w / 2, cy + y * h / 2))
    return pts


@lru_cache(None)
def egg_img(w=EW, h=EH):
    pad = 12
    im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    p = egg_pts(w / 2 + pad, h / 2 + pad, w, h)
    d.polygon(p, fill=SHELL)
    d.line(p + [p[0]], fill=NAVY, width=5)
    d.arc((pad + w * 0.18, pad + h * 0.12, pad + w * 0.62, pad + h * 0.55), 190, 260, fill=(255, 240, 220), width=7)
    for (dx, dy) in ((0.62, 0.55), (0.42, 0.72), (0.7, 0.32)):
        d.ellipse((pad + w * dx - 3, pad + h * dy - 3, pad + w * dx + 3, pad + h * dy + 3), fill=SHELL_D)
    return im


def egg_state(t, side):
    """(cx, cy, sudut derajat) telur kiri/kanan di dunia."""
    gx = LX if side == "L" else RX
    hold_y = 872
    if t < T_DROP:
        cx, cy, ang = gx, hold_y, 0.0
        if t >= 1.5:                                         # close-up: tangan ragu, telur bergoyang
            ph = 0 if side == "L" else 1.3
            cx += 7 * math.sin(t * 7 + ph); cy += 4 * math.sin(t * 9 + ph); ang = 9 * math.sin(t * 5 + ph)
        return cx, cy, ang
    if t < T_PLUNG:                                          # jatuh
        x = (t - T_DROP) / (T_PLUNG - T_DROP)
        return gx, hold_y + (WS + 10 - hold_y) * ein(x), 0.0
    mid = 1090
    if t < SC[3] + 0.15:                                     # turun ke tengah, melayang
        y = WS + 10 + (mid - WS - 10) * eout((t - T_PLUNG) / 0.7)
        return gx, y + 4 * math.sin((t - T_PLUNG) * 4), 3 * math.sin(t * 3)
    t0 = SC[3] + 0.15
    if side == "L":                                          # tenggelam & rebah di dasar
        x = eio((t - t0) / 1.0)
        y = mid + (TY - 12 - EW / 2 - mid) * x
        return gx, y, 90.0 * x
    x = eio((t - t0) / 1.7)                                   # kanan naik ke permukaan, ujung tumpul di atas
    y = mid + (WS - 4 - mid) * x
    return gx + 6 * x, y + 3 * math.sin(t * 2.5) * x, -18.0 * x


def draw_egg(img, cx, cy, ang, scale=1.0):
    paste_c(img, egg_img(), cx, cy, scale, ang)


# ---------- dunia (dapur, Aru, meja, gelas) ----------
@lru_cache(None)
def bg_kitchen():
    img = Image.new("RGBA", (W, H), CREAM); d = ImageDraw.Draw(img)
    for y in range(700, TY, 70):                              # ubin dinding samar
        d.line((0, y, W, y), fill=(246, 232, 212), width=3)
    for x in range(0, W, 90):
        d.line((x, 700, x, TY), fill=(246, 232, 212), width=3)
    # kulkas terbuka (kiri)
    d.rounded_rectangle((-20, 360, 300, TY + 5), 26, fill=(232, 240, 248), outline=NAVY, width=6)
    d.rounded_rectangle((18, 400, 262, TY - 30), 16, fill=(214, 236, 252), outline=NAVY, width=5)
    for y in (600, 800, 1000):
        d.line((18, y, 262, y), fill=(160, 196, 224), width=6)
    d.rounded_rectangle((40, 560, 240, 600), 10, fill=(250, 250, 250), outline=NAVY, width=4)      # rak telur
    for j in range(5):
        ex = 62 + j * 38
        d.ellipse((ex - 14, 536, ex + 14, 572), fill=SHELL, outline=NAVY, width=3)
    d.rounded_rectangle((50, 730, 120, 800), 10, fill=(126, 196, 150), outline=NAVY, width=4)       # sayur
    d.rounded_rectangle((150, 690, 220, 800), 10, fill=(250, 250, 250), outline=NAVY, width=4)      # susu
    d.rounded_rectangle((60, 900, 230, 1000), 12, fill=(255, 214, 120), outline=NAVY, width=4)
    for j in range(7):                                         # cahaya kulkas
        d.line((262, 420 + j * 40, 300 + j * 6, 430 + j * 40), fill=(236, 246, 255), width=4)
    # jendela kanan
    d.rounded_rectangle((840, 380, 1100, 640), 18, fill=(214, 238, 255), outline=NAVY, width=6)
    d.line((970, 380, 970, 640), fill=NAVY, width=5); d.line((840, 510, 1100, 510), fill=NAVY, width=5)
    return img


@lru_cache(None)
def counter_front():
    img = Image.new("RGBA", (W, H - TY + 3), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 40), fill=(246, 236, 220)); d.line((0, 3, W, 3), fill=NAVY, width=6)
    d.rectangle((0, 40, W, H), fill=(226, 212, 190)); d.line((0, 40, W, 40), fill=NAVY, width=5)
    for x in (360, 720):
        d.line((x, 40, x, H), fill=(206, 190, 166), width=5)
    return img


def glass_poly(gx):
    return [(gx - GWT / 2, GT), (gx + GWT / 2, GT), (gx + GWB / 2, TY), (gx - GWB / 2, TY)]


def x_at(gx, y):
    k = (y - GT) / (TY - GT)
    return (GWT + (GWB - GWT) * k) / 2


def glass_back(img, gx, glow=0.0):
    d = ImageDraw.Draw(img)
    if glow > 0:
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(L)
        for j, r in enumerate((190, 160, 135)):
            g.ellipse((gx - r, (GT + TY) / 2 - r * 1.25, gx + r, (GT + TY) / 2 + r * 1.25),
                      fill=(255, 220, 90, int((50 + 40 * j) * glow)))
        img.alpha_composite(L)
    p = glass_poly(gx)
    S = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(S).polygon([(x + 10, y + 8) for x, y in p], fill=(20, 33, 91, 35)); img.alpha_composite(S)
    d = ImageDraw.Draw(img)
    d.polygon(p, fill=(240, 248, 255))


def glass_front(img, gx):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    hw = x_at(gx, WS)
    d.polygon([(gx - hw, WS), (gx + hw, WS), (gx + GWB / 2, TY), (gx - GWB / 2, TY)], fill=WATER + (115,))
    d.ellipse((gx - hw, WS - 9, gx + hw, WS + 9), fill=(196, 228, 250, 200), outline=(90, 150, 205, 255), width=3)
    img.alpha_composite(L)
    d = ImageDraw.Draw(img)
    p = glass_poly(gx)
    d.line(p + [p[0]], fill=NAVY, width=6)
    d.line((gx - GWT / 2 + 22, GT + 30, gx - GWB / 2 + 24, TY - 40), fill=WHITE, width=8)
    d.rectangle((gx - GWB / 2 + 3, TY - 12, gx + GWB / 2 - 3, TY - 3), fill=(220, 232, 244))


def arm(img, p0, p1):
    d = ImageDraw.Draw(img)
    d.line((p0, p1), fill=NAVY, width=44); d.line((p0, p1), fill=SKIN, width=30)
    d.ellipse((p0[0] - 30, p0[1] - 30, p0[0] + 30, p0[1] + 30), fill=NAVY)


def hand(img, x, y):
    ImageDraw.Draw(img).ellipse((x - 26, y - 22, x + 26, y + 26), fill=SKIN, outline=NAVY, width=6)


def bubbles_in(img, gx, t, t0):
    if t < t0: return
    d = ImageDraw.Draw(img)
    for j in range(7):
        ph = (t - t0) * 1.3 - j * 0.12
        if ph < 0 or ph > 1: continue
        y = TY - 60 - ph * (TY - 60 - WS)
        x = gx + (j - 3) * 18 + 6 * math.sin(ph * 12 + j)
        r = 5 + (j % 3) * 3
        d.ellipse((x - r, y - r, x + r, y + r), outline=WHITE, width=3)


def splash(img, gx, t):
    if not (T_PLUNG <= t < T_PLUNG + 0.45): return
    d = ImageDraw.Draw(img); x = (t - T_PLUNG) / 0.45
    for j in range(6):
        a = math.pi * (0.15 + 0.7 * j / 5)
        r = 30 + 90 * x
        px, py = gx + r * math.cos(a) * (-1), WS - 120 * x + 160 * x * x - 10
        d.ellipse((px - 8, py - 8, px + 8, py + 8), fill=WATER, outline=(90, 150, 205), width=3)


def world(t):
    k = scene_of(t)
    img = bg_kitchen().copy()
    # Aru di balik meja
    im = aru_h(ARU_H); r = ARU_H / ARU.height
    x0 = W / 2 - im.width / 2; y0 = ARU_TOP + 6 * math.sin(2 * math.pi * 1.1 * t)
    img.alpha_composite(im, (int(x0), int(y0)))
    img.alpha_composite(counter_front(), (0, TY - 3))
    glow = eout((t - T_ANS) / 0.35) if k == 5 else 0.0
    for gx in (LX, RX):
        glass_back(img, gx, glow if gx == LX else 0.0)
    eL, eR = egg_state(t, "L"), egg_state(t, "R")
    holding = t < T_DROP
    if not holding:
        draw_egg(img, *eL); draw_egg(img, *eR)
    for gx in (LX, RX):
        bubbles_in(img, gx, t, T_PLUNG)
        glass_front(img, gx)
        splash(img, gx, t)
    if holding:
        hx, hy = x0 + HAND_UP[0] * r, y0 + HAND_UP[1] * r
        sh = (x0 + SHOULDER_R[0] * r, y0 + SHOULDER_R[1] * r)
        draw_egg(img, *eL)
        hand(img, eL[0], eL[1] + 52)
        arm(img, sh, (eR[0], eR[1] + 52))
        draw_egg(img, *eR)
        hand(img, eR[0], eR[1] + 52)
    if k == 5:                                                # centang hijau di atas gelas kiri
        s = pop(t, T_ANS + 0.1, 0.35)
        if s > 0:
            L = Image.new("RGBA", (130, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
            d.ellipse((5, 5, 125, 125), fill=GREEN, outline=NAVY, width=6)
            d.line([(34, 66), (56, 90), (98, 40)], fill=WHITE, width=14, joint="curve")
            paste_c(img, L, LX, 830, s)
    return img


# ---------- kamera ----------
CAM_A4 = None
def cam(t):
    k = scene_of(t)
    if k == 0: return 1.0, 540, 960
    if k == 1:
        x = (t - 1.5) / (SC[2] - 1.5)
        return 1.45 + 0.08 * x, 540, 990
    if k in (2, 3):
        return 1.18 + 0.04 * (t - SC[2]) / (SC[4] - SC[2]), 540, 1010
    if k == 4:
        keys = [(SC[4], (1.7, LX, 1070)), (cs(7) - 0.1, (1.7, RX, 1050)), (cs(8) - 0.1, (1.55, 540, 860)),
                (T_3 - 0.1, (1.7, LX, 1070)), (T_2 - 0.1, (1.7, RX, 1050))]
        cur = keys[0][1]; prev = cur
        for i, (ts, v) in enumerate(keys):
            if t >= ts: prev, cur, t0 = (keys[i - 1][1] if i else v), v, ts
        x = eio((t - t0) / 0.3)
        return tuple(p + (c - p) * x for p, c in zip(prev, cur))
    if k == 5:
        x = eout((t - SC[5]) / 0.4)
        return 1.0 + 0.12 * x, 540 - 40 * x, 1000
    return 1.0, 540, 960


def apply_cam(img, z, cx, cy):
    if abs(z - 1) < 1e-3: return img
    cw, ch = W / z, H / z
    x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


def to_screen(x, y, z, cx, cy):
    cw, ch = W / z, H / z
    x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
    return (x - x0) * z, (y - y0) * z


# ---------- A6: potongan telur kanan ----------
def scene_cut(t):
    img = Image.new("RGBA", (W, H), CREAM); d = ImageDraw.Draw(img)
    t0 = SC[6]
    d.rectangle((0, TY, W, H), fill=(226, 212, 190)); d.line((0, TY, W, TY), fill=NAVY, width=6)
    gx, gt, ws, gw = 540, 760, 880, 440
    poly = [(gx - gw / 2, gt), (gx + gw / 2, gt), (gx + gw / 2 - 30, TY), (gx - gw / 2 + 30, TY)]
    S = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(S).polygon([(x + 12, y + 10) for x, y in poly], fill=(20, 33, 91, 35)); img.alpha_composite(S)
    d = ImageDraw.Draw(img)
    d.polygon(poly, fill=(240, 248, 255))
    rise = eio((t - t0) / 2.2)
    ew, eh = 250, 330
    ecx, ecy = gx, 1075 - 120 * rise
    air = 34 + 96 * eio((t - t0 - 0.2) / 1.8)
    # telur potongan (gambar terpisah lalu diputar sedikit)
    pad = 30
    E = Image.new("RGBA", (ew + 2 * pad, eh + 2 * pad), (0, 0, 0, 0)); g = ImageDraw.Draw(E)
    p = egg_pts(ew / 2 + pad, eh / 2 + pad, ew, eh)
    g.polygon(p, fill=(252, 250, 240))
    mask = Image.new("L", E.size, 0); ImageDraw.Draw(mask).polygon(p, fill=255)
    A = Image.new("RGBA", E.size, (0, 0, 0, 0)); ga = ImageDraw.Draw(A)
    ga.rectangle((0, 0, E.width, pad + air), fill=(206, 226, 246))
    E.paste(A, (0, 0), Image.composite(mask, Image.new("L", E.size, 0), A.getchannel("A")))
    g = ImageDraw.Draw(E)
    yy = pad + air; L_ = 0
    xs = [x for x, y in p if abs(y - yy) < 6]
    if xs:
        xa, xb = min(xs), max(xs); x = xa
        while x < xb:
            g.line((x, yy, min(x + 14, xb), yy), fill=(90, 130, 190), width=4); x += 24
    g.ellipse((ew / 2 + pad - 62, eh * 0.56 + pad - 58, ew / 2 + pad + 62, eh * 0.56 + pad + 58),
              fill=(255, 196, 40), outline=(226, 150, 20), width=4)
    g.line(p + [p[0]], fill=SHELL, width=14)
    g.line(p + [p[0]], fill=NAVY, width=5)
    paste_c(img, E, ecx, ecy, 1.0, -6)
    # uap air keluar lewat cangkang
    V = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dv = ImageDraw.Draw(V)
    for j in range(9):
        a = -math.pi * 0.15 - j * (math.pi * 0.7 / 8) - math.pi * 0.0
        ph = ((t - t0) * 0.9 + j * 0.37) % 1.0
        rx, ry = ew / 2 * (1.0 + 0.5 * ph), eh / 2 * (1.0 + 0.4 * ph)
        a2 = a if j % 2 else a + math.pi * 1.0
        px, py = ecx + rx * math.cos(a2), ecy + ry * math.sin(a2) * 0.9
        rr = 9 * (1 - ph) + 3
        dv.ellipse((px - rr, py - rr, px + rr, py + rr), fill=(90, 160, 225, int(255 * (1 - ph))))
    img.alpha_composite(V)
    # air di gelas
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gl = ImageDraw.Draw(L)
    gl.polygon([(gx - gw / 2 + 30 * (ws - gt) / (TY - gt), ws), (gx + gw / 2 - 30 * (ws - gt) / (TY - gt), ws),
                (gx + gw / 2 - 30, TY), (gx - gw / 2 + 30, TY)], fill=WATER + (95,))
    img.alpha_composite(L)
    d = ImageDraw.Draw(img)
    d.line(poly + [poly[0]], fill=NAVY, width=7)
    d.line((gx - gw / 2 + 30, gt + 40, gx - gw / 2 + 52, TY - 50), fill=WHITE, width=10)
    # label kantong udara
    top_y = ecy - eh / 2 + air / 2 + 6
    a = fade(t, t0 + 0.5, 0.25)
    if a > 0:
        d.line((ecx + 40, top_y, 760, 745), fill=NAVY, width=5)
        d.ellipse((ecx + 32, top_y - 8, ecx + 48, top_y + 8), fill=NAVY)
        small_note(img, "kantong udara", 780, 735, 32, col=NAVY, fill=YEL, tag="lbl kantong", alpha=a)
    return img


# ---------- teks ----------
TITLE = ((("Telur ", False), ("SEGAR:", True)), (("tenggelam atau mengapung?", False),))
TEBAK = ((("Tebak dulu!", False),),)
ANS = ((("TENGGELAM", True), (" = ", False), ("SEGAR", True), (" ", False), ("✓", False)),)
WHY = ((("Air menguap lewat cangkang", False),), (("→", False), (" kantong udara ", False), ("MEMBESAR", True)))
LAST = ((("Telurmu tadi:", False),), (("TENGGELAM", True), (" atau ", False), ("MENGAPUNG?", True)),
        (("Tulis di kolom komentar", False),))


@lru_cache(None)
def share_card():
    f = F("pb", 40); s = "Kirim ke yang suka nyetok telur"
    e = emoji_img("📤", 50)
    w = int(f.getlength(s) + e.width + 80); h = 96
    L = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((10, 12, w + 10, h + 12), 30, fill=(20, 33, 91, 45))
    d.rounded_rectangle((0, 0, w, h), 30, fill=NAVY)
    d.text((34, h / 2 + 2), s, font=f, fill=YEL, anchor="lm")
    L.alpha_composite(e, (int(34 + f.getlength(s) + 14), int(h / 2 - e.height / 2)))
    L.info["nw"] = w; L.info["nh"] = h
    return L


@lru_cache(None)
def count_img(n):
    L = Image.new("RGBA", (260, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.ellipse((10, 14, 250, 254), fill=(20, 33, 91, 60))
    d.ellipse((4, 4, 244, 244), fill=NAVY, outline=WHITE, width=8)
    d.text((124, 132), str(n), font=F("pb", 150), fill=YEL, anchor="mm")
    L.info["nw"] = 248; L.info["nh"] = 248
    return L


@lru_cache(None)
def sub_img(text, keys):
    f = F("pb", 52)
    words = text.split(" ")
    parts = []
    for j, w_ in enumerate(words):
        parts.append((w_ + ("" if j == len(words) - 1 else " "), w_ in keys))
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
    paste_c(img, sub_img(c["text"], tuple(c["keys"])), W / 2, 1450, s, tag="subtitle")


def label_on_glass(img, s, gx, t0, t, camv):
    if t < t0: return
    z, cx, cy = camv
    sx, _ = to_screen(gx, GT, z, cx, cy)
    im = pill(s, YEL, NAVY, 46)
    w = im.info["nw"]
    sx = min(max(sx, XMIN + w / 2 + 4), XMAX - w / 2 - 4)
    paste_c(img, im, sx, 800, pop(t, t0, 0.3), tag="label " + s)


def overlays(img, t, camv):
    k = scene_of(t)
    if k <= 1:
        paste_c(img, text_block(TITLE, 84, on_card=True), W / 2, 470 + 2 * math.sin(t * 6), 1.0, tag="judul")
        if k == 0 and t >= 0.35:
            paste_c(img, bubble("?", size=60), 830, 660 + 4 * math.sin(t * 8), pop(t, 0.35, 0.3), tag="tanya")
    if k in (2, 3):
        if t >= T_PLUNG and t < T_PLUNG + 0.9:
            a = pop(t, T_PLUNG, 0.25)
            for gx, dx in ((LX, -40), (RX, 40)):
                sx, sy = to_screen(gx, GT, *camv)
                sx = min(max(sx + dx, XMIN + 90), XMAX - 90)
                paste_c(img, bubble("plung!", fg=(40, 120, 200), size=44), sx, 720, a, tag="plung")
        if t >= cs(3):
            put_text(img, TEBAK, 470, t, cs(3), 64, on_card=True, tag="pill tebak")
    if k == 3:
        label_on_glass(img, "TENGGELAM", LX, T_TG, t, camv)
        label_on_glass(img, "MENGAPUNG", RX, T_MG, t, camv)
    if k == 4:
        a0, a1 = FOLLOW_T
        if a0 <= t < a1:
            a = min(pop(t, a0, 0.3), clamp((a1 - t) / 0.2))
            small_note(img, "Follow Arunika buat tes dapur berikutnya", W / 2, 1330, 34, col=NAVY, tag="ajakan follow",
                       scale=max(a, 0.01) if a < 1 else 1.0)
        for n, ts, te in ((3, T_3, T_2 - 0.05), (2, T_2, SC[5])):
            if ts <= t < te:
                s = 1.0 + 0.12 * math.exp(-(t - ts) * 5) * math.cos((t - ts) * 18)
                paste_c(img, count_img(n), W / 2, 560, pop(t, ts, 0.25) * s if t - ts < 0.25 else s, tag=f"hitung {n}")
    if k == 5:
        paste_c(img, text_block(ANS, 90, on_card=True), W / 2, 520, pop(t, T_ANS, 0.35), tag="jawaban")
        if t >= T_ANS + 0.45:
            paste_c(img, share_card(), W / 2, 1320, pop(t, T_ANS + 0.45, 0.35), tag="kartu kirim")
        source(img, ["USU Extension, 12 Nov 2026", "UNL Extension (info USDA FSIS)"], a=fade(t, T_ANS + 0.1))
    if k == 6:
        if t < T_END:
            put_text(img, WHY, 545, t, SC[6] + 0.25, 58, tag="teks kenapa")
        else:
            paste_c(img, logo_w(200), W / 2, 352, 1.0, 0, fade(t, T_END, 0.2), tag="logo")
            put_text(img, LAST, 540, t, T_END, 58, on_card=True, tag="pill penutup")
        if t >= cs(14):
            small_note(img, "Mengapung ≠ pasti busuk: pecahkan, cium dulu", W / 2, 1330, 34, col=NAVY, fill=WHITE,
                       tag="catatan busuk", scale=pop(t, cs(14), 0.3) if t - cs(14) < 0.35 else 1.0)
        source(img, ["UW–Madison Extension · USU Extension"], a=fade(t, SC[6] + 0.2))
    subtitle(img, t)


def frame(t):
    BOXES.clear()
    k = scene_of(t)
    if k == 6:
        img = scene_cut(t); camv = (1.0, 540, 960)
    else:
        camv = cam(t)
        img = apply_cam(world(t), *camv)
    ts = t - SC[k]
    if k in (1, 4, 6) and ts < 0.25:                         # potongan: sedikit zoom-out cepat
        s = 1.04 - 0.04 * eout(ts / 0.25)
        img = img.resize((W, H), Image.BICUBIC, box=((W - W / s) / 2, (H - H / s) / 2, (W + W / s) / 2, (H + H / s) / 2))
    overlays(img, t, camv)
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
    ev = [{"t": 1.5, "sfx": "whoosh", "gain": 0.28}, {"t": SC[4] - 0.1, "sfx": "whoosh", "gain": 0.26},
          {"t": SC[6] - 0.12, "sfx": "whoosh", "gain": 0.28}]
    ev.append({"t": 0.35, "sfx": "pop", "gain": 0.22})
    ev += [{"t": T_PLUNG, "sfx": "plung", "gain": 0.7}, {"t": T_PLUNG + 0.06, "sfx": "plung", "gain": 0.55}]
    ev.append({"t": cs(3), "sfx": "pop", "gain": 0.26})
    ev += [{"t": T_TG, "sfx": "pop", "gain": 0.26}, {"t": T_MG, "sfx": "pop", "gain": 0.26}]
    ev.append({"t": FOLLOW_T[0], "sfx": "pop", "gain": 0.2})
    ev.append({"t": cs(8) - 0.1, "sfx": "drumroll", "gain": 0.45, "dur": round(T_ANS - cs(8) + 0.1, 2)})
    ev += [{"t": T_3, "sfx": "beep", "gain": 0.28}, {"t": T_2, "sfx": "beep", "gain": 0.28}]
    ev.append({"t": T_ANS, "sfx": "ding", "gain": 0.45})
    ev.append({"t": T_ANS + 0.45, "sfx": "pop", "gain": 0.24})
    ev.append({"t": cs(14), "sfx": "pop", "gain": 0.22})
    ev.append({"t": T_END, "sfx": "pop", "gain": 0.26})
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
