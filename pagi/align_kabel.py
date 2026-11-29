"""ARN-67 "Kok kabel charger selalu putus di ujungnya?": waktu chunk subtitle dari jeda VO nyata
(ffmpeg silencedetect n=-30dB d=0.12 pada vo.wav, 65,88 dtk; bicara berakhir 65,57). TANPA Scribe.
Jeda < 0,2 dtk di tengah frasa digabung (2,06-2,20 / 27,34-27,50).
Output: timing.json (waktu audio VO, tanpa LEAD). Field "seg" = indeks segmen (penanda adegan).
Jalankan dari folder kerja (pagi/build_kabel): python3 ../align_kabel.py"""
import json, re

SEGS = [(0.000, 1.102), (1.485, 2.906), (3.484, 3.926), (4.408, 6.108),          # 0-3   A1 hook + coba tebak
        (6.437, 7.092), (7.649, 9.469), (9.841, 11.325),                         # 4-6   A2 leher
        (11.921, 13.710), (14.296, 14.715), (15.184, 17.083), (17.305, 18.252),  # 7-10  A3 kebiasaan 1
        (18.782, 19.186), (19.596, 22.732),                                      # 11-12 A4 kebiasaan 2
        (23.309, 23.709), (24.142, 25.693), (26.287, 28.330),                    # 13-15 A5 kebiasaan 3 + kartu simpan
        (28.738, 29.506), (30.017, 31.049),                                      # 16-17 A5b leher itu, kenapa?
        (31.435, 33.245), (33.457, 34.833), (35.298, 37.170),                    # 18-20 A6 kaku vs lentur
        (37.645, 40.300), (40.769, 41.849), (42.197, 43.109),                    # 21-23 A7 tembaga + klip
        (43.667, 44.072), (44.564, 44.829), (45.395, 46.276), (46.663, 48.577), (49.037, 49.869),  # 24-28 A8
        (50.282, 51.995), (52.431, 54.809),                                      # 29-30 A9 murah vs bagus
        (55.278, 55.902), (56.192, 57.268), (57.712, 59.033), (59.374, 61.436),  # 31-34 A10 cabut dari kepala
        (61.898, 62.744), (63.175, 64.392), (64.774, 65.573)]                    # 35-37 A11

