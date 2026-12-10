"""ARN-73 "THR cuma ada di Indonesia?" (11 Des 2026): waktu chunk subtitle dari jeda VO nyata
(ffmpeg silencedetect n=-30dB d=0.12 pada vo.wav, 52,72 dtk; bicara berakhir 52,44). TANPA Scribe.
Jeda < 0,2 dtk di tengah frasa digabung. Output: timing.json (waktu audio VO, tanpa LEAD). Field "seg" = indeks segmen.
Jalankan dari pagi/build_thr: python3 ../align_thr.py"""
import json, re

SEGS = [(0.000, 1.080), (1.514, 2.874), (3.455, 3.897), (4.282, 5.439),        # 0-3   A1 hook + coba tebak
        (5.964, 7.155), (7.336, 8.930), (9.415, 10.363),                       # 4-6   A2 teman kantor
        (10.868, 12.107), (12.383, 15.100),                                    # 7-8   A3 Permenaker
        (15.446, 16.378), (16.746, 18.346), (18.629, 19.451), (19.712, 21.643),  # 9-12 A4 kartu simpan
        (21.898, 25.277),                                                      # 13    A5 H-7
        (25.613, 28.011), (28.309, 29.467), (29.809, 30.333),                  # 14-16 A6 koper
        (30.736, 31.681), (31.869, 32.573), (32.872, 33.253), (33.529, 35.693),  # 17-20 A7 Filipina (jawaban)
        (35.999, 37.689), (37.917, 40.264), (40.570, 41.886),                  # 21-23 A8 gaji ke-13
        (42.097, 43.497), (43.669, 45.886),                                    # 24-25 A9 24 Des
        (46.181, 48.512), (48.834, 50.071), (50.356, 51.031), (51.245, 51.744), (51.972, 52.440)]  # 26-30 A10

# per segmen: (teks layar, kata yang diucapkan, kata kunci kuning) -- 1 baris pendek, maks 1 kata kunci (PRB-37)
CHUNKS = [
    [("THR-MU CAIR", "te ha er mu cair", ["CAIR"])],
    [("CUMA ORANG INDONESIA", "cuma orang indonesia", ["INDONESIA"]), ("YANG DAPAT?", "yang dapat", ["DAPAT?"])],
    [("COBA TEBAK,", "coba tebak", ["TEBAK,"])],
    [("NEGARA LAIN", "negara lain", ["LAIN"]), ("PUNYA JUGA?", "punya juga", ["JUGA?"])],
    [("TIAP MAU HARI RAYA,", "tiap mau hari raya", ["RAYA,"])],
    [("PASTI ADA TEMAN KANTOR", "pasti ada teman kantor", ["KANTOR"]), ("YANG NANYA:", "yang nanya", [])],
    [("\"THR UDAH CAIR?\"", "te ha er udah cair", ["CAIR?\""])],
    [("DIA MEMANG", "dia memang", []), ("BERHAK NANYA.", "berhak nanya", ["BERHAK"])],
    [("ATURANNYA PERMENAKER", "aturannya permenaker", ["PERMENAKER"]),
     ("NO. 6 TAHUN 2016.", "enam tahun dua ribu enam belas", ["2016."])],
    [("KERJA SETAHUN LEBIH?", "kerja setahun lebih", ["SETAHUN"])],
    [("THR-MU", "te ha er mu", []), ("1 BULAN UPAH.", "satu bulan upah", ["BULAN"])],
    [("BARU SEBULAN?", "baru sebulan", ["SEBULAN?"])],
    [("TETAP DAPAT,", "tetap dapat", ["DAPAT,"]), ("DIHITUNG SEBAGIAN.", "dihitung sebagian", ["SEBAGIAN."])],
    [("DAN CAIRNYA", "dan cairnya", []), ("PALING LAMBAT", "paling lambat", ["LAMBAT"]),
     ("7 HARI SEBELUM", "tujuh hari sebelum", ["7"]), ("HARI RAYAMU.", "hari rayamu", [])],
    [("TAPI KALAU KAMU KERJA", "tapi kalau kamu kerja", []), ("DI NEGARA TETANGGA,", "di negara tetangga", ["TETANGGA,"])],
    [("SEBULAN GAJI INI IKUT,", "sebulan gaji ini ikut", ["IKUT,"])],
    [("ATAU HILANG?", "atau hilang", ["HILANG?"])],
    [("KALAU KE FILIPINA:", "kalau ke filipina", ["FILIPINA:"])],
    [("TETAP DAPAT.", "tetap dapat", ["DAPAT."])],
    [("WAJIB,", "wajib", ["WAJIB,"])],
    [("SEJAK 1975.", "sejak seribu sembilan ratus tujuh puluh lima", ["1975."])],
    [("NAMANYA", "namanya", []), ("GAJI KETIGA BELAS:", "gaji ketiga belas", ["KETIGA"])],
    [("MINIMAL 1/12", "minimal seperdua belas", ["1/12"]), ("GAJI POKOK SETAHUN.", "gaji pokok setahun", ["POKOK"])],
    [("YA, SEBULAN GAJI.", "ya sebulan gaji", ["SEBULAN"])],
    [("TAPI NGGAK NUNGGU", "tapi nggak nunggu", ["NGGAK"]), ("HARI RAYA:", "hari raya", [])],
    [("CAIR PALING LAMBAT", "cair paling lambat", []), ("24 DESEMBER.", "dua puluh empat desember", ["24"])],
    [("JADI, ITU CUMA", "jadi itu cuma", []), ("BONUS AKHIR TAHUN…", "bonus akhir tahun", ["BONUS"])],
    [("ATAU THR JUGA?", "atau te ha er juga", ["THR"])],
    [("MENURUTMU:", "menurutmu", [])],
    [("SAMA,", "sama", ["SAMA,"])],
    [("ATAU BEDA?", "atau beda", ["BEDA?"])],
]
assert len(SEGS) == len(CHUNKS)
for ch in CHUNKS:
    for disp, _, keys in ch:
        for k in keys: assert k in disp.split(), (disp, k)


def syl(word):
    return max(1, len(re.findall(r"[aiueo]+", word.lower())))


out = []
for si, ((s, e), chunks) in enumerate(zip(SEGS, CHUNKS)):
    weights = [sum(syl(w) + 0.4 for w in sp.split()) for _, sp, _ in chunks]
    tot = sum(weights); t = s
    for (disp, sp, keys), wgt in zip(chunks, weights):
        d = (e - s) * wgt / tot
        out.append({"text": disp, "keys": keys, "seg": si, "start": round(t, 3), "end": round(t + d, 3)})
        t += d

json.dump(out, open("timing.json", "w"), ensure_ascii=False, indent=1)
print(len(out), "chunk")
for i, c in enumerate(out): print(i, c["seg"], c["start"], c["end"], c["text"])
