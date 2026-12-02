"""Toon renderer: kisah nyata Rizky (Palembang). Kartun flat outline tebal, kamera zoom/pan per shot.
python3 toon.py stills 0,5,12 | video out.mp4 t0 t1 | events
Waktu video = waktu audio + LEAD (0,3)."""
import json, math, os, random, subprocess, sys
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
LEAD = 0.3
TOTAL = float(os.environ.get("TOTAL", "91.0"))
A = "/home/claude/arunika-media/assets"
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FM = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"
OUT = (27, 27, 47)
YEL = (255, 210, 31)
NAVY = (20, 33, 91)
TOSKA = (18, 194, 176)
SKIN = (198, 134, 66)
SKIN_C = (232, 178, 128)
HAIR = (30, 26, 26)
SHIRT = (91, 125, 177)
PANTS = (46, 58, 89)
DRESS = (240, 110, 150)
ORANGE = (240, 120, 30)

TM = json.load(open("timing.json"))
for c in TM:
    c["start"] += LEAD; c["end"] += LEAD


def cs(i):
    return TM[i]["start"]


def font(sz, f=FB):
    return _font(max(1, int(sz)), f)


@lru_cache(None)
def _font(sz, f):
    return ImageFont.truetype(f, sz)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x); return 1 - (1 - x) ** 3


def back(x):
    x = clamp(x); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def lerp(a, b, k):
    return a + (b - a) * k


# ---------------- primitives (outline tebal) ----------------
O = 7  # outline px


def ell(d, box, fill, o=O):
    x0, y0, x1, y1 = box
    d.ellipse([x0 - o, y0 - o, x1 + o, y1 + o], fill=OUT)
    d.ellipse(box, fill=fill)


def rr(d, box, r, fill, o=O):
    x0, y0, x1, y1 = box
    d.rounded_rectangle([x0 - o, y0 - o, x1 + o, y1 + o], r + o, fill=OUT)
    d.rounded_rectangle(box, r, fill=fill)


def poly(d, pts, fill, o=O):
    d.polygon(pts, fill=fill, outline=OUT, width=o)


def limb(d, p1, p2, w, col, o=O):
    d.line([p1, p2], fill=OUT, width=w + 2 * o)
    for p in (p1, p2):
        d.ellipse([p[0] - w / 2 - o, p[1] - w / 2 - o, p[0] + w / 2 + o, p[1] + w / 2 + o], fill=OUT)
    d.line([p1, p2], fill=col, width=w)
    for p in (p1, p2):
        d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=col)


def pt(o, ang, L):
    a = math.radians(ang)
    return (o[0] + L * math.sin(a), o[1] + L * math.cos(a))


# ---------------- characters (sprite RGBA, digambar 2x lalu diperkecil) ----------------
@lru_cache(None)
def person(kind="rizky", la=20, ra=-20, ll=8, rl=-8, face="normal", bag=False, uniform=False, mouth="o"):
    """Sprite berdiri tegak. la/ra = sudut lengan dari bawah (derajat, + ke kanan), ll/rl = kaki."""
    S = 2
    child = kind == "child"
    w, h = (260, 420) if child else (360, 700)
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    o = O * S
    cx = w / 2 * S
    if child:
        hy, hr = 95 * S, 70 * S
        sh_y, hip_y, leg = 200 * S, 290 * S, 110 * S
        skin, top = SKIN_C, DRESS
    else:
        hy, hr = 120 * S, 82 * S
        sh_y, hip_y, leg = 255 * S, 450 * S, 220 * S
        skin, top = SKIN, (ORANGE if uniform else ((240, 240, 240) if kind == "official" else SHIRT))
    # legs
    for ang, x in ((ll, cx - 28 * S), (rl, cx + 28 * S)):
        p2 = pt((x, hip_y), ang, leg)
        limb(d, (x, hip_y), p2, (34 if child else 50) * S, skin if child else (PANTS if not uniform else (50, 50, 60)), o)
        ell(d, [p2[0] - 34 * S, p2[1] - 16 * S, p2[0] + 34 * S, p2[1] + 18 * S], (245, 245, 245) if not child else (250, 220, 90), o)
    # arms (behind body: left)
    alen = (95 if child else 175) * S
    p = pt((cx - 62 * S, sh_y + 20 * S), la, alen)
    limb(d, (cx - 62 * S, sh_y + 20 * S), p, (28 if child else 42) * S, skin, o)
    # body
    if child:
        poly(d, [(cx - 50 * S, sh_y - 20 * S), (cx + 50 * S, sh_y - 20 * S), (cx + 95 * S, hip_y + 20 * S), (cx - 95 * S, hip_y + 20 * S)], top, o)
    else:
        rr(d, [cx - 80 * S, sh_y - 30 * S, cx + 80 * S, hip_y + 20 * S], 40 * S, top, o)
        if uniform:
            d.rectangle([cx - 80 * S, sh_y + 120 * S, cx + 80 * S, sh_y + 140 * S], fill=(250, 230, 60))
            d.rectangle([cx - 80 * S, sh_y + 160 * S, cx + 80 * S, sh_y + 180 * S], fill=(220, 220, 220))
        if bag:
            rr(d, [cx - 70 * S, sh_y - 10 * S, cx - 30 * S, hip_y - 20 * S], 10 * S, (40, 40, 45), o)
    p = pt((cx + 62 * S, sh_y + 20 * S), ra, alen)
    limb(d, (cx + 62 * S, sh_y + 20 * S), p, (28 if child else 42) * S, skin, o)
    # head
    ell(d, [cx - hr * 0.92, hy - hr, cx + hr * 0.92, hy + hr], skin, o)
    if child:
        # rambut + kuncir
        d.pieslice([cx - hr * 0.95, hy - hr * 1.05, cx + hr * 0.95, hy + hr * 0.5], 180, 360, fill=HAIR, outline=OUT, width=o)
        for sx in (-1, 1):
            ell(d, [cx + sx * hr * 1.05 - 22 * S, hy - 20 * S, cx + sx * hr * 1.05 + 22 * S, hy + 30 * S], HAIR, o)
    elif kind == "official":
        rr(d, [cx - hr * 0.8, hy - hr * 1.25, cx + hr * 0.8, hy - hr * 0.55], 10 * S, HAIR, o)
    else:
        spikes = [(cx - hr, hy - hr * 0.2)]
        for k in range(7):
            x = cx - hr + k * hr * 2 / 6
            spikes += [(x + hr / 6, hy - hr * 1.25 - (k % 2) * 10 * S), (x + hr / 3, hy - hr * 0.75)]
        spikes += [(cx + hr, hy - hr * 0.2), (cx + hr * 0.9, hy - hr * 0.5), (cx - hr * 0.9, hy - hr * 0.5)]
        poly(d, spikes, HAIR, o)
    # face
    ey = hy + (5 if child else 0) * S
    er = (13 if child else 16) * S
    for sx in (-1, 1):
        ex = cx + sx * hr * 0.38
        if face == "closed":
            d.arc([ex - er, ey - er, ex + er, ey + er], 200, 340, fill=OUT, width=5 * S)
        else:
            big = 1.35 if face == "shock" else 1.0
            d.ellipse([ex - er * big, ey - er * 1.3 * big, ex + er * big, ey + er * 1.3 * big], fill=(255, 255, 255), outline=OUT, width=4 * S)
            d.ellipse([ex - er * 0.5, ey - er * 0.5, ex + er * 0.5, ey + er * 0.7], fill=OUT)
        # alis
        if face == "determined":
            d.line([(ex - sx * 20 * S, ey - 34 * S), (ex + sx * 14 * S, ey - 26 * S)], fill=OUT, width=7 * S)
        else:
            d.line([(ex - 16 * S, ey - 32 * S), (ex + 16 * S, ey - 34 * S)], fill=OUT, width=6 * S)
    my = hy + hr * 0.5
    if face == "smile" or mouth == "smile":
        d.arc([cx - 30 * S, my - 25 * S, cx + 30 * S, my + 15 * S], 20, 160, fill=OUT, width=6 * S)
    elif face == "shock" or mouth == "open":
        ell(d, [cx - 18 * S, my - 14 * S, cx + 18 * S, my + 22 * S], (120, 30, 40), 4 * S)
    else:
        d.line([(cx - 18 * S, my), (cx + 18 * S, my)], fill=OUT, width=6 * S)
    return im.resize((w, h), Image.LANCZOS)


