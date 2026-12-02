"""Render ilustrasi (gambar AI) + Ken Burns + overlay toon. Pakai helper dari toon.py."""
import os, sys, math, subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import toon as T
from toon import W, H, FPS, cs, clamp, ease, back, card, burst, paste, aru, logo, cap_img, title_img, topband, botband, font, FM, NAVY, YEL, OUT, rr

TOTAL = float(os.environ.get("TOTAL", "86.0"))
T.TOTAL = TOTAL
BW, BH = 1188, 2112


@lru_cache(None)
def img(name, mode=""):
    im = Image.open(f"img/{name}.png").convert("RGB")
    # isi 9:16 penuh
    r = max(BW / im.width, BH / im.height)
    im = im.resize((int(im.width * r + 1), int(im.height * r + 1)), Image.LANCZOS)
    x0 = (im.width - BW) // 2; y0 = (im.height - BH) // 2
    im = im.crop((x0, y0, x0 + BW, y0 + BH))
    if mode == "gray":
        im = ImageEnhance.Color(im).enhance(0.0); im = ImageEnhance.Brightness(im).enhance(0.8)
    if mode == "dim":
        im = im.filter(ImageFilter.GaussianBlur(6)); im = ImageEnhance.Brightness(im).enhance(0.75)
    return im.convert("RGBA")


# (mulai, gambar, mode, z0, z1, cx0, cy0, cx1, cy1, shake)
SH = [
    (0.0, "s01", "", 1.15, 1.0, .5, .45, .5, .5, 0),
    (1.25, "s02", "", 1.0, 1.15, .5, .55, .5, .45, 4),
    (cs(5) - .15, "s03", "", 1.0, 1.12, .5, .4, .5, .45, 0),
    (cs(9) - .25, "s04", "", 1.1, 1.0, .5, .4, .5, .6, 0),
    (cs(13) - .2, "s04", "", 1.15, 1.35, .5, .6, .5, .7, 0),
    (cs(20) - .25, "s06", "", 1.12, 1.0, .45, .5, .55, .5, 0),
    (cs(26) - .15, "s07", "", 1.0, 1.15, .5, .5, .55, .45, 0),
    (cs(33) - .2, "s09", "", 1.6, 1.35, .62, .62, .6, .58, 0),
    (cs(46) - .2, "s09", "", 1.0, 1.15, .5, .5, .5, .42, 0),
    (cs(50) - .2, "s10", "", 1.05, 1.2, .5, .5, .5, .5, 6),
    (cs(59) - .25, "s11", "", 1.3, 1.12, .5, .55, .5, .5, 0),
    (cs(64) - .2, "s11", "dim", 1.12, 1.16, .5, .5, .5, .5, 0),
    (cs(69) - .15, "s02", "gray", 1.1, 1.25, .5, .5, .5, .45, 3),
    (cs(73) - .2, "s12", "", 1.0, 1.12, .5, .55, .5, .45, 0),
    (cs(80) - .15, "s13", "", 1.15, 1.0, .5, .45, .5, .5, 0),
    (cs(83) - .25, "s04", "", 1.0, 1.12, .5, .6, .5, .5, 0),
    (cs(90) - .15, "split", "", 1.0, 1.04, .5, .5, .5, .5, 0),
    (cs(97) - .2, "s04", "dim", 1.0, 1.05, .5, .5, .5, .5, 0),
]


def shot(t):
    i = 0
    for k, s in enumerate(SH):
        if t >= s[0]:
            i = k
    t1 = SH[i + 1][0] if i + 1 < len(SH) else TOTAL
    return i, SH[i], t1


def camera(base, k, z0, z1, cx0, cy0, cx1, cy1, shake, t):
    z = z0 + (z1 - z0) * (ease(k) * 0.5 + k * 0.5)
    cw, ch = BW / z, BH / z
    cx = (cx0 + (cx1 - cx0) * k) * BW + math.sin(t * 31) * shake
    cy = (cy0 + (cy1 - cy0) * k) * BH + math.cos(t * 37) * shake
    x0 = clamp(cx - cw / 2, 0, BW - cw); y0 = clamp(cy - ch / 2, 0, BH - ch)
    return base.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)


