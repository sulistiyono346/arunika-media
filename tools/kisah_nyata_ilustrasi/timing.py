import re, json
# (start, end, [chunks]) ; chunk = "TEXT|KEY1,KEY2"
M = [(0.0, 2.82, ['EMPAT TAHUN LALU,|EMPAT', 'RIZKY HANYUT|HANYUT', '30 MENIT.|30,MENIT.']),
(3.33, 4.19, ['NGGAK ADA|', 'YANG NOLONG.|NOLONG.']),
(4.73, 5.66, ['KALAU KAMU|KAMU', 'JADI DIA,|']),
(5.93, 6.93, ['BERANI MASUK|BERANI', 'AIR LAGI?|AIR']),
(7.62, 8.72, ['14 NOVEMBER,|14,NOVEMBER,']),
(8.94, 9.38, ['PALEMBANG.|PALEMBANG.']),
(9.89, 10.79, ['HUJAN|HUJAN', 'BARU REDA.|']),
(11.22, 13.59, ['ANAK 6 TAHUN|6,TAHUN', 'MAIN DI|', 'JEMBATAN KECIL.|JEMBATAN']),
(14.02, 14.51, ['LICIN.|LICIN.']),
(14.99, 15.72, ['DIA TERPELESET…|TERPELESET…']),
(16.33, 17.53, ['DAN HILANG|HILANG', 'KE DRAINASE.|DRAINASE.']),
(18.15, 19.91, ['RIZKY LAGI|', 'SIAP-SIAP|', 'BERANGKAT KERJA.|KERJA.']),
(20.27, 21.27, ['TASNYA|', 'DIA LEMPAR.|LEMPAR.']),
(21.61, 22.23, ['DIA TERJUN.|TERJUN.']),
(22.59, 24.75, ['MASALAHNYA,|MASALAHNYA,', 'KOLONG JEMBATAN|KOLONG', 'ITU GELAP.|GELAP.']),
(25.1, 25.93, ['AIRNYA KERUH.|KERUH.']),
(26.29, 27.08, ['DIA MENYELAM.|MENYELAM.']),
(27.37, 27.93, ['MERABA.|MERABA.']),
(28.24, 28.91, ['MENYELAM LAGI.|LAGI.']),
(29.26, 30.55, ['LALU TANGANNYA|', 'MENYENTUH…|MENYENTUH…']),
(31.07, 31.43, ['RAMBUT.|RAMBUT.']),
(31.9, 32.86, ['ANAK ITU|', 'MASIH HIDUP,|HIDUP,']),
(33.15, 34.3, ['BERPEGANGAN|', 'KE PIPA AIR.|PIPA']),
(34.72, 35.13, ['COBA TEBAK,|TEBAK,']),
(35.36, 37.08, ['SUDAH BERAPA LAMA|LAMA', 'DIA BERTAHAN|BERTAHAN', 'DI SITU?|']),
(37.51, 38.88, ['SEKITAR|', '7 MENIT.|7,MENIT.']),
(39.35, 40.64, ['“JANGAN NANGIS,|NANGIS,', 'DEK.|']),
(40.79, 41.86, ['KITA PASTI|PASTI', 'KELUAR DARI SINI.”|KELUAR']),
(42.28, 44.12, ['TAPI|TAPI', 'PERCOBAAN PERTAMA|PERTAMA', 'GAGAL.|GAGAL.']),
(44.41, 45.46, ['ARUSNYA|', 'TERLALU KUAT.|KUAT.']),
(45.8, 47.3, ['RIZKY BALIK|', 'KE CELAH UDARA,|UDARA,']),
(47.52, 48.34, ['AMBIL NAPAS…|NAPAS…']),
(48.63, 49.49, ['LALU COBA LAGI.|LAGI.']),
(49.85, 50.43, ['KALI INI,|']),
(50.6, 51.32, ['MEREKA KELUAR.|KELUAR.']),
(51.61, 53.66, ['WARGA LANGSUNG|WARGA', 'MENARIK KEDUANYA|', 'KE ATAS.|']),
(53.98, 54.54, ['UNIKNYA,|UNIKNYA,']),
(54.77, 55.84, ['INI BUKAN|BUKAN', 'YANG PERTAMA.|PERTAMA.']),
(56.09, 57.79, ['INI PENYELAMATAN|', 'KEEMPATNYA.|KEEMPATNYA.']),
(58.13, 58.54, ['KENAPA?|KENAPA?']),
(58.86, 61.34, ['DIA INGAT|INGAT', 'RASANYA BERJUANG|', 'SENDIRIAN DI AIR.|SENDIRIAN']),
(61.81, 62.74, ['2 HARI KEMUDIAN,|2,HARI']),
(62.74, 64.75, ['WALI KOTA|', 'MEMBERINYA|', 'SERAGAM DAMKAR.|DAMKAR.']),
(65.06, 66.76, ['KAPOLDA|', 'MEMBERINYA|', 'HADIAH UMRAH.|UMRAH.']),
(67.07, 67.59, ['UMRAHNYA?|UMRAHNYA?']),
(67.85, 69.08, ['MAU DIA BERIKAN|', 'KE NENEKNYA.|NENEKNYA.']),
(69.52, 70.5, ['MUSIM HUJAN INI,|HUJAN']),
(70.69, 72.74, ['CEK JEMBATAN|CEK', 'TANPA PAGAR|PAGAR', 'DI DEKAT RUMAHMU.|RUMAHMU.']),
(73.02, 75.11, ['JAUHKAN ANAK-ANAK|JAUHKAN', 'DARI SANA|', 'SETELAH HUJAN.|HUJAN.']),
(75.47, 77.41, ['30 MENIT|30,MENIT', 'TANPA PENOLONG|PENOLONG', 'DULU…|']),
(77.64, 80.37, ['SEKARANG JADI|', 'ALASAN DIA|ALASAN', 'SELALU TERJUN|TERJUN', 'DULUAN.|DULUAN.']),
(80.75, 83.55, ['DI DEKAT RUMAHMU|RUMAHMU', 'ADA JEMBATAN|JEMBATAN', 'ATAU SELOKAN|SELOKAN', 'TANPA PAGAR?|PAGAR?']),
(83.86, 84.59, ['TULIS DI KOMENTAR.|KOMENTAR.'])]
NUM={"30":"tiga puluh","14":"empat belas","6":"enam","7":"tujuh","2":"dua"}
def syl(t):
    n=0
    for w in re.findall(r"[A-Za-z0-9\-]+",t):
        w=NUM.get(w,w)
        n+=sum(max(1,len(re.findall(r'[aiueo]+',x.lower()))) for x in w.split())
    return n+0.4*len(t.split())
out=[]
for s,e,ch in M:
    ws=[syl(c.split('|')[0]) for c in ch]; tot=sum(ws); t=s
    for c,w in zip(ch,ws):
        txt,k=c.split('|'); d=(e-s)*w/tot
        out.append({"text":txt,"keys":[x for x in k.split(',') if x],"start":round(t,3),"end":round(t+d,3)}); t+=d
json.dump(out,open('timing.json','w'),ensure_ascii=False,indent=0)
for i,c in enumerate(out): print(i,c['start'],c['text'])
