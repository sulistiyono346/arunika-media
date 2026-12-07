import numpy as np
from PIL import Image, ImageDraw
from ink import *
W,H=2400,1350   # 1.25x of 1920x1080 for camera headroom
TRUNK=(24,30,62); TRUNKL=(150,88,84); LEAF=(28,52,70); LEAFD=(16,30,44); FIRE=(240,140,50)
def lay(col=(0,0,0,0)): return canvas(W,H,col)
def trunk(d,x,w,top,bot,seed,lit=None,col=TRUNK):
    p=[(x-w/2,top),(x+w/2,top),(x+w/2+w*0.18,bot),(x-w/2-w*0.18,bot)]
    fill(d,p,col,sharp=True)
    if lit: fill(d,[(x+w/2-w*0.35,top),(x+w/2,top),(x+w/2+w*0.18,bot),(x+w/2-w*0.2,bot)],lit,sharp=True)
    ink(d,[(x-w/2,top),(x-w/2-w*0.18,bot)],4,seed); ink(d,[(x+w/2,top),(x+w/2+w*0.18,bot)],4,seed+1)
    rng=np.random.default_rng(seed)
    for i in range(int((bot-top)/60)):
        y=rng.uniform(top,bot); xx=x+rng.uniform(-w*0.35,w*0.3); ink(d,[(xx,y),(xx+3,y+rng.uniform(14,30))],2.4,seed*50+i)
def fern(d,x,y,s,seed,col=LEAFD):
    rng=np.random.default_rng(seed)
    for k in range(7):
        a=-np.pi/2+rng.uniform(-1.1,1.1); L=s*rng.uniform(0.7,1.1)
        tip=(x+L*np.cos(a),y+L*np.sin(a)); mid=(x+L*0.5*np.cos(a)+rng.normal(0,10),y+L*0.5*np.sin(a))
        fill(d,[(x,y),(mid[0]-14,mid[1]),tip,(mid[0]+14,mid[1])],col)
        ink(d,[(x,y),mid,tip],2.5,seed*10+k)
def stone(d,x,y,rx,ry,seed,col=(60,66,96),lit=None):
    b=blob(x,y,rx,ry,10,seed,0.12); fill(d,b,col)
    if lit: fill(d,blob(x-rx*0.25,y-ry*0.35,rx*0.5,ry*0.35,8,seed+1,0.1),lit)
    ink(d,b,3.5,seed+2,closed=True)
def moon(d,x,y,r): d.ellipse([(x-r)*SS,(y-r)*SS,(x+r)*SS,(y+r)*SS],fill=PALE)
# A. posko KKN (rumah kayu, teras, lampu minyak)
def set_posko():
    sky,d=lay(DEEP+(255,)); moon(d,1950,230,70)
    for i,x in enumerate(range(-100,W+200,260)): trunk(d,x,90,-50,700,600+i,col=(14,22,40))
    sky=down(sky); mid,d=lay()
    roof=[(150,330),(2250,330),(2000,120),(400,120)]; fill(d,roof,(40,30,40),sharp=True); ink(d,roof,6,610,closed=True,sharp=True)
    for i in range(14): ink(d,[(420+i*115,130),(260+i*150,325)],2.5,611+i,col=(20,14,20))
    wall=[(260,330),(2140,330),(2140,1050),(260,1050)]; fill(d,wall,(58,44,52),sharp=True)
    fill(d,[(900,330),(2140,330),(2140,1050),(1500,1050)],(150,88,84),sharp=True)   # lamp-lit diagonal
    for i in range(16): ink(d,[(260+i*120,335),(262+i*120,1045)],3,620+i)
    door=[(1000,520),(1300,520),(1300,1050),(1000,1050)]; fill(d,door,(24,16,22),sharp=True); ink(d,door,5,640,closed=True,sharp=True)
    win=[(1550,520),(1850,520),(1850,760),(1550,760)]; fill(d,win,(240,178,74),sharp=True); ink(d,win,5,641,closed=True,sharp=True)
    for p in [[(1700,520),(1700,760)],[(1550,640),(1850,640)]]: ink(d,p,6,642)
    fill(d,[(150,1050),(2250,1050),(2400,1350),(0,1350)],(70,50,50),sharp=True)       # teras
    for i in range(6): ink(d,[(0,1080+i*50),(W,1080+i*50)],2.5,650+i,col=(40,28,30))
    # hanging oil lamp + glint
    ink(d,[(1420,330),(1420,470)],3,660); fill(d,blob(1420,520,40,55,10,661,0.03),LAMP); ink(d,blob(1420,520,40,55,10,661,0.03),4,662,closed=True)
    d.ellipse([1402*SS,492*SS,1414*SS,504*SS],fill=(255,250,230))
    # lincak bench
    b=[(380,880),(900,880),(900,920),(380,920)]; fill(d,b,(90,60,50),sharp=True); ink(d,b,4,670,closed=True,sharp=True)
    for x in (400,880): ink(d,[(x,920),(x,1050)],7,671+x)
    return [sky,down(mid)]