@lru_cache(None)
def split_img():
    a = img("s02", "gray"); b = img("s01")
    im = Image.new("RGBA", (BW, BH))
    im.alpha_composite(a.crop((0, 500, BW, 500 + BH // 2)), (0, 0))
    im.alpha_composite(b.crop((0, 600, BW, 600 + BH // 2)), (0, BH // 2))
    d = ImageDraw.Draw(im)
    d.rectangle([0, BH // 2 - 10, BW, BH // 2 + 10], fill=YEL)
    return im


def scene(t):
    i, (t0, nm, mode, z0, z1, cx0, cy0, cx1, cy1, sh), t1 = shot(t)
    k = clamp((t - t0) / max(.01, t1 - t0))
    base = split_img() if nm == "split" else img(nm, mode)
    fr = camera(base, k, z0, z1, cx0, cy0, cx1, cy1, sh, t)
    # flash putih tipis saat ganti adegan
    if i > 0 and t - t0 < 0.12:
        fr = Image.blend(fr, Image.new("RGBA", fr.size, (255, 255, 255, 255)), 0.35 * (1 - (t - t0) / 0.12))
    return fr, i, t0


def overlays(im, t, i, t0):
    d = ImageDraw.Draw(im)
    nm = SH[i][1]; mode = SH[i][2]
    if nm == "s02" and mode == "" and t < cs(5):
        rr(d, [60, 330, 470, 420], 18, (255, 255, 255)); d.text((265, 375), "2022 · SENDIRIAN", font=font(40), fill=NAVY, anchor="mm")
    if nm == "s03" and t > cs(7):
        card(d, 540, 470, [("BERANI MASUK", NAVY), ("AIR LAGI?", (200, 40, 40))], clamp((t - cs(7)) / .3), w=600, size=66)
    if i == 3:
        rr(d, [60, 330, 640, 420], 18, NAVY); d.text((350, 375), "PALEMBANG · 14 NOV", font=font(44), fill=(255, 255, 255), anchor="mm")
    if i == 4 and cs(18) - .2 < t < cs(20):
        burst(d, 760, 900, "BYUR!", clamp((t - cs(18) + .2) / .25), size=110)
    if nm == "s06" and t > cs(25):
        burst(d, 540, 620, "TERJUN!", clamp((t - cs(25)) / .25), size=96)
    if i == 7:
        if cs(35) < t < cs(40):
            burst(d, 300, 1050, "RAMBUT!", clamp((t - cs(35)) / .25), size=76)
        if t > cs(40):
            tg = cs(45)
            if t < tg:
                card(d, 540, 520, [("BERTAHAN BERAPA LAMA?", NAVY), ("? MENIT", (200, 40, 40))], clamp((t - cs(40)) / .3), w=780, size=58)
            else:
                card(d, 540, 520, [("±7 MENIT", (200, 40, 40)), ("PEGANG PIPA AIR", NAVY)], clamp((t - tg) / .3), w=640, size=58)
    if i == 8:
        card(d, 540, 470, [("“JANGAN NANGIS, DEK.", NAVY), ("KITA PASTI KELUAR.”", NAVY)], clamp((t - t0) / .3), w=800, size=52)
    if nm == "s10":
        if t < cs(55):
            card(d, 540, 470, [("PERCOBAAN 1", NAVY), ("GAGAL", (220, 40, 40))], clamp((t - cs(50)) / .3), w=520, size=60)
        else:
            card(d, 540, 470, [("AMBIL NAPAS…", NAVY), ("PERCOBAAN 2", (20, 140, 90))], clamp((t - cs(55)) / .3), w=560, size=60)
    if nm == "s11" and mode == "" and t > cs(60):
        burst(d, 540, 560, "SELAMAT!", clamp((t - cs(60)) / .25), size=96)
    if nm == "s11" and mode == "dim":
        labels = ["AIR TERJUN", "PAGARALAM 2025", "AWAL 2026", "PALEMBANG 14 NOV"]
        for j, lab in enumerate(labels):
            kk = clamp((t - (cs(66) + j * .35)) / .3) if j < 3 else clamp((t - t0) / .3)
            cx_ = 300 + (j % 2) * 480; cy_ = 640 + (j // 2) * 480
            if kk > 0:
                sc = back(kk)
                T.ell(d, [cx_ - 150 * sc, cy_ - 150 * sc, cx_ + 150 * sc, cy_ + 150 * sc], T.TOSKA if j < 3 else YEL)
                d.text((cx_, cy_), f"#{j + 1}", font=font(110 * sc), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=OUT)
                d.text((cx_, cy_ + 205 * sc), lab, font=font(38 * sc), fill=(255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=OUT)
    if nm == "s02" and mode == "gray":
        rr(d, [60, 330, 560, 420], 18, (255, 255, 255)); d.text((310, 375), "30 MENIT · SENDIRIAN", font=font(40), fill=NAVY, anchor="mm")
    if nm == "s12":
        if t > cs(76):
            card(d, 540, 470, [("SERAGAM DAMKAR", NAVY)], clamp((t - cs(76)) / .3), w=600, size=54)
        if t > cs(79):
            card(d, 540, 600, [("HADIAH UMRAH", (200, 40, 40))], clamp((t - cs(79)) / .3), w=600, size=54)
    if nm == "s13" and t > cs(82):
        burst(d, 540, 560, "UNTUK NENEK", clamp((t - cs(82)) / .3), size=70)
    if nm == "s04" and i == 15:
        if t > cs(84):
            card(d, 540, 470, [("CEK JEMBATAN", NAVY), ("TANPA PAGAR", (200, 40, 40))], clamp((t - cs(84)) / .3), w=600, size=62)
        if t > cs(87):
            card(d, 540, 1180, [("JAUHKAN ANAK SETELAH HUJAN", NAVY)], clamp((t - cs(87)) / .3), w=880, size=46)
        paste(im, aru(0.3), 170, 1330, anchor="b")
    if nm == "split":
        rr(d, [50, 300, 340, 390], 16, (255, 255, 255)); d.text((195, 345), "DULU", font=font(48), fill=NAVY, anchor="mm")
        if t > cs(93):
            rr(d, [50, 990, 470, 1080], 16, YEL); d.text((260, 1035), "SEKARANG", font=font(48), fill=NAVY, anchor="mm")
    if nm == "s04" and mode == "dim":
        paste(im, aru(0.48), 540, 1360, anchor="b")
        card(d, 540, 470, [("ADA JEMBATAN TANPA", NAVY), ("PAGAR DI DEKATMU?", NAVY)], clamp((t - t0) / .3), w=840, size=56)
        if t > cs(101):
            card(d, 540, 700, [("TULIS DI KOMENTAR", (255, 255, 255))], clamp((t - cs(101)) / .3), w=680, bgc=NAVY, size=52)


def frame(t):
    fr, i, t0 = scene(t)
    im = fr.convert("RGBA")
    im.alpha_composite(topband(), (0, 0))
    im.alpha_composite(botband(), (0, H - 700))
    overlays(im, t, i, t0)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 12], fill=(255, 255, 255, 60))
    d.rectangle([0, 0, int(W * t / TOTAL), 12], fill=YEL)
    im.alpha_composite(logo(), (W - 280, 70))
    if t < T.TITLE_END:
        im.alpha_composite(title_img(), (0, 900))
        paste(im, aru(0.2), 930, 905, anchor="b")
    if 10.0 <= t < 15.0:
        a = clamp((t - 10) / .3) * clamp((15 - t) / .3)
        txt = "Follow buat kisah nyata berikutnya"; f = font(36, FM); tw = f.getlength(txt)
        box = Image.new("RGBA", (int(tw) + 50, 66), (20, 33, 91, int(200 * a)))
        ImageDraw.Draw(box).text((25, 33), txt, font=f, fill=(255, 255, 255, int(255 * a)), anchor="lm")
        im.alpha_composite(box, (int(W / 2 - box.width / 2), 1240))
    for ta, tb, s in [(cs(45), cs(47), "Sumber: GNFI · Popmama, Nov 2026"), (cs(65), cs(69), "Sumber: GNFI, Nov 2026"),
                      (cs(74), cs(83) - 0.3, "Sumber: GNFI, Nov 2026")]:
        if ta <= t < tb:
            f = font(28, FM); tw = f.getlength(s)
            box = Image.new("RGBA", (int(tw) + 36, 50), (255, 255, 255, 220))
            ImageDraw.Draw(box).text((18, 25), s, font=f, fill=NAVY, anchor="lm")
            im.alpha_composite(box, (int(W / 2 - box.width / 2), 1660))
    if t >= T.TITLE_END:
        cur = None
        for c in T.TM:
            if c["start"] <= t:
                cur = c
        if cur and t < T.TM[-1]["end"] + 0.6:
            ci = cap_img(cur["text"], tuple(cur["keys"]))
            kk = clamp((t - cur["start"]) / .12)
            paste(im, ci, W / 2, 1500, sc=0.85 + 0.15 * back(kk))
    return im.convert("RGB")



def events():
    import json
    ev = [{"t": s[0], "sfx": "whoosh", "gain": 0.22} for s in SH[1:]]
    ev += [{"t": cs(17) + 0.8, "sfx": "splash", "gain": 0.55}, {"t": cs(25) + 0.3, "sfx": "splash", "gain": 0.5},
           {"t": cs(35), "sfx": "pop", "gain": 0.3}, {"t": cs(45), "sfx": "ding", "gain": 0.35}, {"t": cs(50), "sfx": "thud", "gain": 0.4},
           {"t": cs(60), "sfx": "ding", "gain": 0.4}, {"t": cs(68), "sfx": "ding", "gain": 0.35}, {"t": cs(82), "sfx": "pop", "gain": 0.3}]
    json.dump(ev, open("events.json", "w"))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "events":
        events()
    elif cmd == "stills":
        ts = [float(x) for x in sys.argv[2].split(",")]
        ims = [frame(t).resize((300, 533)) for t in ts]
        cols = 6; rows = (len(ims) + cols - 1) // cols
        sh = Image.new("RGB", (cols * 300, rows * 560), (255, 255, 255)); sd = ImageDraw.Draw(sh)
        for j, (t, im) in enumerate(zip(ts, ims)):
            sh.paste(im, ((j % cols) * 300, (j // cols) * 560)); sd.text(((j % cols) * 300 + 8, (j // cols) * 560 + 535), f"{t:.1f}s", font=font(22), fill=(0, 0, 0))
        sh.save(sys.argv[3])
    elif cmd == "video":
        out, a, b = sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
        p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for n in range(int(round(a * FPS)), int(round(b * FPS))):
            p.stdin.write(frame(n / FPS).tobytes())
        p.stdin.close(); p.wait()
