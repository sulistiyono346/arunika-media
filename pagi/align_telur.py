"""ARN-72 "Telur SEGAR: tenggelam atau mengapung?" (reel pendek VO, 9 Des 2026): waktu chunk subtitle
dari jeda VO nyata (ffmpeg silencedetect n=-30dB d=0.12 pada vo.wav, 20,51 dtk; bicara berakhir 20,14). TANPA Scribe.
Output: timing.json (waktu audio VO, tanpa LEAD). Field "seg" = indeks segmen.
Jalankan dari pagi/build_telur: python3 ../align_telur.py"""
import json, re

SEGS = [(0.000, 1.311), (1.811, 2.487),                     # 0-1  A1 hook
        (3.068, 3.995), (4.522, 4.988),                     # 2-3  A2 cemplung + coba tebak
        (5.523, 6.703), (6.922, 7.663),                     # 4-5  A3 pertanyaan
        (8.242, 9.487), (9.668, 10.362),                    # 6-7  A4 rebah / naik
        (10.903, 12.049), (12.353, 12.957), (13.294, 13.814),  # 8-10 A4 kunci, tiga, dua
        (14.306, 15.478), (15.866, 16.733),                 # 11-12 A5 jawaban
        (17.218, 17.850), (18.324, 19.111), (19.318, 20.140)]  # 13-15 A6

CHUNKS = [
    [("KAMU MAU GORENG TELUR.", "kamu mau goreng telur", ["TELUR."])],
    [("MASIH BAGUS NGGAK?", "masih bagus nggak", ["BAGUS"])],
    [("CEMPLUNGKAN KE AIR.", "cemplungkan ke air", ["AIR."])],
    [("COBA TEBAK:", "coba tebak", ["TEBAK:"])],
    [("YANG SEGAR TENGGELAM,", "yang segar tenggelam", ["SEGAR"])],
    [("ATAU MENGAPUNG?", "atau mengapung", ["MENGAPUNG?"])],
    [("SATU REBAH DI DASAR,", "satu rebah di dasar", ["REBAH"])],
    [("SATU NAIK.", "satu naik", ["NAIK."])],
    [("KUNCI JAWABANMU…", "kunci jawabanmu", ["JAWABANMU…"])],
    [("TIGA,", "tiga", ["TIGA,"])],
    [("DUA…", "dua", ["DUA…"])],
    [("YANG TENGGELAM REBAH:", "yang tenggelam rebah", ["TENGGELAM"])],
    [("ITU YANG SEGAR.", "itu yang segar", ["SEGAR."])],
    [("YANG MENGAPUNG?", "yang mengapung", ["MENGAPUNG?"])],
    [("SUDAH TUA,", "sudah tua", ["TUA,"])],
    [("BELUM TENTU BUSUK.", "belum tentu busuk", ["BUSUK."])],
]
assert len(SEGS) == len(CHUNKS)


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