# B. hutan senja
def set_hutan_senja():
    sky,d=lay((236,170,140,255))
    fill(d,[(0,520),(W,420),(W,H),(0,H)],(150,110,140),sharp=True); fill(d,[(0,700),(W,640),(W,H),(0,H)],(70,70,110),sharp=True)
    for i,x in enumerate(range(-60,W+100,170)): trunk(d,x,60,-20,900,700+i,col=(60,60,100))
    back=down(sky); mid,d=lay()
    for i,x in enumerate([150,520,980,1500,1880,2260]): trunk(d,x,140+(i%3)*40,-40,1180,720+i,lit=TRUNKL)
    fill(d,[(-50,1100),(W+50,1060),(W+50,H+20),(-50,H+20)],(40,46,70),sharp=True)
    ink(d,[(700,H),(1050,1120),(1300,1100),(1700,H)],4,740)                          # setapak
    front,d2=lay()
    for i,x in enumerate([60,420,1950,2300]): fern(d2,x,1350,330,750+i)
    return [back,down(mid),down(front)]
# C. sungai kecil malam + pita merah
def set_sungai():
    bg,d=lay(DEEP+(255,))
    for i,x in enumerate(range(-80,W+100,150)): trunk(d,x,70,-20,800,800+i,col=(20,28,56))
    bg=down(bg); mid,d=lay()
    for i,x in enumerate([200,700,1750,2200]): trunk(d,x,150,-40,900,820+i)
    bank=[(-50,860),(W+50,820),(W+50,H+20),(-50,H+20)]; fill(d,bank,(34,40,66),sharp=True)
    river=[(-50,1000),(800,960),(1600,990),(W+50,950),(W+50,1150),(1500,1190),(700,1170),(-50,1200)]
    fill(d,river,(46,62,120)); ink(d,river[:4],4,830); ink(d,river[4:],4,831)
    for i in range(30):
        rng=np.random.default_rng(840+i); x=rng.uniform(0,W); y=rng.uniform(1000,1160); ink(d,[(x,y),(x+rng.uniform(20,50),y)],2.5,840+i,col=(140,150,200))
    for i,(x,y,r) in enumerate([(500,1080,90),(1100,1040,70),(1650,1100,110),(2050,1020,60)]): stone(d,x,y,r,r*0.55,880+i,lit=(110,110,150))
    # root + red ribbon on branch
    ink(d,[(1750,700),(1900,760),(2080,740)],16,890,col=TRUNK,press=0.2); ink(d,[(1750,700),(1900,760),(2080,740)],3,891)
    rb=[(1960,752),(1990,752),(2010,860),(1985,850),(1970,880)]; fill(d,rb,RED); ink(d,rb,3,892,closed=True)
    return [bg,down(mid)]
