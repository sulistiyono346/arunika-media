"""Renderer ARN-67 "Kok kabel charger selalu putus di ujungnya?" -- Flat 2D latar terang (PRB-31),
VO Maliq Nganjuk 65,9 dtk (bicara 65,57). Helper (kartu, pill, bubble, Si Bocor, subtitle 1 baris, cek area aman)
disalin dari render_flat_tip.py.
- frame 0 (PRB-29/34/36/46): close-up tangan menarik kabel dari colokan, leher kabel diselotip 3 lapis, Aru kaget;
  dtk ~1,5 zoom ke leher; counter "GANTI KABEL 0->2-3x/tahun" berhenti dtk 2,0 + sumber kecil di bawah angka.
  Judul = pill kecil "Ganti kabel MULU?". Tanpa label seri/logo/progress bar dtk 0-3.
- 12 adegan, kartu layak simpan "3 kebiasaan" mulai dtk 23,4 (PRB-62/65), follow dtk 11-15, ajakan kirim di A7.
Pemakaian (dari folder kerja pagi/build_kabel, setelah align_kabel.py -> timing.json):
  TOTAL=66.5 python3 ../render_flat_kabel.py events | check | scenes | stills 0,2,... | video out.mp4 A B
"""
import json, math, os, sys, subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageChops

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_gaya_frame0 import (F, clamp, eio, rp, NAVY, TEAL, YEL, WHITE, GREY_T, RED, SAFE_X)

W, H, FPS = 1080, 1920, 30
LEAD = 0.3
TOTAL = float(os.environ.get("TOTAL", "66.5"))
MEDIA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
GREEN = (46, 160, 110); INK = (60, 66, 92); LIGHT = (232, 238, 246)
BODY = (224, 82, 63); BODY_D = (176, 56, 44)
MAXW, XMIN, XMAX = 800, 130, 950   # PRB-41

TIM = json.load(open("timing.json"))
def cs(i): return TIM[i]["start"] + LEAD
def ce(i): return TIM[i]["end"] + LEAD




# ---------- easing ----------
def back(x):
    x = clamp(x); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def pop(t, t0, d=0.35): return 0.0 if t < t0 else back((t - t0) / d)


# ---------- pelacak area aman (PRB-41) ----------
BOXES = []   # (tag, lebar nominal, x0, x1) untuk frame yang sedang digambar
def track(tag, nw, x0, x1):
    BOXES.append((tag, nw, x0, x1))


# ---------- aset ----------
def trim(im): return im.crop(im.getbbox())
ARU = trim(Image.open(MEDIA + "/maskot/aru-syal-bendera.png").convert("RGBA"))
LOGO = trim(Image.open(MEDIA + "/brand/arunika-logo.png").convert("RGBA"))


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
    nw = im.info.get("nw", im.width)       # lebar nominal elemen (tanpa bayangan)
    if tag:
        s = min(scale, 1.0)
        track(tag, nw, cx - nw * s / 2, cx + nw * s / 2)
    if abs(scale - 1) > 1e-3:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if abs(angle) > 0.05:
        im = im.rotate(angle, Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    dst.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def draw_aru(layer, cx, bottom, h, t, angle_amp=2.0):
    im = aru_h(h)
    b = 7 * math.sin(2 * math.pi * 1.1 * t)
    ang = angle_amp * math.sin(2 * math.pi * 0.7 * t)
    paste_c(layer, im, cx, bottom - h / 2 + b, 1.0, ang, tag="aru")


def text_c(d, xy, s, font, fill, anchor="mm", **kw):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, **kw)


def fit(name, size, s, maxw):
    f = F(name, size)
    while f.getlength(s) > maxw and size > 14:
        size -= 2; f = F(name, size)
    return f


def card(w, h, fill=WHITE, r=30, outline=NAVY, ow=5):
    assert w <= MAXW, ("kartu", w)
    im = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 12, w + 10, h + 12), r, fill=(20, 33, 91, 45))
    d.rounded_rectangle((0, 0, w, h), r, fill=fill, outline=outline, width=ow)
    im.info["nw"] = w
    return im, d


def head_card(w, h, title, col=TEAL, size=40, fill=WHITE):
    L, cd = card(w, h, fill=fill)
    cd.rounded_rectangle((0, 0, w, 96), 30, fill=col); cd.rectangle((0, 50, w, 96), fill=col)
    cd.rounded_rectangle((0, 0, w, h), 30, outline=NAVY, width=5)
    text_c(cd, (w / 2, 50), title, fit("pb", size, title, w - 60), WHITE if col != YEL else NAVY)
    return L, cd


def pill(text, fill=NAVY, fg=WHITE, size=50, padx=36, h=None, outline=NAVY):
    f = F("pb", size); w = int(f.getlength(text) + 2 * padx); h = h or size + 46
    assert w <= MAXW, ("pill", text, w)
    im = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 10, w + 8, h + 10), h // 2, fill=(20, 33, 91, 55))
    d.rounded_rectangle((0, 0, w, h), h // 2, fill=fill, outline=outline, width=5)
    text_c(d, (w / 2, h / 2 + 2), text, f, fg)
    im.info["nw"] = w
    return im


def coin(r=26):
    im = Image.new("RGBA", (2 * r + 6, 2 * r + 6), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((3, 3, 2 * r + 3, 2 * r + 3), fill=(255, 194, 60), outline=(217, 154, 31), width=4)
    text_c(d, (r + 3, r + 3), "Rp", F("pb", int(r * 0.75)), (154, 106, 16))
    return im


@lru_cache(None)
def bocor_img():
    """Si Bocor menarik karung "Rp" bolong (lubang di bawah karung)."""
    im = Image.new("RGBA", (300, 270), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(60, 200), (30, 185), (12, 150), (22, 125)], fill=(244, 163, 184), width=7, joint="curve")
    d.line([(170, 150), (205, 120)], fill=(150, 110, 60), width=6)              # tali tarik
    d.polygon([(150, 70), (255, 88), (246, 238), (142, 228)], fill=(201, 162, 107), outline=NAVY)
    d.line([(150, 70), (255, 88), (246, 238), (142, 228), (150, 70)], fill=NAVY, width=5)
    text_c(d, (200, 150), "Rp", F("pb", 46), (122, 90, 46))
    d.ellipse((210, 206, 236, 226), fill=NAVY)                                  # bolong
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
    return im
BOCOR_HOLE = (223, 216)   # titik lubang karung (koordinat bocor_img)


def arrow(d, x0, y0, x1, y1, col, w=16, head=34):
    ang = math.atan2(y1 - y0, x1 - x0)
    L = math.hypot(x1 - x0, y1 - y0)
    if L < 2: return
    hx, hy = x1 - head * math.cos(ang), y1 - head * math.sin(ang)
    d.line([(x0, y0), (hx, hy)], fill=col, width=w)
    p = [(x1, y1), (hx + head * 0.6 * math.sin(ang), hy - head * 0.6 * math.cos(ang)),
         (hx - head * 0.6 * math.sin(ang), hy + head * 0.6 * math.cos(ang))]
    d.polygon(p, fill=col)


def dashed(d, pts, col, w=6, on=16, off=12, phase=0.0):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); u = -phase % (on + off)
        while u < L:
            a, b = max(0, u), min(L, u + on)
            if b > a:
                d.line([(x0 + (x1 - x0) * a / L, y0 + (y1 - y0) * a / L),
                        (x0 + (x1 - x0) * b / L, y0 + (y1 - y0) * b / L)], fill=col, width=w)
            u += on + off


def icon_check(d, cx, cy, s=1.0, col=GREEN):
    d.ellipse((cx - 40 * s, cy - 40 * s, cx + 40 * s, cy + 40 * s), fill=col)
    d.line([(cx - 18 * s, cy), (cx - 4 * s, cy + 15 * s), (cx + 20 * s, cy - 14 * s)], fill=WHITE, width=int(10 * s),
           joint="curve")


