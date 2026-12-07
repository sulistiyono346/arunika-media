import numpy as np
from PIL import Image, ImageDraw, ImageFont
from ink import *
import chars2 as C, rig
FB='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
def F(s): return ImageFont.truetype(FB,s)
BG=(246,238,222); NAV=(30,42,92)
S=Image.new('RGBA',(4200,2900),BG+(255,)); d=ImageDraw.Draw(S)
def box(x,y,w,h,title,sub=None):
    d.rounded_rectangle([x,y,x+w,y+h],radius=24,outline=(200,188,166),width=3,fill=(250,244,232))
    tw=d.textlength(title,font=F(34))+50
    d.rounded_rectangle([x+20,y-26,x+20+tw,y+26],radius=26,fill=NAV); d.text((x+45,y),title,font=F(34),fill='white',anchor='lm')
    if sub: d.text((x+tw+45,y+2),sub,font=F(26),fill=(60,50,50),anchor='lm')
d.text((60,70),"ARUNIKA MALAM EP 02 · LEMBAR TOKOH (v3 · siap animasi)",font=F(64),fill=(23,11,8),anchor='lm')
d.rounded_rectangle([2300,40,2780,100],radius=30,fill=NAV); d.text((2540,70),"Rig & animasi (kode)",font=F(30),fill='white',anchor='mm')
who=[('dimas','Dimas','Topi, kamera vlog'),('sekar','Sekar','Jilbab, papan catatan'),('wulan','Wulan','Kepang, pita merah'),('bayu','Bayu','Besar, senter'),('darmo','Mbah Darmo','Kopiah, tongkat')]
for i,(w,n,sub) in enumerate(who):
    x=40+i*830; box(x,170,800,1000,n,sub)
    S.alpha_composite(C.figure(w).resize((440,929)),(x+10,225))
    for j,v in enumerate(['front','34','back']):
        f=rig.figure(w,'idle',view=v).resize((180,257)); S.alpha_composite(f,(x+450+(j%2)*170, 230+(j//2)*300) if j<2 else (x+535,530))
    for j,(p) in enumerate(['walk','talk']):
        f=rig.figure(w,p).resize((180,257)); S.alpha_composite(f,(x+450+j*170,830))
    d.text((x+620,1135),"depan · 3/4 · belakang · jalan · bicara",font=F(18),fill=(90,80,80),anchor='mm')
# expressions
EX=[('neutral','Netral'),('smile','Senyum'),('blink','Berkedip'),('shock','Kaget'),('fear','Takut'),('sad','Sedih'),('angry','Marah'),('confused','Bingung'),('startled','Terkejut')]
box(40,1230,2000,1110,"Ekspresi wajah lengkap (per tokoh)")
for r,(w,n,_) in enumerate(who):
    d.rounded_rectangle([60,1300+r*205,240,1360+r*205],radius=16,fill=(228,220,206)); d.text((150,1330+r*205),n,font=F(26),fill=(30,30,40),anchor='mm')
    for j,(e,lab) in enumerate(EX):
        S.alpha_composite(C.head(w,e,170),(255+j*196,1270+r*205))
        if r==4 or True: d.text((340+j*196,1440+r*205),lab,font=F(18),fill=(60,50,50),anchor='mm')
# props
box(2080,1230,1100,560,"Aset & properti (terpisah)")
im,dd=canvas(1100,560)
# cap
cap=[(60,140),(80,60),(160,30),(240,60),(260,140)]; fill(dd,cap,C.JK); fill(dd,[(40,140),(300,140),(330,165),(60,165)],C.JKS); ink(dd,cap,4,1,closed=True); dd.ellipse([150*SS,60*SS,172*SS,82*SS],fill=LAMP)
kp=[(360,150),(370,60),(500,60),(510,150)]; fill(dd,kp,(18,16,22),sharp=True); ink(dd,kp,4,2,closed=True,sharp=True)
hj=blob(640,110,95,100,14,3,0.03); fill(dd,hj,(204,192,170)); ink(dd,hj,4,4,closed=True); fill(dd,blob(640,105,55,62,12,5),(236,224,196))
hr=blob(800,100,80,70,12,6,0.05); fill(dd,hr,HAIR); ink(dd,hr,3.5,7,closed=True)
for s in(-1,1):
    for j in range(4): b=blob(960+s*60,90+j*40,22,24,8,8+j+(s>0)*5); fill(dd,b,HAIR); ink(dd,b,2.5,20+j+(s>0)*5,closed=True)
fill(dd,blob(960,80,70,55,12,30),HAIR)
for k,(col,cs) in enumerate([(C.JK,C.JKS),((150,132,176),(110,94,140)),((214,208,192),(170,164,150))]):
    x=80+k*200; t=[(x,250),(x+140,250),(x+150,400),(x-10,400)]; fill(dd,t,col,sharp=True); fill(dd,[(x+80,250),(x+140,250),(x+150,400),(x+60,400)],cs,sharp=True); ink(dd,t,4,40+k,closed=True,sharp=True)
for k,col in enumerate([C.PANT,(108,80,130),(110,52,62)]):
    x=700+k*130; t=[(x,250),(x+100,250),(x+125,400),(x-25,400)]; fill(dd,t,col,sharp=True); ink(dd,t,4,50+k,closed=True,sharp=True)
cb=[(60,440),(160,440),(160,545),(60,545)]; fill(dd,cb,(150,110,80),sharp=True); fill(dd,[(72,455),(148,455),(148,535),(72,535)],PALE,sharp=True); ink(dd,cb,4,60,closed=True,sharp=True)
fl=[(250,500),(380,470),(390,500),(260,530)]; fill(dd,fl,(70,70,84),sharp=True); ink(dd,fl,4,61,closed=True,sharp=True); dd.ellipse([378*SS,466*SS,402*SS,506*SS],fill=LAMP)
cm=[(470,450),(590,450),(590,540),(470,540)]; fill(dd,cm,(22,20,28),sharp=True); dd.ellipse([505*SS,470*SS,555*SS,520*SS],fill=(52,70,130)); ink(dd,cm,4,62,closed=True,sharp=True)
ink(dd,[(700,545),(720,440),(750,432)],10,63,col=(110,76,50),press=0.1); ink(dd,[(700,545),(720,440),(750,432)],2.5,64)
rb=[(860,480),(900,500),(940,480),(940,520),(900,505),(860,520)]; fill(dd,rb,RED); ink(dd,rb,3,65,closed=True)
fill(dd,[(1000,450),(1030,450),(1050,545),(1020,535),(1005,550)],RED); ink(dd,[(1000,450),(1030,450),(1050,545),(1020,535),(1005,550)],3,66,closed=True)
S.alpha_composite(down(im),(2080,1260))
# hands
box(3220,1230,940,560,"Tangan (pose, dipakai ulang)")
im,dd=canvas(940,560)
for i,(k,a) in enumerate([(None,-1.57),('spread',-1.57),('point',0),('fist',-1.57),('point',-1.57),(None,0.4),('fist',0),(None,1.57),('point',3.14),('spread',0.6)]):
    C.hand(dd,90+(i%5)*180,150+(i//5)*240,a,1.5,700+i*7,kind=k,grip=(i==6))
S.alpha_composite(down(im),(3220,1260))
# mouths
box(2080,1830,1100,510,"Mulut (lip sync)")
im,dd=canvas(1100,510)
vis=[('A','shock'),('I','angry'),('U','startled'),('E','smile'),('O','fear'),('M',None),('B',None),('P',None),('F','F'),('S','S')]
for i,(lab,e) in enumerate(vis):
    x=110+(i%5)*210; y=150+(i//5)*220
    if e in ('shock','angry','startled','smile','fear'): C.mouth(dd,x,y-30 if e=='shock' else y,e,800+i)
    elif lab=='M': ink(dd,[(x-50,y),(x+50,y)],6,810)
    elif lab=='B': ink(dd,[(x-50,y),(x,y+6),(x+50,y)],7,811); ink(dd,[(x-40,y+14),(x+40,y+14)],2.5,812)
    elif lab=='P': fill(dd,blob(x,y,52,14,8,813),(160,70,80)); ink(dd,[(x-52,y),(x+52,y)],5,814)
    elif lab=='F': fill(dd,[(x-46,y-12),(x+46,y-12),(x+40,y+4),(x-40,y+4)],(238,230,214),sharp=True); ink(dd,[(x-50,y+6),(x,y+18),(x+50,y+6)],5,815)
    else: fill(dd,[(x-50,y-10),(x+50,y-10),(x+50,y+10),(x-50,y+10)],(238,230,214),sharp=True); ink(dd,[(x-50,y),(x+50,y)],2,816); ink(dd,[(x-56,y-12),(x+56,y-12)],4,817); ink(dd,[(x-56,y+12),(x+56,y+12)],4,818)
    dd.text((x*SS,(y+90)*SS),lab,font=ImageFont.truetype(FB,40*SS),fill=INK,anchor='mm')
S.alpha_composite(down(im),(2080,1860))
# eyes
box(3220,1830,940,510,"Bentuk mata")
im,dd=canvas(940,510)
for i,e in enumerate(['neutral','blink','smile','fear','shock','angry','sad','confused','startled','flat']):
    x=110+(i%5)*180; y=150+(i//5)*220
    for k,ex in enumerate([x-36,x+36]): C.eye(dd,ex,y,e,k,900+i*10+k,big=0.75); C.brow(dd,ex,y+8,e,k,950+i*10+k,thick=0.7)
S.alpha_composite(down(im),(3220,1860))
# key poses
box(40,2390,2600,470,"Sikap & gerak dasar (rig berengsel)")
for i,(p,lab) in enumerate([('idle','Berdiri'),('walk','Berjalan'),('run','Berlari'),('bow','Membungkuk'),('sit','Duduk'),('take','Mengambil'),('point','Menunjuk'),('hold','Merekam'),('talk','Bicara'),('startle','Kaget')]):
    S.alpha_composite(rig.figure('dimas',p).resize((250,357)),(60+i*255,2430)); d.text((185+i*255,2820),lab,font=F(24),fill=(40,30,30),anchor='mm')
# motion guide
box(2680,2390,820,470,"Gaya gerak")
im,dd=canvas(820,470)
cv=[('Ease in',lambda t:t*t),('Ease out',lambda t:1-(1-t)**2),('Ease in-out',lambda t:t*t*(3-2*t)),('Pegas',lambda t:1-np.exp(-6*t)*np.cos(10*t))]
for i,(lab,fn) in enumerate(cv):
    x0=40+i*195; pts=[(x0+t*150,330-fn(t)*180) for t in np.linspace(0,1,12)]
    ink(dd,pts,5,970+i,col=NAV); 
    for q in (pts[0],pts[-1]): dd.ellipse([(q[0]-9)*SS,(q[1]-9)*SS,(q[0]+9)*SS,(q[1]+9)*SS],fill=NAV)
    dd.text(((x0+75)*SS,400*SS),lab,font=ImageFont.truetype(FB,26*SS),fill=INK,anchor='mm')
S.alpha_composite(down(im),(2680,2400))
box(3540,2390,620,470,"Catatan teknis")
notes=["Semua digambar lewat kode","Rig berengsel: lengan, kaki, badan, kepala","9 ekspresi per tokoh, kepala 3/4 & belakang","Tangan, mulut, mata: aset terpisah","Palet terkunci untuk Ep 02"]
for i,n in enumerate(notes):
    y=2470+i*72; d.rounded_rectangle([3570,y-16,3602,y+16],radius=6,fill=(70,140,80)); d.text((3586,y),"✓",font=F(22),fill='white',anchor='mm'); d.text((3620,y),n,font=F(24),fill=(40,30,30),anchor='lm')
S.convert('RGB').save('tokoh_v3.png'); print('ok')