@lru_cache(None)
def aru(scale=0.28):
    im = Image.open(f"{A}/maskot/aru-syal-bendera.png").convert("RGBA")
    return im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)


@lru_cache(None)
def logo():
    im = Image.open(f"{A}/brand/arunika-logo-putih.png").convert("RGBA")
    return im.resize((230, int(230 * im.height / im.width)), Image.LANCZOS)


def paste(base, spr, x, y, rot=0.0, sc=1.0, anchor="c"):
    if sc != 1.0:
        spr = spr.resize((max(1, int(spr.width * sc)), max(1, int(spr.height * sc))), Image.BILINEAR)
    if rot:
        spr = spr.rotate(rot, expand=True, resample=Image.BICUBIC)
    if anchor == "c":
        base.alpha_composite(spr, (int(x - spr.width / 2), int(y - spr.height / 2)))
    else:  # bottom-center
        base.alpha_composite(spr, (int(x - spr.width / 2), int(y - spr.height)))


# ---------------- backgrounds (1188 x 2112, kamera crop) ----------------
BW, BH = 1188, 2112


def grad(c1, c2, w=BW, h=BH):
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / h
        d.line([(0, y), (w, y)], fill=tuple(int(lerp(a, b, k)) for a, b in zip(c1, c2)))
    return im