def bubble(text, col=NAVY, fg=YEL, size=44, tail="left"):
    f = F("pb", size); w = int(f.getlength(text) + 70)
    assert w <= MAXW, ("bubble", text, w)
    B = Image.new("RGBA", (w, 150), (0, 0, 0, 0)); bd = ImageDraw.Draw(B)
    bd.rounded_rectangle((0, 0, w, 110), 28, fill=col)
    if tail == "left":
        bd.polygon([(50, 105), (100, 105), (30, 148)], fill=col)
    else:
        bd.polygon([(w - 100, 105), (w - 50, 105), (w - 30, 148)], fill=col)
    text_c(bd, (w / 2, 55), text, f, fg)
    return B


def stamp(text, col=RED, size=70):
    f = F("pb", size); w = int(f.getlength(text) + 80)
    assert w <= MAXW, ("stamp", text, w)
    S = Image.new("RGBA", (w, size + 70), (0, 0, 0, 0)); sd = ImageDraw.Draw(S)
    sd.rounded_rectangle((6, 6, w - 6, size + 64), 18, outline=col, width=10)
    text_c(sd, (w / 2, (size + 70) / 2), text, f, col)
    return S


# ---------- latar ----------
@lru_cache(None)
def base_bg():
    img = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(img)
    top, bot = (238, 241, 246), (246, 242, 236)
    for y in range(H):
        u = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[j] + (bot[j] - top[j]) * u) for j in range(3)))
    return img


FLOOR0 = 1440
@lru_cache(None)
def bg_scene0():
    img = base_bg().copy(); d = ImageDraw.Draw(img)
    d.ellipse((140, 620, 940, 1420), fill=(252, 236, 196))
    for k in range(10):
        a = k * math.pi / 5; r0, r1 = 420, 470
        d.line([(540 + r0 * math.cos(a), 1020 + r0 * math.sin(a)), (540 + r1 * math.cos(a), 1020 + r1 * math.sin(a))],
               fill=(250, 214, 120), width=10)
    d.rectangle((0, FLOOR0, W, H), fill=(218, 223, 232)); d.line([(0, FLOOR0), (W, FLOOR0)], fill=NAVY, width=5)
    return img


@lru_cache(None)
def bg_rest():
    img = base_bg().copy(); d = ImageDraw.Draw(img)
    d.ellipse((90, 480, 990, 1380), fill=(250, 240, 214))
    d.rectangle((0, 1490, W, H), fill=(224, 228, 236))
    return img



# ---------- subtitle 1 baris (PRB-37), lebar <= W-300 (PRB-41) ----------
SUB_MAX = W - 300
def sub_chunk(t):
    for i, c in enumerate(TIM):
        s = 0.0 if i == 0 else cs(i)
        nxt = cs(i + 1) if i + 1 < len(TIM) else TOTAL
        e = min(nxt, ce(i) + 0.45)
        if s <= t < e:
            return i
    return None