# D. hutan dalam malam + kabut + sosok sebagian
def set_hutan_malam(sosok=True):
    bg,d=lay((10,14,32,255))
    for i,x in enumerate(range(-60,W+100,120)): trunk(d,x,50,-20,1000,900+i,col=(18,24,48))
    if sosok:   # tall thin silhouette between trunks, only partial, long arms
        s=[(1580,180),(1640,170),(1660,600),(1700,1000),(1560,1000),(1580,600)]
        fill(d,s,(4,4,10)); ink(d,[(1600,300),(1530,700),(1500,980)],10,950,col=(4,4,10))
        for x in (1598,1628): d.ellipse([(x-7)*SS,232*SS,(x+7)*SS,246*SS],fill=(236,230,220))
    bg=down(bg); mid,d=lay()
    for i,x in enumerate([100,560,1150,1350,2000,2300]): trunk(d,x,170,-40,1250,920+i)
    fog=Image.new('RGBA',mid.size); df=ImageDraw.Draw(fog)
    for i,y in enumerate([820,980]): df.polygon([(-50*SS,y*SS),(W*SS,(y-60)*SS),(W*SS,(y+50)*SS),(-50*SS,(y+90)*SS)],fill=(160,170,210,60))
    mid.alpha_composite(fog)
    # flashlight cone: hard-edged translucent
    cone=Image.new('RGBA',mid.size); dc=ImageDraw.Draw(cone)
    dc.polygon([(1150*SS,1350*SS),(1250*SS,1350*SS),(1900*SS,500*SS),(1400*SS,420*SS)],fill=(240,210,150,70)); mid.alpha_composite(cone)
    front,d2=lay()
    for i,x in enumerate([0,350,2100,2400]): fern(d2,x,1350,380,960+i,col=(8,14,24))
    return [bg,down(mid),down(front)]
# E. desa, warga dengan obor
def set_desa_obor():
    bg,d=lay(DEEP+(255,)); moon(d,400,200,60)
    for i,x in enumerate(range(-80,W+100,200)): trunk(d,x,80,200,900,1000+i,col=(20,28,56))
    for i,x in enumerate([300,1100,1900]):   # rumah siluet
        r=[(x-260,700),(x,520),(x+260,700),(x+230,980),(x-230,980)]; fill(d,r,(30,24,34)); ink(d,r,4,1010+i,closed=True)
    bg=down(bg); mid,d=lay()
    fill(d,[(-50,980),(W+50,960),(W+50,H+20),(-50,H+20)],(60,44,50),sharp=True)
    for i,x in enumerate([500,820,1200,1560,1900]):  # warga silhouettes with torches
        b=[(x-60,1300),(x-50,900),(x,860),(x+50,900),(x+60,1300)]; fill(d,b,(18,12,18)); d.ellipse([(x-40)*SS,780*SS,(x+40)*SS,870*SS],fill=(18,12,18))
        ink(d,[(x+40,1000),(x+90,760)],8,1020+i,col=(60,40,30))
        fl=blob(x+92,720,30,55,9,1030+i,0.15); fill(d,fl,FIRE); fill(d,blob(x+92,735,14,28,8,1040+i,0.1),LAMP)
        glow=Image.new('RGBA',mid.size); ImageDraw.Draw(glow).polygon([((x-150)*SS,1320*SS),((x+92)*SS,700*SS),((x+330)*SS,1320*SS)],fill=(240,140,50,45)); mid.alpha_composite(glow)
    return [bg,down(mid)]
# F. sungai saat subuh
def set_subuh():
    sky,d=lay((206,190,214,255)); fill(d,[(0,600),(W,560),(W,H),(0,H)],(150,140,180),sharp=True)
    for i,x in enumerate(range(-80,W+100,160)): trunk(d,x,60,-20,900,1100+i,col=(110,104,150))
    sky=down(sky); mid,d=lay()
    for i,x in enumerate([180,2250]): trunk(d,x,160,-40,1000,1110+i,col=(70,70,110),lit=(230,180,160))
    fill(d,[(-50,880),(W+50,850),(W+50,H+20),(-50,H+20)],(96,96,130),sharp=True)
    river=[(-50,1020),(1200,980),(W+50,1000),(W+50,1180),(-50,1220)]; fill(d,river,(170,170,210)); ink(d,river[:3],3.5,1120)
    fog=Image.new('RGBA',mid.size); ImageDraw.Draw(fog).polygon([(0,900*SS),(W*SS,860*SS),(W*SS,1000*SS),(0,1040*SS)],fill=(240,236,240,110)); mid.alpha_composite(fog)
    stone(d,1250,1000,170,80,1130,col=(110,110,140),lit=(220,200,200))
    return [sky,down(mid)]
SETS=[('Posko KKN, malam',set_posko),('Hutan saat senja',set_hutan_senja),('Sungai kecil + pita merah',set_sungai),('Hutan malam + sosok',set_hutan_malam),('Warga dengan obor',set_desa_obor),('Sungai saat subuh',set_subuh)]
def flat(layers):
    out=Image.new('RGBA',(W,H)); [out.alpha_composite(l) for l in layers]; return out