@lru_cache(None)
def bg(name):
    if name == "street":
        im = grad((120, 140, 170), (170, 185, 200)); d = ImageDraw.Draw(im)
        for i, (x, w_, h_, col) in enumerate([(-20, 300, 520, (214, 170, 120)), (270, 330, 600, (150, 180, 160)), (590, 300, 480, (220, 200, 160)), (880, 330, 560, (180, 140, 150))]):
            y1 = 1150
            rr(d, [x, y1 - h_, x + w_, y1], 6, col)
            poly(d, [(x - 20, y1 - h_), (x + w_ / 2, y1 - h_ - 150), (x + w_ + 20, y1 - h_)], (160, 70, 60))
            rr(d, [x + 40, y1 - h_ + 80, x + 130, y1 - h_ + 190], 6, (90, 120, 150))
            rr(d, [x + w_ - 130, y1 - 230, x + w_ - 50, y1], 6, (110, 80, 60))
        rr(d, [-20, 1150, BW + 20, 1330], 0, (95, 95, 105))  # jalan
        for x in range(40, BW, 260):
            d.rectangle([x, 1232, x + 120, 1246], fill=(230, 230, 230))
        # drainase
        rr(d, [-20, 1400, BW + 20, BH + 20], 0, (88, 70, 50))
        d.rectangle([-20, 1330, BW + 20, 1400], fill=(150, 150, 150), outline=OUT, width=O)
        for k in range(14):
            y = 1480 + k * 45
            xa = random.Random(k).randint(-100, 700); d.arc([xa, y, xa + random.Random(k + 9).randint(200, 500), y + 40], 190, 350, fill=(130, 110, 80), width=6)
        # jembatan kecil tanpa pagar
        poly(d, [(380, 1380), (820, 1380), (840, 1440), (360, 1440)], (175, 175, 170))
        d.rectangle([360, 1440, 840, 1475], fill=(120, 120, 120), outline=OUT, width=O)
        # genangan
        for x, y in [(150, 1290), (700, 1300), (980, 1270)]:
            ell(d, [x - 90, y - 18, x + 90, y + 18], (150, 175, 205), 4)
        return im
    if name == "flood":
        im = grad((90, 80, 60), (130, 100, 60)); d = ImageDraw.Draw(im)
        for x, y, r in [(100, 500, 220), (900, 420, 260), (500, 300, 200)]:
            ell(d, [x - r, y - r, x + r, y + r], (90, 85, 80))
        d.rectangle([380, 0, 640, 900], fill=(200, 210, 210), outline=OUT, width=O)
        for k in range(30):
            y = 900 + k * 42
            rnd = random.Random(k)
            xa = rnd.randint(-300, 600); d.arc([xa, y, xa + rnd.randint(300, 800), y + 60], 190, 350, fill=(200, 170, 120), width=8)
        return im
    if name == "under":
        im = grad((25, 45, 70), (8, 14, 28)); d = ImageDraw.Draw(im)
        d.rectangle([-20, -20, BW + 20, 330], fill=(70, 72, 78), outline=OUT, width=O)  # plat jembatan
        for x in range(0, BW, 150):
            d.line([(x, 0), (x + 60, 320)], fill=(55, 57, 62), width=5)
        d.rectangle([-20, 330, BW + 20, 420], fill=(40, 60, 80))  # celah udara
        rr(d, [-40, 470, BW + 40, 530], 25, (150, 160, 170))  # pipa air
        for x in range(120, BW, 300):
            d.rectangle([x, 465, x + 28, 535], fill=(110, 120, 130), outline=OUT, width=4)
        return im
    if name == "house":
        im = grad((150, 170, 195), (200, 205, 210)); d = ImageDraw.Draw(im)
        rr(d, [-20, 300, BW + 20, 1500], 0, (226, 196, 150))
        rr(d, [700, 700, 980, 1500], 10, (120, 80, 55))
        ell(d, [930, 1080, 955, 1105], YEL, 3)
        rr(d, [120, 650, 480, 950], 10, (110, 150, 190))
        d.line([(300, 650), (300, 950)], fill=OUT, width=6); d.line([(120, 800), (480, 800)], fill=OUT, width=6)
        rr(d, [-20, 1500, BW + 20, BH + 20], 0, (110, 110, 115))
        return im
    if name == "bank":
        im = grad((150, 190, 225), (230, 225, 200)); d = ImageDraw.Draw(im)
        ell(d, [820, 220, 1050, 450], (255, 220, 120))
        rr(d, [-20, 1000, BW + 20, 1280], 0, (150, 150, 150))
        rr(d, [-20, 1280, BW + 20, BH + 20], 0, (95, 80, 60))
        return im
    if name == "stage":
        im = grad((40, 60, 110), (90, 110, 160)); d = ImageDraw.Draw(im)
        rr(d, [100, 380, 1088, 640], 20, (230, 60, 60))
        d.text((594, 510), "TERIMA KASIH, RIZKY", font=font(64), fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=OUT)
        rr(d, [-20, 1450, BW + 20, BH + 20], 0, (140, 90, 60))
        return im
    if name == "cream":
        return grad((255, 246, 232), (245, 232, 210))
    if name == "dark":
        return grad((14, 22, 51), (8, 12, 28))
    raise KeyError(name)


def drops(d, t, n=70, col=(200, 215, 235), seed=1, speed=1400):
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.uniform(0, BW); y0 = rnd.uniform(0, BH); v = rnd.uniform(0.8, 1.2) * speed
        y = (y0 + t * v) % BH
        d.line([(x, y), (x - 8, y + 40)], fill=col, width=4)


def particles(d, t, n=60, seed=3):
    rnd = random.Random(seed)
    for _ in range(n):
        x = (rnd.uniform(0, BW) + t * rnd.uniform(-20, 40)) % BW
        y = (rnd.uniform(400, BH) - t * rnd.uniform(10, 40)) % BH
        r = rnd.uniform(3, 9)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(90, 110, 120))


def bubbles(d, t, x0, y0, n=8, seed=5):
    rnd = random.Random(seed)
    for k in range(n):
        ph = (t * 0.9 + k / n) % 1
        x = x0 + math.sin(ph * 9 + k) * 25 + rnd.uniform(-30, 30)
        y = y0 - ph * 350
        r = 8 + 10 * rnd.random()
        d.ellipse([x - r, y - r, x + r, y + r], outline=(190, 220, 240), width=4)


def burst(d, x, y, txt, k, col=(255, 255, 255), size=110):
    if k <= 0:
        return
    sc = back(k)
    pts = []
    for i in range(16):
        r = (200 if i % 2 == 0 else 120) * sc
        a = i / 16 * 2 * math.pi
        pts.append((x + r * math.cos(a) * 1.4, y + r * math.sin(a)))
    poly(d, pts, YEL)
    d.text((x, y), txt, font=font(size * sc), fill=col, anchor="mm", stroke_width=8, stroke_fill=OUT)


def card(d, x, y, lines, k, w=560, bgc=(255, 255, 255), fg=NAVY, size=54):
    if k <= 0:
        return
    sc = back(k)
    h = (len(lines) * (size + 14) + 50) * sc
    ww = w * sc
    rr(d, [x - ww / 2, y - h / 2, x + ww / 2, y + h / 2], 26, bgc)
    for i, (txt, col) in enumerate(lines):
        d.text((x, y - h / 2 + 25 * sc + (i + 0.5) * (size + 14) * sc), txt, font=font(size * sc), fill=col or fg, anchor="mm")