# per segmen: (teks layar, kata yang diucapkan, kata kunci kuning) -- 1 baris pendek, 1 kata kunci (PRB-37)
CHUNKS = [
    [("KAMU CABUT CHARGER,", "kamu cabut charger", ["CHARGER,"])],
    [("UJUNGNYA PENUH SELOTIP.", "ujungnya penuh selotip", ["SELOTIP."])],
    [("COBA TEBAK,", "coba tebak", ["TEBAK,"])],
    [("KENAPA PUTUSNYA", "kenapa putusnya", ["PUTUSNYA"]), ("SELALU DI UJUNG?", "selalu di ujung", ["UJUNG?"])],
    [("BUKAN DI TENGAH.", "bukan di tengah", ["TENGAH."])],
    [("HAMPIR SELALU", "hampir selalu", []), ("PERSIS DI LEHER,", "persis di leher", ["LEHER,"])],
    [("TEMPAT KABEL MASUK", "tempat kabel masuk", ["MASUK"]), ("KE COLOKAN.", "ke colokan", ["COLOKAN."])],
    [("PETUNJUKNYA ADA", "petunjuknya ada", ["PETUNJUKNYA"]), ("DI KEBIASAANMU.", "di kebiasaanmu", ["KEBIASAANMU."])],
    [("SATU:", "satu", ["SATU:"])],
    [("KAMU MENCABUTNYA", "kamu mencabutnya", []), ("DENGAN MENARIK KABEL,", "dengan menarik kabel", ["MENARIK"])],
    [("BUKAN KEPALANYA.", "bukan kepalanya", ["KEPALANYA."])],
    [("DUA:", "dua", ["DUA:"])],
    [("MAIN HP SAMBIL REBAHAN,", "main hape sambil rebahan", ["REBAHAN,"]),
     ("KABELNYA TERTEKUK TAJAM.", "kabelnya tertekuk tajam", ["TAJAM."])],
    [("TIGA:", "tiga", ["TIGA:"])],
    [("HP BERTUMPU", "hape bertumpu", ["BERTUMPU"]), ("DI KABELNYA.", "di kabelnya", [])],
    [("TIGA KEBIASAAN,", "tiga kebiasaan", ["TIGA"]), ("SATU SASARAN:", "satu sasaran", ["SASARAN:"])],
    [("LEHER ITU.", "leher itu", ["LEHER"])],
    [("KENAPA HARUS DI SITU?", "kenapa harus di situ", ["SITU?"])],
    [("KARENA KEPALA COLOKAN", "karena kepala colokan", []), ("ITU KAKU,", "itu kaku", ["KAKU,"])],
    [("SEDANGKAN KABELNYA", "sedangkan kabelnya", []), ("LENTUR.", "lentur", ["LENTUR."])],
    [("TIAP TEKUKAN", "tiap tekukan", ["TEKUKAN"]), ("BERHENTI DI BATASNYA.", "berhenti di batasnya", ["BATASNYA."])],
    [("TEMBAGA DI DALAMNYA", "tembaga di dalamnya", ["TEMBAGA"]), ("DITEKUK BOLAK-BALIK", "ditekuk bolak balik", ["BOLAK-BALIK"]),
     ("DI SITU.", "di situ", [])],
    [("PERSIS KLIP KERTAS:", "persis klip kertas", ["KLIP"])],
    [("LAMA-LAMA PATAH.", "lama lama patah", ["PATAH."])],
    [("SELESAI?", "selesai", ["SELESAI?"])],
    [("TUNGGU.", "tunggu", ["TUNGGU."])],
    [("KUBU SEBELAH BILANG,", "kubu sebelah bilang", ["KUBU"])],
    [("\"AH, KABELNYA SAJA", "ah kabelnya saja", []), ("YANG MURAHAN.\"", "yang murahan", ["MURAHAN.\""])],
    [("SEPARUH BENAR.", "separuh benar", ["SEPARUH"])],
    [("KABEL MURAH MEMANG", "kabel murah memang", ["MURAH"]), ("CEPAT MENYERAH.", "cepat menyerah", ["MENYERAH."])],
    [("TAPI KABEL BAGUS PUN", "tapi kabel bagus pun", ["BAGUS"]), ("PUTUSNYA DI LEHER JUGA.", "putusnya di leher juga", ["LEHER"])],
    [("MALAM INI,", "malam ini", ["MALAM"])],
    [("CABUT DARI KEPALANYA.", "cabut dari kepalanya", ["KEPALANYA."])],
    [("SELOTIP CUMA MENAMBAL;", "selotip cuma menambal", ["MENAMBAL;"])],
    [("YANG MENYELAMATKAN LEHER", "yang menyelamatkan leher", ["LEHER"]), ("ITU TANGANMU.", "itu tanganmu", ["TANGANMU."])],
    [("JAWAB SATU KATA:", "jawab satu kata", ["SATU"])],
    [("KABELMU SEKARANG MULUS,", "kabelmu sekarang mulus", ["MULUS,"])],
    [("ATAU SELOTIP?", "atau selotip", ["SELOTIP?"])],
]
assert len(SEGS) == len(CHUNKS), (len(SEGS), len(CHUNKS))


def syl(word):
    return max(1, len(re.findall(r"[aiueo]+", word.lower())))


out = []
for si, ((s, e), chunks) in enumerate(zip(SEGS, CHUNKS)):
    weights = [sum(syl(w) + 0.4 for w in sp.split()) for _, sp, _ in chunks]
    tot = sum(weights)
    t = s
    for (disp, sp, keys), wgt in zip(chunks, weights):
        d = (e - s) * wgt / tot
        out.append({"text": disp, "keys": keys, "seg": si, "start": round(t, 3), "end": round(t + d, 3)})
        t += d

json.dump(out, open("timing.json", "w"), ensure_ascii=False, indent=1)
print(len(out), "chunk")