@lru_cache(None)
def sub_layer(i, part=0):
    c = TIM[i]; words = c["text"].split("|")[part].split()
    size = 66
    while True:
        f = F("pb", size); padx = 24; gap = 14
        ws = [f.getlength(w) + 2 * padx for w in words]
        tot = sum(ws) + gap * (len(ws) - 1)
        if tot <= SUB_MAX or size <= 40: break
        size -= 2
    assert tot <= SUB_MAX, (c["text"], tot)
    hh = size + 30
    L = Image.new("RGBA", (int(tot) + 12, hh + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x = 0
    for w, ww in zip(words, ws):
        key = w in c["keys"]
        d.rounded_rectangle((x + 7, 8, x + ww + 7, hh + 8), 14, fill=(0, 0, 0, 40))
        d.rounded_rectangle((x, 0, x + ww, hh), 14, fill=YEL if key else NAVY)
        d.text((x + ww / 2, hh / 2 + 2), w, font=f, fill=NAVY if key else WHITE, anchor="mm")
        x += ww + gap
    L.info["nw"] = int(tot)
    return L


def draw_sub(img, t):
    i = sub_chunk(t)
    if i is None: return
    s0 = 0.0 if i == 0 else cs(i)
    part = 0
    parts = TIM[i]["text"].split("|")
    if len(parts) > 1:
        mid = cs(i) + (ce(i) - cs(i)) * len(parts[0]) / (len(parts[0]) + len(parts[1]))
        if t >= mid:
            part, s0 = 1, mid
    sc = 0.85 + 0.15 * back((t - s0) / 0.22) if i != 0 else 1.0
    paste_c(img, sub_layer(i, part), W / 2, 1600, sc, tag="subtitle")


# ---------- ikon & tokoh adegan ----------
EMOJI_F = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


@lru_cache(None)
def emoji_img(ch, h):
    from PIL import ImageFont
    f = ImageFont.truetype(EMOJI_F, 109)
    im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    im = trim(im); r = h / im.height
    return im.resize((max(1, int(im.width * r)), h), Image.LANCZOS)


def pill_emoji(text, ch, fill=NAVY, fg=WHITE, size=46, padx=34):
    f = F("pb", size); e = emoji_img(ch, int(size * 1.05)); h = size + 46
    w = int(f.getlength(text) + 2 * padx + e.width + 14)
    assert w <= MAXW, ("pill", text, w)
    im = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 10, w + 8, h + 10), h // 2, fill=(20, 33, 91, 55))
    d.rounded_rectangle((0, 0, w, h), h // 2, fill=fill, outline=NAVY, width=5)
    d.text((padx, h / 2 + 2), text, font=f, fill=fg, anchor="lm")
    im.alpha_composite(e, (int(padx + f.getlength(text) + 14), int(h / 2 - e.height / 2)))
    im.info["nw"] = w
    return im


def scaled(im, w):
    r = w / im.width
    return im.resize((w, max(1, int(im.height * r))), Image.LANCZOS)


@lru_cache(None)
def dia_img(h):
    """'dia' = teman yang pinjam uang: rambut jambul, kacamata hitam, jaket merah, senyum puas."""
    im = Image.new("RGBA", (320, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    SK = (240, 196, 160)
    for x in (112, 168):                                                         # kaki
        d.rounded_rectangle((x, 400, x + 42, 520), 16, fill=(70, 74, 96), outline=NAVY, width=6)
        d.ellipse((x - 14, 500, x + 56, 540), fill=WHITE, outline=NAVY, width=6)
    d.line([(96, 270), (46, 360)], fill=NAVY, width=34); d.line([(96, 270), (46, 360)], fill=RED, width=22)
    d.line([(226, 270), (276, 200)], fill=NAVY, width=34); d.line([(226, 270), (276, 200)], fill=RED, width=22)
    d.ellipse((30, 344, 66, 380), fill=SK, outline=NAVY, width=5); d.ellipse((260, 172, 296, 208), fill=SK, outline=NAVY, width=5)
    d.rounded_rectangle((86, 240, 236, 420), 40, fill=RED, outline=NAVY, width=6)  # jaket
    d.polygon([(140, 244), (182, 244), (161, 300)], fill=WHITE)
    d.line([(161, 300), (161, 410)], fill=NAVY, width=5)
    d.ellipse((76, 60, 246, 240), fill=SK, outline=NAVY, width=6)                # kepala
    d.polygon([(76, 130), (88, 52), (130, 30), (150, 50), (190, 18), (210, 50), (250, 60), (246, 130),
               (226, 96), (100, 96)], fill=(40, 36, 52), outline=NAVY)          # rambut jambul
    d.rounded_rectangle((96, 128, 156, 168), 14, fill=(30, 30, 40)); d.rounded_rectangle((166, 128, 226, 168), 14, fill=(30, 30, 40))
    d.line([(156, 142), (166, 142)], fill=(30, 30, 40), width=6)
    d.line([(108, 138), (128, 138)], fill=(120, 120, 140), width=4)
    d.arc((126, 168, 206, 214), 10, 150, fill=NAVY, width=6)                     # senyum puas
    im = trim(im); r = h / im.height
    out = im.resize((int(im.width * r), h), Image.LANCZOS)
    return out


@lru_cache(None)
def wallet_img(w):
    im = Image.new("RGBA", (220, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 20, 214, 144), 22, fill=(120, 84, 52), outline=NAVY, width=6)
    d.rounded_rectangle((120, 58, 214, 106), 16, fill=(150, 108, 70), outline=NAVY, width=5)
    d.ellipse((176, 72, 194, 90), fill=YEL)
    d.rectangle((30, 6, 110, 30), fill=(88, 160, 110))                            # uang menyembul
    return scaled(im, w)


def card_text(d, xy, s, size, maxw, col=NAVY, name="pb", anchor="mm"):
    d.text(xy, s, font=fit(name, size, s, maxw), fill=col, anchor=anchor)





def big_card_counter(title, sub, value, col, done, extra=None, w=800, h=470):
    T, td = card(w, h, fill=WHITE, outline=col, ow=8)
    text_c(td, (w / 2, 64), title, fit("pb", 50, title, w - 60), col)
    if sub: text_c(td, (w / 2, 120), sub, fit("pm", 36, sub, w - 60), GREY_T)
    td.rounded_rectangle((40, 160, w - 40, 350), 30, fill=col)
    text_c(td, (w / 2, 256), value, fit("pb", 120, value, w - 120), WHITE)
    if done and extra:
        text_c(td, (w / 2, 410), extra, fit("pb", 46, extra, w - 60), NAVY)
    return T


def bon_img(w, h):
    """kertas struk bergerigi bawah; dikembalikan (im, draw)."""
    assert w <= MAXW, ("bon", w)
    im = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(0, 0), (w, 0), (w, h)]
    n = 14
    for k in range(n, -1, -1):
        pts.append((w * k / n, h - (18 if k % 2 else 0)))
    sh = [(x + 10, y + 12) for x, y in pts]
    d.polygon(sh, fill=(20, 33, 91, 45))
    d.polygon(pts, fill=(255, 253, 246))
    d.line(pts + [pts[0]], fill=NAVY, width=5)
    im.info["nw"] = w
    return im, d




# =====================================================================
# ---------- ARN-67 per reel ----------
# =====================================================================
def sg(si): return next(c["start"] for c in TIM if c["seg"] == si) + LEAD     # awal segmen VO (dtk video)
def sge(si): return [c["end"] for c in TIM if c["seg"] == si][-1] + LEAD


SCENE_SEG = [0, 4, 7, 11, 13, 16, 18, 21, 24, 29, 31, 35]
SC = [0.0] + [sg(i) - 0.25 for i in SCENE_SEG[1:]] + [TOTAL]
NS = len(SCENE_SEG)
FOLLOW = (11.0, 15.0)                   # PRB-4: ajakan follow teks kecil dtk 11-15 (naskah A3)
PB_START = 3.5                          # progress bar baru setelah dtk 3
HEADER_T = 3.0                          # pill kategori + logo baru setelah dtk 3 (PRB-34)
CT0, CT1 = 0.9, 2.0                     # counter ganti kabel 0 -> 3 lalu "2-3x/tahun" berhenti dtk 2,0
BL = (52, 120, 206)
HEADC = (34, 52, 118); HEADC_L = (78, 104, 178)
CAB = (247, 248, 252); CAB_GREY = (176, 180, 194)
TAPE = (222, 222, 210); TAPE_D = (170, 170, 156)
COPPER = (222, 128, 60); COPPER_D = (160, 84, 36)
SK = (246, 200, 164)
SHARE = (sg(21) + 1.2, SC[8] - 0.05)    # ajakan kirim di puncak A7 (klip kertas patah)
SAVE_T = SC[4] + 0.05                   # kartu layak simpan (harus < 25 dtk, PRB-65)
NOTES = {1: ("iFixit, via BBC Future, 22 Apr 2026",),
         4: ("BBC Future, 22 Apr 2026 · BGR, 20 Jun 2026",),
         6: ("iFixit & Robert Hyers (WPI), via BBC Future, 22 Apr 2026",),
         7: ("Robert Hyers, WPI, via BBC Future, 22 Apr 2026",),
         9: ("BBC Future, 22 Apr 2026",)}


def scene_of(t):
    for k in range(NS):
        if t < SC[k + 1]: return k
    return NS - 1


def note_lines(img, lines, y0=1712, a=1.0):
    L = Image.new("RGBA", (W, 50 * len(lines) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for j, s in enumerate(lines):
        f = fit("pm", 28, s, MAXW)
        track("catatan", f.getlength(s), W / 2 - f.getlength(s) / 2, W / 2 + f.getlength(s) / 2)
        d.text((W / 2, 25 + j * 40), s, font=f, fill=GREY_T if j else INK, anchor="mm")
    paste_c(img, L, W / 2, y0 + L.height / 2 - 25, 1, 0, a)


# ---------- benda: kabel, colokan, tangan ----------
def qbez(p0, p1, p2, n=28):
    return [((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0],
             (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]) for u in (k / n for k in range(n + 1))]


def cbez(p0, p1, p2, p3, n=36):
    out = []
    for k in range(n + 1):
        u = k / n; v = 1 - u
        out.append((v ** 3 * p0[0] + 3 * v * v * u * p1[0] + 3 * v * u * u * p2[0] + u ** 3 * p3[0],
                    v ** 3 * p0[1] + 3 * v * v * u * p1[1] + 3 * v * u * u * p2[1] + u ** 3 * p3[1]))
    return out


def cable(d, pts, w=30, col=CAB, outline=NAVY, braid=False):
    pts = [(float(x), float(y)) for x, y in pts]
    ow = w + 12
    d.line(pts, fill=outline, width=ow, joint="curve")
    for x, y in (pts[0], pts[-1]):
        d.ellipse((x - ow / 2, y - ow / 2, x + ow / 2, y + ow / 2), fill=outline)
    d.line(pts, fill=col, width=w, joint="curve")
    for x, y in (pts[0], pts[-1]):
        d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=col)
    if braid:                                       # kabel anyaman: garis miring pendek
        for (x0, y0), (x1, y1) in zip(pts[::2], pts[2::2]):
            ang = math.atan2(y1 - y0, x1 - x0); nx, ny = -math.sin(ang), math.cos(ang)
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            d.line((mx - nx * w * 0.4 - 6 * math.cos(ang), my - ny * w * 0.4 - 6 * math.sin(ang),
                    mx + nx * w * 0.4 + 6 * math.cos(ang), my + ny * w * 0.4 + 6 * math.sin(ang)), fill=(90, 110, 170), width=4)


PLUG_ATT = (20, 100)      # titik sambung kabel di sprite colokan (menghadap kanan)
PLUG_C = (210, 100)


@lru_cache(None)
def plug_img(s=1.0, tape=0, crack=0, cheap=False):
    """colokan USB menghadap kanan: leher (strain relief) 20..120, kepala kaku 120..300, ujung logam 300..380."""
    im = Image.new("RGBA", (420, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    nc = (150, 154, 170) if cheap else (64, 70, 98)
    d.polygon([(14, 78), (124, 66), (124, 134), (14, 122)], fill=nc, outline=NAVY)
    d.line([(14, 78), (124, 66), (124, 134), (14, 122), (14, 78)], fill=NAVY, width=6)
    for k in range(3):                                  # alur leher
        x = 40 + k * 26
        d.line((x, 82 - k * 3, x, 118 + k * 3), fill=NAVY, width=3)
    hc = (196, 198, 210) if cheap else HEADC
    d.rounded_rectangle((118, 38, 302, 162), 22, fill=hc, outline=NAVY, width=6)
    d.rounded_rectangle((140, 54, 280, 72), 8, fill=(226, 228, 236) if cheap else HEADC_L)
    d.rounded_rectangle((300, 70, 384, 130), 10, fill=(196, 200, 214), outline=NAVY, width=5)
    d.rounded_rectangle((318, 88, 366, 112), 6, fill=(120, 126, 146))
    for k in range(tape):                               # selotip melilit leher, tiap lapis sedikit miring
        x = 4 + k * 30
        d.polygon([(x, 60 - k * 2), (x + 44, 54 - k * 2), (x + 52, 146 + k * 2), (x + 8, 140 + k * 2)],
                  fill=TAPE, outline=TAPE_D)
        d.line([(x + 14, 64), (x + 22, 136)], fill=(240, 240, 232), width=5)
    if crack:
        pts = [(30, 66), (44, 84), (28, 100), (46, 116), (32, 134)]
        d.line(pts, fill=RED, width=8 if crack > 1 else 5, joint="curve")
    im = im.resize((int(420 * s), int(200 * s)), Image.LANCZOS)
    return im


def plug_at(img, ax, ay, ang=0.0, s=1.0, alpha=1.0, **kw):
    """tempel colokan sehingga titik sambung kabel ada di (ax, ay); ang = arah ujung (derajat, 0 = kanan, 90 = atas)."""
    im = plug_img(s, **kw)
    r = math.radians(ang); dx = (PLUG_C[0] - PLUG_ATT[0]) * s
    cx, cy = ax + dx * math.cos(r), ay - dx * math.sin(r)
    paste_c(img, im, cx, cy, 1.0, ang, alpha)
    return cx, cy


def neck_pt(ax, ay, ang=0.0, s=1.0, off=60):
    r = math.radians(ang)
    return ax + off * s * math.cos(r), ay - off * s * math.sin(r)


@lru_cache(None)
def hand_img(s=1.0, flip=False):
    """kepalan tangan menggenggam benda horizontal (lengan dari kiri)."""
    im = Image.new("RGBA", (300, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((-40, 70, 120, 170), 30, fill=TEAL, outline=NAVY, width=6)          # lengan baju
    d.rounded_rectangle((90, 40, 250, 190), 56, fill=SK, outline=NAVY, width=6)              # kepalan
    for k in range(3):
        y = 76 + k * 34
        d.arc((170, y - 10, 250, y + 30), 280, 80, fill=NAVY, width=5)
    d.rounded_rectangle((120, 24, 200, 70), 22, fill=SK, outline=NAVY, width=6)               # ibu jari
    im = trim(im)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if s != 1.0: im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    return im


@lru_cache(None)
def outlet_img(w=200, h=320):
    im = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 12, w + 10, h + 12), 26, fill=(20, 33, 91, 45))
    d.rounded_rectangle((0, 0, w, h), 26, fill=WHITE, outline=NAVY, width=6)
    d.rounded_rectangle((26, h / 2 - 60, w - 26, h / 2 + 60), 20, fill=(236, 239, 245), outline=NAVY, width=4)
    d.rounded_rectangle((30, h / 2 - 22, 70, h / 2 + 22), 8, fill=(60, 64, 84))
    return im


def ring(d, cx, cy, t, r=70, col=YEL):
    """lingkaran kuning berdenyut penanda leher kabel."""
    pr = r + 10 * math.sin(t * 7)
    d.ellipse((cx - pr, cy - pr, cx + pr, cy + pr), outline=col, width=12)
    pr2 = r + 26 + 18 * ((t * 1.4) % 1)
    a = int(200 * (1 - ((t * 1.4) % 1)))
    d.ellipse((cx - pr2, cy - pr2, cx + pr2, cy + pr2), outline=col + (a,), width=6)


def badge_num(n, r=78, col=NAVY, fg=YEL):
    """lingkaran nomor (pengganti glyph ①②③ yang tidak ada di Poppins)."""
    im = Image.new("RGBA", (2 * r + 16, 2 * r + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 12, 2 * r + 10, 2 * r + 12), fill=(20, 33, 91, 55))
    d.ellipse((0, 0, 2 * r, 2 * r), fill=col, outline=NAVY, width=6)
    text_c(d, (r, r + 4), str(n), F("pb", int(r * 1.15)), fg)
    im.info["nw"] = 2 * r
    return im


def qbadge(r=100):
    L = Image.new("RGBA", (2 * r + 10, 2 * r + 10), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
    ld.ellipse((4, 4, 2 * r + 4, 2 * r + 4), fill=YEL, outline=NAVY, width=7)
    text_c(ld, (r + 4, r + 2), "?", F("pb", int(r * 1.2)), NAVY)
    L.info["nw"] = 2 * r
    return L


def xmark(d, cx, cy, s=50, col=(150, 154, 170), w=16):
    d.line((cx - s, cy - s, cx + s, cy + s), fill=col, width=w)
    d.line((cx - s, cy + s, cx + s, cy - s), fill=col, width=w)


@lru_cache(None)
def phone_simple(w=210):
    h = int(w * 1.9)
    im = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 12, w + 10, h + 12), 34, fill=(20, 33, 91, 50))
    d.rounded_rectangle((0, 0, w, h), 34, fill=(40, 44, 64), outline=NAVY, width=6)
    d.rounded_rectangle((14, 30, w - 14, h - 30), 22, fill=(150, 210, 236))
    d.ellipse((w * 0.25, h * 0.3, w * 0.75, h * 0.3 + w * 0.5), fill=(255, 230, 140))
    d.rounded_rectangle((w / 2 - 26, h - 16, w / 2 + 26, h - 6), 4, fill=(20, 22, 30))
    im.info["nw"] = w
    return im


# ---------- judul & counter frame 0 ----------
def title_pill(img, cy=470):
    """judul layar = pill kecil (PRB-36): 'Ganti kabel MULU?' (MULU? kuning)."""
    a, b = "Ganti kabel ", "MULU?"
    f = F("pb", 50)
    wa, wb = f.getlength(a), f.getlength(b)
    w = int(wa + wb + 30 + 50); h = 92
    P = Image.new("RGBA", (w + 12, h + 12), (0, 0, 0, 0)); d = ImageDraw.Draw(P)
    d.rounded_rectangle((8, 10, w + 8, h + 10), h // 2, fill=(20, 33, 91, 55))
    d.rounded_rectangle((0, 0, w, h), h // 2, fill=NAVY)
    d.text((30, h / 2 + 2), a, font=f, fill=WHITE, anchor="lm")
    d.rounded_rectangle((30 + wa - 8, 12, 30 + wa + wb + 12, h - 12), 14, fill=YEL)
    d.text((30 + wa + 2, h / 2 + 2), b, font=f, fill=NAVY, anchor="lm")
    P.info["nw"] = w
    paste_c(img, P, W / 2, cy, tag="pill judul")


def kabel_counter(img, t, cx, cy):
    if t < CT0 - 0.3: return
    a = pop(t, CT0 - 0.3, 0.3)
    if t < CT0: v = "0x"
    elif t < CT1: v = f"{min(3, int(3 * eio((t - CT0) / (CT1 - CT0)) + 0.5))}x"
    else: v = "2–3x"
    w, h = 520, 270
    L, d = card(w, h, fill=YEL if t >= CT1 else WHITE, outline=NAVY, ow=7)
    text_c(d, (w / 2, 40), "GANTI KABEL", F("pb", 38), NAVY)
    text_c(d, (w / 2 - (40 if t >= CT1 else 0), 128), v, F("pb", 100), NAVY)
    if t >= CT1:
        text_c(d, (w / 2 + 150, 142), "/tahun", F("pb", 34), NAVY)
    text_c(d, (w / 2, 228), "rata-rata · Anker Blog, 17 Jun 2026", fit("pm", 26, "rata-rata · Anker Blog, 17 Jun 2026", w - 40), INK)
    bump = 1.0 + (0.08 * back((t - CT1) / 0.3) - 0.08 * clamp((t - CT1 - 0.3) / 0.3) if t >= CT1 else 0)
    paste_c(img, L, cx, cy, a * bump, 4 * math.sin(t * 9) if t < CT1 else 0, tag="counter kabel")


def scene0(img, t):
    """frame 0: tangan menarik kabel dari colokan dinding, leher kabel diselotip 3 lapis; Aru kaget.
    ~dtk 1,5 zoom ke leher; counter ganti kabel berhenti dtk 2,0; 'coba tebak' -> lencana ?"""
    z = eio((t - 1.25) / 0.5)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    paste_c(L, outlet_img(200, 330), 975, 930)
    pull = 22 * abs(math.sin(t * 5.5))                  # tarikan menyentak-nyentak
    ax, ay = 470 - pull, 930
    cable(d, cbez((ax + 4, ay), (300, ay + 10), (170, 1000), (110, 1400)), w=32)
    plug_at(L, ax, ay, 0, 1.2, tape=3)
    paste_c(L, hand_img(1.0), ax - 120, ay + 6, 1.0, 0)
    if z > 0:
        s = 1 + 0.55 * z
        nx, ny = ax + 70, ay
        tx, ty = nx * (1 - z) + 560 * z, ny * (1 - z) + 900 * z
        big = L.resize((int(W * s), int(H * s)), Image.BICUBIC)
        ox = int(nx * s - tx); oy = int(ny * s - ty)
        L = big.crop((ox, oy, ox + W, oy + H))
    img.alpha_composite(L)
    d = ImageDraw.Draw(img)
    if z > 0.6:
        ring(d, 560, 900, t, 120)
    draw_aru(img, 850, 1470, 320, t, 4.0)
    if t < 1.6:   # tanda kaget di atas Aru
        e = pop(t, 0.25)
        if e > 0:
            paste_c(img, bubble("!?", col=RED, fg=WHITE, size=56, tail="right"), 830, 1060, e, 0, tag="kaget")
    title_pill(img)
    kabel_counter(img, t, 430, 1330)
    if t >= sg(2):
        paste_c(img, qbadge(80), 560, 640, pop(t, sg(2)), 8 * math.sin(t * 4), tag="lencana ?")


# ---------- adegan ----------
def scene1(img, t):
    """kabel utuh memanjang: silang abu di tengah, lingkaran kuning berdenyut di leher colokan."""
    d = ImageDraw.Draw(img)
    ax, ay = 600, 900
    cable(d, qbez((150, 900), (380, 960), (ax + 4, ay)), w=30)
    plug_at(img, ax, ay, 0, 0.9)
    p = pop(t, SC[1] + 0.25)
    if p > 0:
        xmark(d, 375, 930, 48 * p)
        paste_c(img, pill("TENGAH", fill=(236, 238, 244), fg=GREY_T, size=40, outline=(150, 154, 170)), 375, 1060, p, tag="pill tengah")
    q = pop(t, sg(5) + 0.9)
    if q > 0:
        nx, ny = neck_pt(ax, ay, 0, 0.9)
        ring(d, nx, ny, t, 70 * q)
        paste_c(img, pill("LEHER", fill=YEL, fg=NAVY, size=48), nx + 20, 1060, q, tag="pill leher")
    r_ = pop(t, sg(6) + 0.2)
    if r_ > 0:
        arrow(d, 760, 640, 680, 800, NAVY, 14, 34)
        paste_c(img, pill("masuk ke colokan", fill=NAVY, fg=WHITE, size=38), 640, 580, r_, tag="pill masuk")
    draw_aru(img, 300, 1470, 330, t)


def scene2(img, t):
    """'petunjuk di kebiasaanmu' (kaca pembesar) lalu kebiasaan 1: tangan menarik kabel, panah merah tegang di leher."""
    d = ImageDraw.Draw(img)
    if t < sg(8) - 0.1:
        draw_aru(img, 420, 1420, 460, t)
        mx, my = 680 + 14 * math.sin(t * 3), 860
        d.line((mx + 70, my + 70, mx + 160, my + 160), fill=NAVY, width=30)
        d.ellipse((mx - 110, my - 110, mx + 110, my + 110), fill=(220, 240, 250), outline=NAVY, width=14)
        text_c(d, (mx, my), "?", F("pb", 120), NAVY)
        paste_c(img, pill("KEBIASAANMU", fill=TEAL, fg=WHITE, size=46), W / 2, 600, pop(t, sg(7) + 0.9), tag="pill kebiasaan")
        return
    paste_c(img, badge_num(1), W / 2, 620, pop(t, sg(8) - 0.1), tag="nomor 1")
    paste_c(img, outlet_img(180, 300), 930, 930)
    yank = eio((t - sg(9) - 0.4) / 0.35) * (1 - 0.6 * eio((t - sg(9) - 1.2) / 0.4))
    jit = 6 * math.sin(t * 30) * (yank > 0.3)
    ax, ay = 450 - 40 * yank + jit, 930
    cable(d, cbez((ax + 4, ay), (300, ay), (220, 1000), (130, 1350)), w=30)
    plug_at(img, ax, ay, 0, 1.05)
    paste_c(img, hand_img(0.95), ax - 110, ay + 6, 1.0, 0)
    if yank > 0.1:
        nx, ny = neck_pt(ax, ay, 0, 1.05)
        for k, dy in enumerate((-70, 70)):
            arrow(d, nx + 10, ny + dy, nx - 120 - 30 * yank, ny + dy, RED, 14, 34)
        paste_c(img, pill("tarik kabel", fill=RED, fg=WHITE, size=44), 420, 1110, pop(t, sg(9) + 0.5), tag="pill tarik")
    if t >= sg(10):
        paste_c(img, pill("bukan kepalanya", fill=NAVY, fg=YEL, size=44), 640, 1210, pop(t, sg(10)), tag="pill kepala")


@lru_cache(None)
def aru_lying(h=300):
    return aru_h(h).rotate(78, Image.BICUBIC, expand=True)


def scene3(img, t):
    """kebiasaan 2: Aru rebahan main HP, kabel menekuk siku di leher colokan."""
    d = ImageDraw.Draw(img)
    paste_c(img, badge_num(2), W / 2, 600, pop(t, SC[3] + 0.1), tag="nomor 2")
    d.rounded_rectangle((120, 1230, 960, 1400), 40, fill=(190, 214, 240), outline=NAVY, width=6)   # kasur
    d.rounded_rectangle((140, 1170, 380, 1260), 40, fill=WHITE, outline=NAVY, width=6)            # bantal
    im = aru_lying(300)
    paste_c(img, im, 470, 1235 - im.height / 2 + 6 * math.sin(t * 2), tag="aru")
    px, py = 680 + 6 * math.sin(t * 2.2), 860
    ph = phone_simple(190)
    paste_c(img, ph, px, py, 1.0, 0, tag="hp")
    bend = eio((t - sg(12) - 0.2) / 0.6)
    bottom = py + ph.height / 2 - 10
    s = 0.5
    att_y = bottom + (PLUG_C[0] - PLUG_ATT[0]) * s + (380 - PLUG_C[0]) * s * 0 + 95 * s
    ax, ay = px, bottom + 190 * s
    # kabel turun lalu menekuk siku tajam di leher
    kx = ax + (40 + 300 * bend)
    cable(d, [(ax, ay - 4), (ax, ay + 18), (kx, ay + 18 + 140 * (1 - bend)), (kx + 30, 1240)], w=24)
    plug_at(img, ax, ay, 90, s)
    if bend > 0.4:
        nx, ny = ax, ay + 10
        ring(d, nx, ny, t, 62)
        q = pop(t, sg(12) + 1.6)
        if q > 0:
            paste_c(img, pill("tertekuk tajam", fill=RED, fg=WHITE, size=44), 470, 1000, q, tag="pill tekuk")


SAVE_ROWS = [("Cabut dari kepala colokan", "jangan tarik kabelnya"),
             ("Jangan tekuk tajam dekat colokan", "lengkung min. ±10x tebal kabel"),
             ("HP jangan bertumpu di kabel", "jangan biarkan menggantung juga")]


def save_card(hl):
    w, h = 800, 800
    L, d = card(w, h, fill=WHITE)
    d.rounded_rectangle((0, 0, w, 130), 30, fill=NAVY); d.rectangle((0, 80, w, 130), fill=NAVY)
    d.rounded_rectangle((0, 0, w, h), 30, outline=NAVY, width=5)
    parts = [("3 KEBIASAAN BIAR KABEL ", False), ("AWET", True)]
    f = F("pb", 46)
    wsum = sum(f.getlength(s) for s, _ in parts); x = w / 2 - wsum / 2
    for s, k in parts:
        ww = f.getlength(s)
        if k: d.rounded_rectangle((x - 8, 30, x + ww + 8, 100), 14, fill=YEL)
        d.text((x, 66), s, font=f, fill=NAVY if k else WHITE, anchor="lm"); x += ww
    y = 190
    for j, (a, b) in enumerate(SAVE_ROWS):
        if hl == j:
            d.rounded_rectangle((24, y - 34, w - 24, y + 118), 24, fill=(255, 236, 170))
        d.ellipse((40, y - 16, 120, y + 64), fill=TEAL, outline=NAVY, width=5)
        text_c(d, (80, y + 26), str(j + 1), F("pb", 52), WHITE)
        d.text((150, y + 4), a, font=fit("pb", 42, a, w - 180), fill=NAVY, anchor="lm")
        d.text((150, y + 64), b, font=fit("pm", 34, b, w - 180), fill=INK, anchor="lm")
        y += 170
    s = "simpan biar kabel berikutnya awet"; fs = fit("pb", 36, s, w - 160); e = emoji_img("📌", 44)
    tw = fs.getlength(s) + 14 + e.width; x0 = w / 2 - tw / 2
    d.rounded_rectangle((x0 - 26, h - 96, x0 + tw + 26, h - 30), 33, fill=YEL)
    d.text((x0, h - 63), s, font=fs, fill=NAVY, anchor="lm")
    L.alpha_composite(e, (int(x0 + fs.getlength(s) + 14), int(h - 64 - e.height / 2)))
    return L


def scene4(img, t):
    """kartu layak simpan (PRB-62/65) mulai dtk ~23,4; baris 3 disorot saat 'HP bertumpu di kabelnya'."""
    hl = 2 if t < sg(15) else (-1)
    paste_c(img, save_card(hl), W / 2, 930, pop(t, SAVE_T, 0.4), 0, tag="kartu simpan")
    if t >= sg(15) + 0.8:
        paste_c(img, pill("sasaran: LEHER", fill=YEL, fg=NAVY, size=40), 720, 1385, pop(t, sg(15) + 0.8), tag="pill sasaran")
    paste_c(img, aru_h(200), 230, 1455 + 5 * math.sin(t * 5), 1.0, 0, tag="aru")


def scene5(img, t):
    """close-up colokan: 'leher itu' -> lingkaran kuning; 'kenapa harus di situ?' -> lencana ?"""
    d = ImageDraw.Draw(img)
    ax, ay = 330, 980
    cable(d, qbez((130, 1150), (180, 990), (ax + 4, ay)), w=40)
    plug_at(img, ax, ay, 0, 1.45)
    nx, ny = neck_pt(ax, ay, 0, 1.45)
    ring(d, nx, ny, t, 110 * pop(t, SC[5] + 0.15))
    if t >= sg(17):
        paste_c(img, qbadge(100), nx + 40, 650, pop(t, sg(17)), 8 * math.sin(t * 4), tag="lencana ?")
    draw_aru(img, 800, 1470, 300, t)


def scene6(img, t):
    """potongan melintang: kepala colokan kaku (biru tua) vs kabel lentur (toska) bergoyang; semua lekukan
    mentok di garis batas kuning."""
    d = ImageDraw.Draw(img)
    bx, by = 610, 940
    d.rounded_rectangle((bx, by - 170, bx + 320, by + 170), 28, fill=HEADC, outline=NAVY, width=7)
    d.rounded_rectangle((bx + 30, by - 140, bx + 290, by - 110), 12, fill=HEADC_L)
    text_c(d, (bx + 160, by + 10), "KAKU", F("pb", 64), WHITE)
    lab = pop(t, sg(19))
    th = math.radians(28 * math.sin((t - SC[6]) * 3.2)) * (0.3 + 0.7 * clamp((t - sg(19)) / 0.5))
    L_ = 460
    pts = [(bx - 2, by)]
    for k in range(1, 26):                       # tekukan terkonsentrasi di batas, sisanya lurus
        u = k / 25
        a = th * min(1, u * 6)
        px_, py_ = pts[-1]
        pts.append((px_ - L_ / 25 * math.cos(a), py_ + L_ / 25 * math.sin(a)))
    cable(d, pts, w=56, col=TEAL)
    gl = 0.5 + 0.5 * math.sin(t * 8) if t >= sg(20) else 0.0
    dashed(d, [(bx, by - 260), (bx, by + 260)], YEL, w=12 + int(6 * gl), on=26, off=14)
    if t >= sg(20) + 0.6:
        for k in range(3):
            a = k * 2 * math.pi / 3 + t * 3
            d.line((bx + 0, by, bx + 44 * math.cos(a), by + 44 * math.sin(a)), fill=RED, width=6)
    paste_c(img, pill("kepala colokan", fill=NAVY, fg=WHITE, size=38), bx + 120, by - 240, pop(t, SC[6] + 0.2), tag="pill kepala")
    if lab > 0:
        paste_c(img, pill("kabel LENTUR", fill=TEAL, fg=WHITE, size=38), 330, by - 240, lab, tag="pill lentur")
    if t >= sg(20):
        paste_c(img, pill("tiap tekukan mentok di sini", fill=YEL, fg=NAVY, size=38), W / 2, 1290, pop(t, sg(20)), tag="pill batas")


def paperclip(d, cx, cy, t_bend, broken, s=1.0):
    """klip kertas; separuh kanan ditekuk bolak-balik (t_bend = sudut derajat); broken -> dua potong + retak."""
    def P(x, y): return (cx + x * s, cy + y * s)
    left = [P(0, -60), P(-150, -60), P(-190, -20), P(-150, 20), P(0, 20)]
    d.line(left, fill=(150, 156, 176), width=int(14 * s), joint="curve")
    a = math.radians(t_bend)
    def R(x, y):
        return P(x * math.cos(a) - (y + 20) * math.sin(a) * 0 + 0, 0) if False else \
            (cx + (x * math.cos(a) + (y + 20) * math.sin(a)) * s, cy + (-x * math.sin(a) + (y + 20) * math.cos(a) - 20) * s)
    off = 22 if broken else 0
    right = [R(0 + off, -60), R(170 + off, -60), R(210 + off, -20), R(170 + off, 20), R(20 + off, 20)]
    d.line(right, fill=(150, 156, 176), width=int(14 * s), joint="curve")
    d.line([P(0, -60), R(0 + off, -60)] if not broken else [P(0, -60), P(4, -60)], fill=(150, 156, 176), width=int(14 * s))
    if broken:
        d.line([P(8, -84), P(-4, -66), P(12, -54), P(0, -36)], fill=RED, width=6)


def scene7(img, t):
    """zoom serat tembaga di leher ditekuk bolak-balik lalu retak; klip kertas ditekuk sampai patah 'krek!'."""
    d = ImageDraw.Draw(img)
    cx, cy, r = W / 2, 820, 270
    d.ellipse((cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14), fill=NAVY)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 244, 232))
    a = math.radians(24 * math.sin((t - SC[7]) * 5.0))
    crack_t = sg(21) + 1.8
    for k in range(7):
        y0 = cy - 120 + k * 40
        mx = cx
        right = [(mx, y0), (mx + 220 * math.cos(a), y0 - 220 * math.sin(a))]
        broken = t >= crack_t + k * 0.25 and k % 2 == 0
        gap = 10 if broken else 0
        d.line([(cx - 230, y0), (mx - gap, y0)], fill=COPPER, width=18)
        d.line([(mx + gap, y0 - 0), right[1]], fill=COPPER, width=18)
        if broken:
            d.line([(mx - 4, y0 - 14), (mx + 6, y0), (mx - 4, y0 + 14)], fill=RED, width=5)
    d.ellipse((cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14), outline=NAVY, width=16)
    if t < sg(23) + 0.35:
        paste_c(img, pill("TEMBAGA DI LEHER", fill=COPPER, fg=WHITE, size=38), cx, cy - r - 10, pop(t, SC[7] + 0.15), tag="pill tembaga")
    if t >= sg(22) - 0.1:
        broken = t >= sg(23) + 0.25
        ang = 0 if broken else 50 * math.sin((t - sg(22)) * 9)
        paperclip(d, cx + 40, 1230, ang if not broken else 34, broken, 1.0)
        if broken:
            paste_c(img, bubble("krek!", col=RED, fg=WHITE, size=48, tail="left"), 800, 1190, pop(t, sg(23) + 0.25), tag="krek")
            paste_c(img, pill("KELELAHAN LOGAM", fill=NAVY, fg=YEL, size=44), cx, cy - r - 10, pop(t, sg(23) + 0.35), tag="pill lelah")


@lru_cache(None)
def cheap_cable_img():
    im = Image.new("RGBA", (360, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cable(d, [(10, 60), (120, 70), (200, 60)], w=16, col=CAB_GREY)
    d.rounded_rectangle((196, 34, 300, 86), 12, fill=(196, 198, 210), outline=NAVY, width=5)
    d.rounded_rectangle((296, 46, 344, 74), 6, fill=(196, 200, 214), outline=NAVY, width=4)
    return im


def scene8(img, t):
    """'Selesai? Tunggu.' lalu Si Bocor memegang kabel murah, bubble MURAHAN!; Aru mengangkat '50:50'."""
    d = ImageDraw.Draw(img)
    if t < sg(26) - 0.15:
        paste_c(img, stamp("TUNGGU!", col=RED, size=96), W / 2, 820, pop(t, sg(25)), -5, tag="stempel tunggu")
        if t < sg(25):
            paste_c(img, pill("SELESAI?", fill=GREEN, fg=WHITE, size=60), W / 2, 820, pop(t, SC[8] + 0.05), tag="pill selesai")
        draw_aru(img, W / 2, 1470, 380, t)
        return
    b = pop(t, sg(26) - 0.15)
    paste_c(img, bocor_img(), 330, 1200 + 6 * math.sin(t * 6), 1.3 * b, 0, tag="bocor")
    paste_c(img, cheap_cable_img(), 380, 1400, b, -10, tag="kabel murah")
    paste_c(img, pill("KUBU SEBELAH", fill=NAVY, fg=WHITE, size=38), 330, 600, b, tag="pill kubu")
    if t >= sg(27) + 0.6:
        paste_c(img, bubble("MURAHAN!", col=RED, fg=WHITE, size=52), 390, 860, pop(t, sg(27) + 0.6), tag="bubble murahan")
    q = pop(t, sg(28) - 0.1)
    if q > 0:
        draw_aru(img, 800, 1470, 360, t)
        paste_c(img, pill("50:50", fill=YEL, fg=NAVY, size=72), 790, 960, q, 6 * math.sin(t * 3), tag="pill 5050")


def scene9(img, t):
    """dua kabel bersisian: murah putus lebih dulu, bagus menyusul; keduanya retak di leher."""
    d = ImageDraw.Draw(img)
    rows = [(760, "MURAH", True, sg(29) + 1.4), (1160, "BAGUS", False, sg(30) + 1.5)]
    for y, lab, cheap, tb in rows:
        broken = t >= tb
        ax = 640
        gap = 16 * eout((t - tb) / 0.3) if broken else 0
        cable(d, qbez((160, y + 20), (400, y + 40), (ax + 4 - gap, y)), w=18 if cheap else 34,
              col=CAB_GREY if cheap else (52, 70, 140), braid=not cheap)
        plug_at(img, ax, y, 0, 0.85, crack=2 if broken else 0, cheap=cheap)
        paste_c(img, pill(lab, fill=(236, 238, 244) if cheap else NAVY, fg=NAVY if cheap else YEL, size=42,
                          outline=NAVY), 290, y - 110, pop(t, SC[9] + (0.1 if cheap else 0.3)), tag="pill " + lab)
        if broken:
            nx, ny = neck_pt(ax, y, 0, 0.85)
            ring(d, nx, ny, t, 60)
            paste_c(img, pill("PUTUS", fill=RED, fg=WHITE, size=38), 820, y - 110, pop(t, tb), tag="putus " + lab)
    if t >= sg(30) + 2.0:
        paste_c(img, pill("dua-duanya di leher", fill=YEL, fg=NAVY, size=44), W / 2, 1360, pop(t, sg(30) + 2.0), tag="pill dua")


def scene10(img, t):
    """tangan memegang kepala colokan lalu mencabut lurus, centang hijau; selotip 3 lapis terlepas pelan."""
    d = ImageDraw.Draw(img)
    if t < sg(32) + 0.2:
        paste_c(img, pill_emoji("MALAM INI", "🌙", fill=NAVY, fg=WHITE, size=44), W / 2, 580, pop(t, SC[10] + 0.1), tag="pill malam")
    paste_c(img, outlet_img(180, 300), 930, 930)
    out_ = eout((t - sg(32) - 0.3) / 0.7)
    ax, ay = 420 - 120 * out_, 930
    peel = clamp((t - sg(33)) / 1.6)
    cable(d, cbez((ax + 4, ay), (300 - 120 * out_, ay), (220, 1020), (140, 1350)), w=30)
    plug_at(img, ax, ay, 0, 1.05, tape=3 if peel < 0.05 else 0)
    if peel >= 0.05:                         # lapisan selotip terlepas & jatuh
        for k in range(3):
            u = clamp(peel * 1.3 - k * 0.15)
            tx = ax + 20 + k * 30 - 40 * u; ty = ay + 260 * u * u
            a = 1 - u
            if a > 0.02:
                T = Image.new("RGBA", (70, 110), (0, 0, 0, 0)); td = ImageDraw.Draw(T)
                td.rounded_rectangle((6, 6, 60, 104), 10, fill=TAPE, outline=TAPE_D, width=4)
                paste_c(img, T, tx, ty, 1.0, 40 * u * (1 if k % 2 else -1), a)
    hx = ax + (PLUG_C[0] - PLUG_ATT[0]) * 1.05
    paste_c(img, hand_img(0.95), hx - 40, ay + 6, 1.0, 0)
    if out_ > 0.6:
        icon_check(d, 790, 640, 1.3 * pop(t, sg(32) + 0.9))
    if t >= sg(34):
        paste_c(img, pill("pegang KEPALANYA", fill=GREEN, fg=WHITE, size=46), W / 2, 1240, pop(t, sg(34)), tag="pill pegang")
    elif t >= sg(33):
        paste_c(img, pill("selotip cuma menambal", fill=(236, 238, 244), fg=GREY_T, size=40, outline=(150, 154, 170)),
                W / 2, 1240, pop(t, sg(33)), tag="pill tambal")


def scene11(img, t):
    """split kiri MULUS (kabel bersih) vs kanan SELOTIP (kabel berlapis) + ajakan jawab 1 kata."""
    d = ImageDraw.Draw(img)
    d.rectangle((0, 520, W / 2, 1460), fill=(224, 247, 243)); d.rectangle((W / 2, 520, W, 1460), fill=(255, 240, 214))
    d.line((W / 2, 520, W / 2, 1460), fill=NAVY, width=7)
    hotL = t < sg(37) - 0.05
    for j, (x, lab, col, fg, tape) in enumerate(((290, "MULUS", TEAL, WHITE, 0), (790, "SELOTIP", NAVY, YEL, 3))):
        p = pop(t, SC[11] + 0.05 + 0.15 * j)
        hot = (j == 0) == hotL
        paste_c(img, pill(lab, fill=col, fg=fg, size=58 if hot else 50), x, 640, p, tag="pill " + lab)
        ax, ay = x - 120, 930
        cable(d, cbez((ax + 4, ay), (ax - 60, ay + 20), (x - 140, 1150), (x - 100, 1300)), w=26)
        plug_at(img, ax, ay, 0, 0.75 if j == 0 else 0.75, tape=tape, alpha=1.0 if hot else 0.7)
    q = pop(t, SC[11] + 0.5)
    if q > 0:
        paste_c(img, pill_emoji("Jawab 1 kata di komentar", "👇", fill=YEL, fg=NAVY, size=44), W / 2, 1390, q, tag="pill komen")


SCENES = [scene0, scene1, scene2, scene3, scene4, scene5, scene6, scene7, scene8, scene9, scene10, scene11]
assert len(SCENES) == NS


@lru_cache(None)
def header():
    """pill kategori biru tua kiri atas + logo kecil kanan atas (y≈300, PRB-41)."""
    L = Image.new("RGBA", (W, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    f = F("pb", 32); s = "SAINS · KOK BISA?"
    w1 = f.getlength(s) + 52
    d.rounded_rectangle((XMIN, 30, XMIN + w1, 94), 32, fill=NAVY)
    d.text((XMIN + 26, 63), s, font=f, fill=WHITE, anchor="lm")
    lg = logo_w(190)
    L.alpha_composite(lg, (int(XMAX - lg.width), int(62 - lg.height / 2)))
    return L, (XMIN, XMIN + w1), (XMAX - lg.width, XMAX)


@lru_cache(None)
def share_layer():
    T, td = card(800, 120, fill=TEAL)
    s = "Kirim ke teman yang kabelnya diselotip"
    f = fit("pb", 40, s, 680)
    e = emoji_img("📤", 54); tw = f.getlength(s)
    x0 = (800 - tw - 68) / 2
    td.text((x0, 60), s, font=f, fill=WHITE, anchor="lm")
    T.alpha_composite(e, (int(x0 + tw + 14), int(60 - e.height / 2)))
    return T


def share_card(img, t):
    if not (SHARE[0] <= t < SHARE[1]): return
    a = min(clamp((t - SHARE[0]) / 0.2), clamp((SHARE[1] - t) / 0.2))
    s = 0.85 + 0.15 * back((t - SHARE[0]) / 0.35)
    paste_c(img, share_layer(), W / 2, 1440 + 4 * math.sin(t * 5), s, 0, a, tag="kartu kirim")


FOLLOW_S = ("Follow @kabar.arunika", "tiap Senin, Rabu, Jumat kami bongkar benda sehari-hari.")


@lru_cache(None)
def follow_pill():
    f1 = F("pb", 32); f2 = fit("pb", 30, FOLLOW_S[1], MAXW - 60)
    w = int(max(f1.getlength(FOLLOW_S[0]), f2.getlength(FOLLOW_S[1])) + 60)
    pl = Image.new("RGBA", (w, 100), (0, 0, 0, 0)); pd = ImageDraw.Draw(pl)
    pd.rounded_rectangle((0, 0, w, 100), 26, fill=TEAL)
    pd.text((w / 2, 30), FOLLOW_S[0], font=f1, fill=YEL, anchor="mm")
    pd.text((w / 2, 70), FOLLOW_S[1], font=f2, fill=WHITE, anchor="mm")
    assert pl.width <= MAXW, pl.width
    pl.info["nw"] = pl.width
    return pl
def frame(t):
    BOXES.clear()
    k = scene_of(t)
    ts = t - SC[k]
    img = (bg_scene0() if k == 0 else bg_rest()).copy()
    if k > 0:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        SCENES[k](layer, t)
        s = 0.94 + 0.06 * back(ts / 0.4)
        if s < 0.999 or s > 1.001:
            paste_c(img, layer, W / 2, H / 2, s)
        else:
            img.alpha_composite(layer)
    else:
        scene0(img, t)
    if t >= HEADER_T:
        Hd, (p0, p1), (l0, l1) = header()
        paste_c(img, Hd, W / 2, 240 + 65, 1, 0, clamp((t - HEADER_T) / 0.3))
        track("header pill", p1 - p0, p0, p1); track("header logo", l1 - l0, l0, l1)
    share_card(img, t)
    draw_sub(img, t)
    if k in NOTES:
        note_lines(img, NOTES[k], a=clamp(ts / 0.3) if k else 1.0)
    if FOLLOW[0] <= t < FOLLOW[1]:
        a = min(clamp((t - FOLLOW[0]) / 0.25), clamp((FOLLOW[1] - t) / 0.25))
        paste_c(img, follow_pill(), W / 2, 1480, 1, 0, a, tag="pill follow")
    la = clamp((t - (TOTAL - 1.5)) / 0.3)
    if la > 0:
        paste_c(img, logo_w(300), W / 2, 1730, 0.9 + 0.1 * back(la), 0, la, tag="logo")
    if t >= PB_START:
        ImageDraw.Draw(img).rectangle((0, H - 14, int(W * (t - PB_START) / (TOTAL - PB_START)), H), fill=YEL)
    return img.convert("RGB")


def check(step=0.1):
    """pindai semua frame: elemen > 800 px atau keluar dari x 130..950 (PRB-41)."""
    bad = {}; widest = {}
    n = int(TOTAL / step)
    for j in range(n + 1):
        t = min(TOTAL - 0.01, j * step)
        frame(t)
        for tag, nw, x0, x1 in BOXES:
            widest[tag] = max(widest.get(tag, 0), nw)
            if tag in ("aru", "bocor", "pelayan", "kasir", "driver", "struk"):
                continue   # ilustrasi boleh dekat tepi
            if nw > MAXW + 0.5 or x0 < XMIN - 0.5 or x1 > XMAX + 0.5:
                bad.setdefault(tag, []).append((round(t, 1), round(nw), round(x0), round(x1)))
    for tag in sorted(widest, key=lambda k: -widest[k]):
        print(f"{tag:22s} lebar maks {widest[tag]:6.0f}")
    if bad:
        for tag, v in bad.items():
            print("PELANGGARAN", tag, len(v), v[:4])
        sys.exit(1)
    print("OK: semua elemen <= 800 px dan di dalam x 130..950")


def events():
    ev = [{"t": SC[k], "sfx": "whoosh", "gain": 0.30} for k in range(1, NS)]
    ev.append({"t": 0.25, "sfx": "pop", "gain": 0.3})           # Aru kaget
    ev.append({"t": 1.3, "sfx": "whoosh", "gain": 0.22})        # zoom ke leher
    for j in range(6):
        ev.append({"t": round(CT0 + j * (CT1 - CT0) / 6, 3), "sfx": "klik", "gain": 0.25})
    ev.append({"t": CT1, "sfx": "ding", "gain": 0.3})           # counter berhenti 2-3x/tahun
    ev.append({"t": sg(2), "sfx": "pop", "gain": 0.3})          # lencana ?
    ev.append({"t": sg(5) + 0.9, "sfx": "ding", "gain": 0.28})  # LEHER
    ev.append({"t": sg(8) - 0.1, "sfx": "pop", "gain": 0.3})    # nomor 1
    ev.append({"t": sg(9) + 0.4, "sfx": "whoosh", "gain": 0.2}) # tarikan kabel
    ev.append({"t": SC[3] + 0.1, "sfx": "pop", "gain": 0.3})    # nomor 2
    ev.append({"t": SAVE_T, "sfx": "pop", "gain": 0.32})        # kartu simpan
    ev.append({"t": sg(17), "sfx": "pop", "gain": 0.3})
    ev.append({"t": sg(20), "sfx": "ding", "gain": 0.26})
    ev.append({"t": SHARE[0] + 0.1, "sfx": "klik", "gain": 0.3})
    ev.append({"t": sg(23) + 0.25, "sfx": "pop", "gain": 0.4})  # krek
    ev.append({"t": sg(25), "sfx": "pop", "gain": 0.3})         # TUNGGU
    ev.append({"t": sg(26) - 0.15, "sfx": "cring", "gain": 0.35})  # Si Bocor
    ev.append({"t": sg(28) - 0.1, "sfx": "ding", "gain": 0.26}) # 50:50
    ev.append({"t": sg(29) + 1.4, "sfx": "pop", "gain": 0.32})  # murah putus
    ev.append({"t": sg(30) + 1.5, "sfx": "pop", "gain": 0.32})  # bagus putus
    ev.append({"t": sg(32) + 0.9, "sfx": "ding", "gain": 0.3})  # centang
    ev.append({"t": FOLLOW[0], "sfx": "klik", "gain": 0.3})
    ev.append({"t": SC[11] + 0.5, "sfx": "pop", "gain": 0.26})
    json.dump(sorted(ev, key=lambda e: e["t"]), open("events.json", "w"), indent=1)
    print(len(ev), "events")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "events":
        events()
    elif cmd == "check":
        check()
    elif cmd == "scenes":
        for k in range(NS):
            print(k, round(SC[k], 2), round(SC[k + 1], 2), round(SC[k + 1] - SC[k], 2))
        print("share", [round(x, 2) for x in SHARE], "follow", FOLLOW)
    elif cmd == "stills":
        ts = [float(x) for x in sys.argv[2].split(",")]
        ims = []
        for tt in ts:
            im = frame(tt); im.save(f"still_{tt:.2f}.png"); ims.append(im.resize((360, 640)))
        cols_ = 6; rows = math.ceil(len(ims) / cols_)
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