# ---------------- shots ----------------
# (mulai, nama bg, zoom0, zoom1, pan dx0,dy0 -> dx1,dy1)
SHOTS = [
    (0.0, "jump"), (1.25, "flood"), (cs(5) - 0.15, "think"), (cs(9) - 0.25, "street"), (cs(13) - 0.2, "slip"),
    (cs(20) - 0.25, "house"), (cs(26) - 0.15, "under"), (cs(33) - 0.2, "found"), (cs(46) - 0.2, "hold"),
    (cs(55) - 0.25, "retry"), (cs(59) - 0.2, "surface"), (cs(64) - 0.2, "four"), (cs(69) - 0.15, "why"),
    (cs(73) - 0.2, "award"), (cs(80) - 0.15, "nenek"), (cs(83) - 0.25, "tips"), (cs(90) - 0.2, "callback"),
    (cs(97) - 0.2, "comment"),
]


def shot_at(t):
    cur = SHOTS[0]
    for i, s in enumerate(SHOTS):
        if t >= s[0]:
            cur = (i, s)
    i, (t0, nm) = cur
    t1 = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else TOTAL
    return i, nm, t0, t1


def cam(base, k, z0=1.0, z1=1.08, cx0=0.5, cy0=0.5, cx1=0.5, cy1=0.5, shake=0.0, t=0.0):
    """Crop base (BWxBH) dengan zoom & pan -> W x H."""
    z = lerp(z0, z1, ease(k) * 0.6 + k * 0.4)
    cw, ch = W / z * (BW / W) / 1.1, H / z * (BH / H) / 1.1
    cx = lerp(cx0, cx1, k) * BW + (math.sin(t * 37) * shake)
    cy = lerp(cy0, cy1, k) * BH + (math.cos(t * 41) * shake)
    x0 = clamp(cx - cw / 2, 0, BW - cw); y0 = clamp(cy - ch / 2, 0, BH - ch)
    return base.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)


def scene(t):
    i, nm, t0, t1 = shot_at(t)
    k = clamp((t - t0) / max(0.01, t1 - t0))
    lt = t - t0
    if nm == "jump":  # frame 0: terjun ke kolong gelap
        im = bg("under").copy(); d = ImageDraw.Draw(im)
        d.rectangle([-20, 330, BW + 20, 420], fill=(60, 90, 120))
        particles(d, t)
        paste(im, person("rizky", la=170, ra=-170, ll=10, rl=-25, face="determined"), 594, 600 + lt * 160, rot=-165, sc=0.95)
        for r in range(3):
            ell(d, [594 - 160 - r * 60, 560 - 20, 594 + 160 + r * 60, 560 + 20], (120, 170, 210), 3) if False else None
        bubbles(d, t, 594, 1450, 10)
        return cam(im, k, 1.15, 1.05, 0.5, 0.48, 0.5, 0.5, t=t)
    if nm == "flood":  # 2022, hanyut sendirian
        im = bg("flood").copy(); d = ImageDraw.Draw(im)
        x = 300 + lt * 140
        paste(im, person("rizky", la=160, ra=-150, face="shock"), x, 1150 + 30 * math.sin(lt * 5), rot=20 * math.sin(lt * 3), sc=0.95)
        d.rectangle([-20, 1250, BW + 20, BH + 20], fill=(140, 105, 60))
        for k2 in range(8):
            y = 1250 + k2 * 40
            xx = (k2 * 170 + lt * 400) % (BW + 300) - 300
            d.arc([xx, y - 10, xx + 380, y + 50], 190, 350, fill=(210, 180, 130), width=9)
        drops(d, t, 50, (220, 200, 170), 2)
        im = im.convert("RGB").convert("RGBA")
        sep = Image.new("RGBA", im.size, (120, 90, 50, 60)); im.alpha_composite(sep)
        d = ImageDraw.Draw(im)
        rr(d, [80, 380, 560, 490], 20, (255, 255, 255))
        d.text((320, 435), "2022 · SENDIRIAN", font=font(46), fill=NAVY, anchor="mm")
        return cam(im, k, 1.0, 1.12, 0.45, 0.55, 0.55, 0.55, shake=6, t=t)
    if nm == "think":  # kalau kamu jadi dia
        im = bg("street").copy(); d = ImageDraw.Draw(im)
        drops(d, t, 40)
        paste(im, person("rizky", la=10, ra=-10, face="normal"), 594, 1450, sc=1.25, anchor="b")
        burst_k = clamp((t - cs(7)) / 0.3)
        if burst_k > 0:
            card(d, 594, 440, [("BERANI MASUK", NAVY), ("AIR LAGI?", (200, 40, 40))], burst_k, w=620, size=70)
        return cam(im, k, 1.0, 1.12, 0.5, 0.5, 0.5, 0.47, t=t)
    if nm == "street":  # Palembang, hujan baru reda
        im = bg("street").copy(); d = ImageDraw.Draw(im)
        drops(d, t, 60 if t < cs(12) else 15)
        rr(d, [60, 230, 700, 350], 20, NAVY)
        d.text((380, 290), "PALEMBANG · 14 NOV", font=font(50), fill=(255, 255, 255), anchor="mm")
        if t > cs(12):
            card(d, 594, 1560, [("JEMBATAN TANPA PAGAR", (200, 40, 40))], clamp((t - cs(12)) / 0.3), w=760, size=50)
        return cam(im, k, 1.0, 1.1, 0.5, 0.45, 0.5, 0.62, t=t)
    if nm == "slip":  # anak main, terpeleset, hilang
        im = bg("street").copy(); d = ImageDraw.Draw(im)
        drops(d, t, 12)
        tsl = cs(17)  # "DIA TERPELESET…"
        tfall = tsl + 0.6
        if t < tsl:
            x = lerp(420, 640, clamp((t - t0) / (tsl - t0)))
            sw = 25 * math.sin(lt * 10)
            paste(im, person("child", la=sw, ra=-sw, ll=-sw, rl=sw, face="smile"), x, 1395, sc=0.9, anchor="b")
        elif t < tfall + 0.5:
            kk = clamp((t - tsl) / 1.1)
            paste(im, person("child", la=150, ra=-150, ll=30, rl=-40, face="shock"), 650 + kk * 120, 1280 + kk * kk * 420, rot=-70 * kk, sc=0.9)
            if t > tsl + 0.15:
                burst(d, 820, 1050, "LICIN!", clamp((t - tsl - 0.15) / 0.25), size=80)
        splash = clamp((t - tfall - 0.4) / 0.3)
        if splash > 0 and t < cs(18) + 1.4:
            burst(d, 760, 1560, "BYUR!", splash, size=120)
        if t > cs(18) + 0.5:
            for r in range(3):
                rr_ = 60 + r * 60 + (t - cs(18) - 0.5) * 80
                d.ellipse([760 - rr_ * 1.6, 1600 - rr_ * 0.3, 760 + rr_ * 1.6, 1600 + rr_ * 0.3], outline=(200, 190, 160), width=6)
        return cam(im, k, 1.2, 1.35, 0.5, 0.6, 0.6, 0.68, shake=8 if t > tfall else 0, t=t)
    if nm == "house":  # siap-siap kerja, lempar tas, terjun
        im = bg("house").copy(); d = ImageDraw.Draw(im)
        tth = cs(23)  # "TASNYA"
        tj = cs(25)  # "DIA TERJUN."
        if t < tth:
            paste(im, person("rizky", la=15, ra=-35, bag=True), 520, 1560, sc=1.25, anchor="b")
            if t > cs(21):
                card(d, 594, 420, [("SIAP BERANGKAT KERJA", NAVY)], clamp((t - cs(21)) / 0.3), w=740, size=50)
        elif t < tj:
            kk = clamp((t - tth) / 0.8)
            paste(im, person("rizky", la=10, ra=-160, face="determined"), 520, 1560, sc=1.25, anchor="b")
            rr(d, [600 + kk * 380, 900 - math.sin(kk * math.pi) * 300, 680 + kk * 380, 1010 - math.sin(kk * math.pi) * 300], 10, (40, 40, 45))
        else:
            kk = clamp((t - tj) / 0.6)
            paste(im, person("rizky", la=170, ra=-170, ll=15, rl=-15, face="determined"), 520 + kk * 300, 1300 + kk * 500, rot=-60 - kk * 60, sc=1.25)
            burst(d, 594, 700, "TERJUN!", clamp((t - tj) / 0.25), size=100)
        return cam(im, k, 1.05, 1.18, 0.45, 0.55, 0.55, 0.6, t=t)
    if nm == "under":  # gelap, keruh, menyelam, meraba
        im = bg("under").copy(); d = ImageDraw.Draw(im)
        particles(d, t, 90)
        x = 300 + lt * 60
        y = 1150 + 60 * math.sin(lt * 1.6)
        paste(im, person("rizky", la=150 + 20 * math.sin(lt * 4), ra=-110 + 25 * math.sin(lt * 4 + 1), ll=20 * math.sin(lt * 5), rl=-20 * math.sin(lt * 5), face="determined"), x, y, rot=-95, sc=1.0)
        bubbles(d, t, x + 120, y - 60, 6)
        if t > cs(31):  # meraba
            card(d, 860, 820, [("MERABA…", NAVY)], clamp((t - cs(31)) / 0.25), w=360, size=54)
        # gelap: vignette tebal
        vg = Image.new("L", im.size, 0); vd = ImageDraw.Draw(vg)
        vd.ellipse([x - 520, y - 520, x + 520, y + 520], fill=255)
        vg = vg.filter(ImageFilter.GaussianBlur(120))
        darkl = Image.new("RGBA", im.size, (4, 8, 16, 255)); darkl.putalpha(vg.point(lambda v: int((255 - v) * 0.85)))
        im.alpha_composite(darkl)
        return cam(im, k, 1.0, 1.1, 0.45, 0.55, 0.55, 0.55, t=t)
    if nm == "found":  # menyentuh rambut, masih hidup di pipa, tebak 7 menit
        im = bg("under").copy(); d = ImageDraw.Draw(im)
        particles(d, t, 50)
        # anak berpegangan ke pipa, kepala di celah udara
        paste(im, person("child", la=175, ra=-175, ll=10, rl=-10, face="shock" if t < cs(38) else "closed"), 640, 760, sc=0.95)
        rr(d, [-40, 470, BW + 40, 530], 25, (150, 160, 170))
        for xh in (600, 690):
            ell(d, [xh - 26, 470, xh + 26, 525], SKIN_C, 5)
        # tangan Rizky meraih dari bawah
        reach = ease(clamp((t - t0) / 1.2))
        if t > cs(33):
            r2 = ease(clamp((t - cs(33)) / 1.0)); limb(d, (330, 1150), (lerp(330, 560, r2), lerp(1150, 820, r2)), 46, SKIN)
        if cs(35) < t < cs(40):
            burst(d, 330, 1250, "RAMBUT!", clamp((t - cs(35)) / 0.25), size=80)
        if t > cs(40):  # coba tebak
            tg = cs(45)  # "7 MENIT."
            if t < tg:
                card(d, 594, 1250, [("BERTAHAN BERAPA LAMA?", NAVY), ("? MENIT", (200, 40, 40))], clamp((t - cs(40)) / 0.3), w=820, size=60)
            else:
                card(d, 594, 1250, [("±7 MENIT", (200, 40, 40)), ("PEGANG PIPA AIR", NAVY)], clamp((t - tg) / 0.3), w=700, size=60)
        return cam(im, k, 1.15, 1.25, 0.5, 0.45, 0.5, 0.5, t=t)
    if nm == "hold":  # jangan nangis, dek; percobaan 1 gagal
        im = bg("under").copy(); d = ImageDraw.Draw(im)
        particles(d, t, 50)
        tfail = cs(50)  # "TAPI"
        push = clamp((t - tfail) / 2.0) if t > tfail else 0
        x = 520 + push * 160 - (0 if t < tfail else 40 * math.sin((t - tfail) * 8) * (1 - push))
        paste(im, person("rizky", la=120, ra=-140, face="determined", mouth="open" if t < tfail else "o"), x, 1000, rot=-15, sc=1.05)
        paste(im, person("child", la=60, ra=-60, face="closed"), x + 130, 980, rot=-10, sc=0.8)
        if t < tfail:
            card(d, 594, 600, [("“JANGAN NANGIS, DEK.", NAVY), ("KITA PASTI KELUAR.”", NAVY)], clamp((t - t0) / 0.3), w=840, size=56)
        else:
            # panah arus
            for k2 in range(4):
                xx = (k2 * 320 + (t - tfail) * 500) % (BW + 200) - 200
                yy = 1350 + k2 * 70
                d.line([(xx, yy), (xx + 220, yy)], fill=(230, 70, 60), width=16)
                poly(d, [(xx + 220, yy - 30), (xx + 270, yy), (xx + 220, yy + 30)], (230, 70, 60), 4)
            card(d, 594, 600, [("PERCOBAAN 1", NAVY), ("GAGAL", (220, 40, 40))], clamp((t - tfail) / 0.3), w=560, size=64)
        return cam(im, k, 1.1, 1.2, 0.5, 0.5, 0.5, 0.5, shake=5 if t > tfail else 0, t=t)
    if nm == "retry":  # balik ke celah udara, ambil napas, coba lagi
        im = bg("under").copy(); d = ImageDraw.Draw(im)
        particles(d, t, 40)
        d.rectangle([-20, 330, BW + 20, 420], fill=(80, 120, 150))
        paste(im, person("rizky", la=170, ra=-170, face="closed" if t < cs(58) else "determined"), 520, 560, sc=0.95)
        paste(im, person("child", la=170, ra=-150, face="closed"), 700, 600, sc=0.7)
        if t > cs(57):
            burst(d, 594, 1250, "TARIK NAPAS…", clamp((t - cs(57)) / 0.3), size=64)
        if t > cs(58):
            card(d, 594, 1600, [("PERCOBAAN 2", NAVY)], clamp((t - cs(58)) / 0.3), w=560, size=64)
        return cam(im, k, 1.2, 1.05, 0.5, 0.35, 0.5, 0.45, t=t)
    if nm == "surface":  # keluar, warga menarik
        im = bg("bank").copy(); d = ImageDraw.Draw(im)
        cols = [(220, 90, 90), (90, 160, 110), (240, 190, 70), (120, 120, 200), (200, 120, 60)]
        for j, xx in enumerate([180, 360, 760, 940]):
            paste(im, person("rizky", la=40, ra=-160 if j % 2 else -40, face="smile" if t > cs(61) else "shock"), xx, 1010, sc=0.75, anchor="b")
        pull = ease(clamp((t - cs(61)) / 1.6))
        paste(im, person("rizky", la=170, ra=-150, face="smile"), 560, lerp(1700, 1250, pull), sc=0.9, rot=10)
        paste(im, person("child", la=170, ra=-170, face="closed" if pull < 0.6 else "smile"), 650, lerp(1550, 1050, pull), sc=0.8)
        for k2 in range(6):
            xx = (k2 * 220 + lt * 120) % (BW + 200) - 100
            d.arc([xx, 1300 + k2 * 60, xx + 260, 1350 + k2 * 60], 190, 350, fill=(140, 120, 90), width=7)
        if t > cs(60):
            burst(d, 594, 520, "SELAMAT!", clamp((t - cs(60)) / 0.25), size=100)
        return cam(im, k, 1.1, 1.0, 0.5, 0.55, 0.5, 0.5, t=t)
    if nm == "four":  # bukan yang pertama: 4x
        im = bg("cream").copy(); d = ImageDraw.Draw(im)
        labels = ["AIR TERJUN", "PAGARALAM 2025", "AWAL 2026", "PALEMBANG 14 NOV"]
        for j, lab in enumerate(labels):
            kk = clamp((t - (cs(66) + j * 0.35)) / 0.3) if j < 3 else clamp((t - t0) / 0.3)
            cx_ = 320 + (j % 2) * 550; cy_ = 760 + (j // 2) * 520
            if kk > 0:
                sc = back(kk)
                ell(d, [cx_ - 170 * sc, cy_ - 170 * sc, cx_ + 170 * sc, cy_ + 170 * sc], TOSKA if j < 3 else YEL)
                d.text((cx_, cy_ - 10), f"#{j + 1}", font=font(120 * sc), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=OUT)
                d.text((cx_, cy_ + 230 * sc), lab, font=font(40 * sc), fill=NAVY, anchor="mm")
        return cam(im, k, 1.0, 1.06, 0.5, 0.5, 0.5, 0.5, t=t)
    if nm == "why":  # kenapa? ingat rasanya sendirian (flashback)
        im = bg("flood").copy(); d = ImageDraw.Draw(im)
        d.rectangle([-20, 1250, BW + 20, BH + 20], fill=(140, 105, 60))
        paste(im, person("rizky", la=160, ra=-150, face="shock"), 594, 1150 + 20 * math.sin(lt * 4), rot=10 * math.sin(lt * 3), sc=1.0)
        im = im.convert("L").convert("RGBA")
        d = ImageDraw.Draw(im)
        rr(d, [80, 380, 640, 490], 20, (255, 255, 255))
        d.text((360, 435), "30 MENIT · SENDIRIAN", font=font(44), fill=NAVY, anchor="mm")
        return cam(im, k, 1.15, 1.3, 0.5, 0.55, 0.5, 0.55, shake=4, t=t)
    if nm == "award":  # seragam damkar + hadiah umrah
        im = bg("stage").copy(); d = ImageDraw.Draw(im)
        paste(im, person("rizky", la=10, ra=-20, face="smile", uniform=t > cs(77)), 420, 1470, sc=1.2, anchor="b")
        # tamu (pejabat, generik, tanpa wajah mirip)
        paste(im, person("official", la=60, ra=-10, face="smile"), 820, 1470, sc=1.1, anchor="b")
        if t > cs(76):
            card(d, 594, 820, [("SERAGAM DAMKAR", NAVY)], clamp((t - cs(76)) / 0.3), w=640, size=56)
        if t > cs(79):
            card(d, 594, 980, [("HADIAH UMRAH", (200, 40, 40))], clamp((t - cs(79)) / 0.3), w=640, size=56)
        return cam(im, k, 1.0, 1.1, 0.5, 0.55, 0.5, 0.58, t=t)
    if nm == "nenek":  # umrahnya untuk nenek
        im = bg("cream").copy(); d = ImageDraw.Draw(im)
        paste(im, person("rizky", la=10, ra=-100, face="smile", uniform=True), 380, 1450, sc=1.1, anchor="b")
        # nenek: kerudung + kebaya
        nim = person("rizky", la=20, ra=-60, face="smile").copy()
        nd = ImageDraw.Draw(nim)
        nd.pieslice([70, 20, 290, 260], 180, 360, fill=(120, 170, 150), outline=OUT, width=O)
        nd.rectangle([100, 230, 260, 450], fill=(170, 110, 140), outline=OUT, width=O)
        paste(im, nim, 820, 1450, sc=0.95, anchor="b")
        env_k = ease(clamp((t - cs(81)) / 0.8))
        rr(d, [lerp(500, 660, env_k), 900, lerp(700, 860, env_k), 1030], 12, (255, 255, 255))
        d.text((lerp(600, 760, env_k), 965), "UMRAH", font=font(40), fill=NAVY, anchor="mm")
        if t > cs(82):
            burst(d, 594, 520, "UNTUK NENEK", clamp((t - cs(82)) / 0.3), size=74)
        return cam(im, k, 1.15, 1.25, 0.5, 0.55, 0.5, 0.55, t=t)
    if nm == "tips":  # cek jembatan tanpa pagar
        im = bg("street").copy(); d = ImageDraw.Draw(im)
        # tanda bahaya
        d.rectangle([880, 1100, 900, 1390], fill=(120, 120, 120), outline=OUT, width=5)
        poly(d, [(890, 920), (1040, 1150), (740, 1150)], YEL)
        d.text((890, 1080), "!", font=font(130), fill=OUT, anchor="mm")
        paste(im, aru(0.42), 260, 1420, anchor="b")
        if t > cs(84):
            card(d, 594, 640, [("CEK JEMBATAN", NAVY), ("TANPA PAGAR", (200, 40, 40))], clamp((t - cs(84)) / 0.3), w=640, size=64)
        if t > cs(87):
            card(d, 594, 1600, [("JAUHKAN ANAK SETELAH HUJAN", NAVY)], clamp((t - cs(87)) / 0.3), w=900, size=48)
        return cam(im, k, 1.05, 1.15, 0.5, 0.55, 0.5, 0.6, t=t)
    if nm == "callback":  # dulu sendirian -> sekarang terjun duluan (split)
        im = bg("dark").copy(); d = ImageDraw.Draw(im)
        top = bg("flood").crop((0, 700, BW, 1750)).convert("L").convert("RGBA")
        im.alpha_composite(top, (0, 0))
        paste(im, person("rizky", la=160, ra=-150, face="shock"), 594, 560, sc=0.75, rot=10 * math.sin(lt * 3))
        bot = bg("under").crop((0, 200, BW, 1250))
        im.alpha_composite(bot, (0, 1060))
        dd = ImageDraw.Draw(im)
        dd.rectangle([-10, 1040, BW + 10, 1080], fill=YEL, outline=OUT, width=5)
        paste(im, person("rizky", la=170, ra=-170, face="determined", uniform=True), 594, 1600, rot=-150, sc=0.8)
        rr(dd, [60, 320, 420, 420], 18, (255, 255, 255)); dd.text((240, 370), "DULU", font=font(52), fill=NAVY, anchor="mm")
        if t > cs(93):
            rr(dd, [60, 1120, 520, 1220], 18, YEL); dd.text((290, 1170), "SEKARANG", font=font(52), fill=NAVY, anchor="mm")
        return cam(im, k, 1.0, 1.05, 0.5, 0.5, 0.5, 0.5, t=t)
    if nm == "comment":
        im = bg("street").copy(); d = ImageDraw.Draw(im)
        paste(im, aru(0.5), 594, 1420, anchor="b")
        card(d, 594, 640, [("ADA JEMBATAN TANPA", NAVY), ("PAGAR DI DEKATMU?", NAVY)], clamp((t - t0) / 0.3), w=860, size=58)
        if t > cs(101):
            card(d, 594, 880, [("TULIS DI KOMENTAR", (255, 255, 255))], clamp((t - cs(101)) / 0.3), w=700, bgc=NAVY, size=54)
        return cam(im, k, 1.05, 1.1, 0.5, 0.5, 0.5, 0.52, t=t)
    raise KeyError(nm)


# ---------------- overlay tetap (tidak ikut zoom) ----------------
@lru_cache(None)
def topband():
    im = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(260):
        d.line([(0, y), (W, y)], fill=(8, 12, 28, int(150 * (1 - y / 260))))
    return im


@lru_cache(None)
def botband():
    im = Image.new("RGBA", (W, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(700):
        d.line([(0, y), (W, y)], fill=(8, 12, 28, int(170 * (y / 700) ** 1.4)))
    return im


def wrap_caption(c):
    return c["text"]


@lru_cache(None)
def cap_img(text, keys, size=86):
    words = text.split()
    f = font(size)
    widths = [f.getlength(w + " ") for w in words]
    tw = sum(widths)
    im = Image.new("RGBA", (int(tw) + 60, size + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = 30
    for w_, ww in zip(words, widths):
        col = YEL if w_ in keys else (255, 255, 255)
        d.text((x, 30), w_, font=f, fill=col, stroke_width=9, stroke_fill=OUT)
        x += ww
    if im.width > W - 120:
        r = (W - 120) / im.width
        im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    return im


TITLE_END = cs(1)


@lru_cache(None)
def title_img():
    im = Image.new("RGBA", (W, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(520):
        d.line([(0, y), (W, y)], fill=(20, 33, 91, int(210 * min(1, y / 200))))
    d.text((W / 2, 200), "DIA TERJUN KE", font=font(104), fill=(255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=OUT)
    d.text((W / 2, 340), "KOLONG GELAP", font=font(128), fill=(255, 255, 255), anchor="mm", stroke_width=9, stroke_fill=OUT)
    # GELAP kuning: tulis ulang bagian kata kunci
    f = font(128); full = f.getlength("KOLONG GELAP"); xg = W / 2 - full / 2 + f.getlength("KOLONG ")
    d.text((xg, 340), "GELAP", font=f, fill=YEL, anchor="lm", stroke_width=9, stroke_fill=OUT)
    d.text((W / 2, 455), "KISAH NYATA · PALEMBANG", font=font(40, FM), fill=(220, 230, 255), anchor="mm")
    return im


def frame(t):
    im = scene(t).convert("RGBA")
    im.alpha_composite(topband(), (0, 0))
    im.alpha_composite(botband(), (0, H - 700))
    d = ImageDraw.Draw(im)
    # progress bar atas
    d.rectangle([0, 0, W, 12], fill=(255, 255, 255, 60))
    d.rectangle([0, 0, int(W * t / TOTAL), 12], fill=YEL)
    if t > 0.0:
        im.alpha_composite(logo(), (W - 230 - 50, 70))
    if t < TITLE_END:
        im.alpha_composite(title_img(), (0, 900))
        paste(im, aru(0.2), 930, 905, anchor="b")
    # follow kecil
    if 10.0 <= t < 15.0:
        a = clamp((t - 10) / 0.3) * clamp((15 - t) / 0.3)
        txt = "Follow buat kisah nyata berikutnya"
        f = font(36, FM)
        tw = f.getlength(txt)
        box = Image.new("RGBA", (int(tw) + 50, 66), (20, 33, 91, int(200 * a)))
        bd = ImageDraw.Draw(box); bd.text((25, 33), txt, font=f, fill=(255, 255, 255, int(255 * a)), anchor="lm")
        im.alpha_composite(box, (int(W / 2 - box.width / 2), 1240))
    # kartu sumber
    for (ta, tb, s) in [(cs(45), cs(47), "Sumber: GNFI · Popmama, Nov 2026"), (cs(66), cs(69), "Sumber: GNFI, Nov 2026"),
                        (cs(74), cs(82) + 1.5, "Sumber: GNFI, Nov 2026")]:
        if ta <= t < tb:
            f = font(28, FM); tw = f.getlength(s)
            box = Image.new("RGBA", (int(tw) + 36, 50), (255, 255, 255, 220))
            ImageDraw.Draw(box).text((18, 25), s, font=f, fill=NAVY, anchor="lm")
            im.alpha_composite(box, (int(W / 2 - box.width / 2), 1660))
    # caption
    if t >= TITLE_END:
        cur = None
        for c in TM:
            if c["start"] <= t:
                cur = c
        if cur and t < TM[-1]["end"] + 0.6:
            ci = cap_img(cur["text"], tuple(cur["keys"]))
            kk = clamp((t - cur["start"]) / 0.12)
            sc = 0.85 + 0.15 * back(kk)
            paste(im, ci, W / 2, 1500, sc=sc)
    return im.convert("RGB")


def events():
    ev = []
    for t0, nm in SHOTS[1:]:
        ev.append({"t": t0, "sfx": "whoosh", "gain": 0.25})
    ev += [{"t": cs(17) + 1.0, "sfx": "splash", "gain": 0.55}, {"t": cs(25) + 0.3, "sfx": "splash", "gain": 0.55},
           {"t": cs(35), "sfx": "pop", "gain": 0.3}, {"t": cs(45), "sfx": "ding", "gain": 0.35},
           {"t": cs(50), "sfx": "thud", "gain": 0.4}, {"t": cs(60), "sfx": "ding", "gain": 0.4},
           {"t": cs(68), "sfx": "ding", "gain": 0.35}, {"t": cs(82), "sfx": "pop", "gain": 0.3}]
    json.dump(ev, open("events.json", "w"))
    print(len(ev), "events")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "events":
        events()
    elif cmd == "stills":
        ts = [float(x) for x in sys.argv[2].split(",")]
        ims = [frame(t).resize((360, 640)) for t in ts]
        cols = 5
        rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 360, rows * 680), (255, 255, 255))
        sd = ImageDraw.Draw(sheet)
        for i, (t, im) in enumerate(zip(ts, ims)):
            sheet.paste(im, ((i % cols) * 360, (i // cols) * 680))
            sd.text(((i % cols) * 360 + 10, (i // cols) * 680 + 645), f"{t:.1f}s", font=font(26), fill=(0, 0, 0))
        sheet.save(sys.argv[3] if len(sys.argv) > 3 else "sheet.png")
    elif cmd == "frame":
        frame(float(sys.argv[2])).save(sys.argv[3])
    elif cmd == "video":
        out, a, b = sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
        p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        n0, n1 = int(round(a * FPS)), int(round(b * FPS))
        for n in range(n0, n1):
            p.stdin.write(frame(n / FPS).tobytes())
        p.stdin.close(); p.wait()
