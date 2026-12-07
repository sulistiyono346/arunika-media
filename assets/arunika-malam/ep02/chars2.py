import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from ink import *
JK=(52,66,128); JKS=(32,40,88); JKL=(78,94,160); SHIRT=(226,214,190); PANT=(44,42,62); PANTS=(28,26,42)
SKN=SKIN; SKS=SKINS; HAIRL=(58,52,86)
def poly_tube(pts,w0,w1,n=8):
    c=cr(pts,n,False); m=len(c)
    tg=np.gradient(c,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9; nm=np.stack([-tg[:,1],tg[:,0]],1)
    w=np.linspace(w0,w1,m)/2; L=c+nm*w[:,None]; R=c-nm*w[:,None]
    return [tuple(p) for p in np.vstack([L,R[::-1]])]
def tube(d,pts,w0,w1,col,seed,shade=None,sw=0.45):
    P=poly_tube(pts,w0,w1); fill(d,P,col,sharp=True)
    if shade: fill(d,poly_tube([(x+w0*sw*0.5,y) for x,y in pts],w0*sw,w1*sw),shade,sharp=True)
    ink(d,P[:len(P)//2],3.6,seed); ink(d,P[len(P)//2:],3.6,seed+1)
def capsule(d,p0,p1,w,col,o=0):
    (x0,y0),(x1,y1)=p0,p1; r=w/2+o
    d.line([(x0*SS,y0*SS),(x1*SS,y1*SS)],fill=col,width=int(2*r*SS))
    for x,y in (p0,p1): d.ellipse([(x-r)*SS,(y-r)*SS,(x+r)*SS,(y+r)*SS],fill=col)
def hand(d,x,y,ang,s,seed,grip=False,col=None,kind=None):
    col=col or SKN; ca,sa=np.cos(ang),np.sin(ang)
    if kind=='fist': grip=True
    R=lambda px,py:(x+px*ca-py*sa,y+px*sa+py*ca)
    fingers=[]
    for i,fy in enumerate([-19,-6,7,20]):
        L=(40 if i in (1,2) else 33)*s
        if grip: L=12*s
        if kind=='point': L=(52*s if i==0 else 10*s)
        if kind=='spread': fy=fy*1.6
        a0=R(22*s,fy*s); a1=R(22*s+L,fy*s*(1.25 if kind=='spread' else 1))
        fingers.append((a0,a1))
    th0=R(-4*s,-22*s); th1=R(14*s if not grip else 20*s,(-44 if not grip else -30)*s)
    palm=blob(x,y,30*s,30*s,10,seed,0.04)
    o=1.8
    for a0,a1 in fingers: capsule(d,a0,a1,12*s,INK,o)
    capsule(d,th0,th1,13*s,INK,o)
    fill(d,palm,INK); d.ellipse([(x-31*s-o)*SS,(y-31*s-o)*SS,(x+31*s+o)*SS,(y+31*s+o)*SS],fill=INK)
    d.ellipse([(x-31*s)*SS,(y-31*s)*SS,(x+31*s)*SS,(y+31*s)*SS],fill=col)
    for a0,a1 in fingers:
        capsule(d,a0,a1,12*s,col)
        t=(a1[0]*0.85+a0[0]*0.15,a1[1]*0.85+a0[1]*0.15); r=3.2*s
        d.ellipse([(t[0]-r)*SS,(t[1]-r)*SS,(t[0]+r)*SS,(t[1]+r)*SS],fill=(150,74,70))     # short nail, stops at tip
    capsule(d,th0,th1,13*s,col)
    if grip:
        for a0,a1 in fingers: ink(d,[a0,a1],1.6,seed+3)
def shoe(d,x,y,dirn,seed,col=(30,24,30)):
    s=[(x-40*dirn,y-30),(x+55*dirn,y-28),(x+80*dirn,y),(x+70*dirn,y+18),(x-48*dirn,y+18)]
    fill(d,s,col); ink(d,s,3.5,seed,closed=True); ink(d,[(x-46*dirn,y+8),(x+76*dirn,y+8)],2,seed+1,col=(90,80,90))
def shade_mask(im,pts):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).polygon([(x*SS,y*SS) for x,y in cr(pts,8,True)],fill=255); return m
def face_shade(im,face,cx,top,bot,rx):   # light from upper-left: hard diagonal shadow on right side
    masked(im,SKS,[[(cx+rx*0.62,top-50),(cx+rx*1.5,top-50),(cx+rx*1.5,bot+50),(cx+rx*0.25,bot+50)]],shade_mask(im,face))
# ---------------- heads ----------------
SPEC={
 'dimas':dict(rx=150,ry=190,jaw=0.55,nose='point',ears=True,seed=100),
 'sekar':dict(rx=150,ry=165,jaw=0.9,nose='button',ears=False,seed=200),
 'wulan':dict(rx=135,ry=150,jaw=0.85,nose='tiny',ears=True,seed=300),
 'bayu':dict(rx=195,ry=200,jaw=1.2,nose='bulb',ears=True,seed=400),
 'darmo':dict(rx=135,ry=205,jaw=0.6,nose='hook',ears=True,seed=500)}
def face_pts(cx,cy,rx,ry,jaw,seed):
    a=np.linspace(0,2*np.pi,16,endpoint=False); rng=np.random.default_rng(seed)
    pts=[]
    for t in a:
        x=np.cos(t); y=np.sin(t)
        if y>0: x*= (1-(1-jaw)*y**1.5)   # narrow toward chin unless square jaw
        r=1+rng.normal(0,0.03)
        pts.append((cx+rx*x*r, cy+ry*y*r))
    return pts
def eye(d,ex,ey,expr,k,seed,old=False,big=1.0):
    if expr=='blink':
        ink(d,[(ex-36*big,ey),(ex,ey+14*big),(ex+36*big,ey)],5.5,seed); ink(d,[(ex-30*big,ey+6),(ex-38*big,ey+14)],2.5,seed+1); return
    if expr=='smile':
        ink(d,[(ex-36*big,ey+8),(ex,ey-14*big),(ex+36*big,ey+8)],6,seed); return
    r={'shock':40,'fear':34,'startled':40,'angry':28}.get(expr,30)*big
    wh=blob(ex,ey,r,r*0.82,12,seed,0.02); fill(d,wh,(224,212,238))
    pr={'shock':5,'fear':9,'flat':15,'startled':11,'angry':9}.get(expr,13)*big
    px=ex+({'fear':-14,'confused':8}.get(expr,0))*big; py=ey+({'sad':4,'confused':-10}.get(expr,0))
    d.ellipse([(px-pr)*SS,(py-pr)*SS,(px+pr)*SS,(py+pr)*SS],fill=INK if expr!='flat' else (34,30,44))
    if expr not in('shock','flat'): d.ellipse([(px+pr*0.2)*SS,(py-pr*0.7)*SS,(px+pr*0.65)*SS,(py-pr*0.25)*SS],fill=(250,245,240))   # glint
    lid_y=ey-r*0.55 if expr in('neutral','sad','flat','confused') else (ey-r*0.25 if expr=='angry' else ey-r*0.8)
    ink(d,[(ex-r*1.05,ey-r*0.1),(ex-r*0.4,lid_y),(ex+r*0.5,lid_y-2),(ex+r*1.05,ey-r*0.15)],7,seed+2,press=0.6)   # thick lash line
    ink(d,[(ex-r*0.9,ey+r*0.5),(ex,ey+r*0.82),(ex+r*0.9,ey+r*0.5)],2.4,seed+3)
    if old or expr=='sad':
        for j in range(2 if old else 1): ink(d,[(ex-r*0.8,ey+r*1.0+j*12),(ex,ey+r*1.25+j*12),(ex+r*0.8,ey+r*1.0+j*12)],2.2,seed+4+j)
def brow(d,ex,ey,expr,k,seed,col=INK,thick=1.0):
    s=1 if k==0 else -1   # k0 = left eye
    base=ey-62
    if expr=='shock': p=[(ex-44,base-14),(ex,base-30),(ex+44,base-14)]
    elif expr=='fear': p=[(ex-44*s,base+6),(ex,base-8),(ex+44*s,base-26)]
    elif expr=='sad': p=[(ex-44*s,base+12),(ex,base),(ex+44*s,base-16)]
    elif expr=='flat': p=[(ex-44,base),(ex,base-10),(ex+44,base)]
    elif expr=='angry': p=[(ex-44*s,base-4),(ex,base+8),(ex+44*s,base+24)]
    elif expr=='startled': p=[(ex-44,base-20),(ex,base-36),(ex+44,base-20)]
    elif expr=='smile': p=[(ex-44,base-6),(ex,base-20),(ex+44,base-8)]
    elif expr=='confused': p=[(ex-44,base-18),(ex,base-30),(ex+44,base-16)] if k==0 else [(ex-44,base+10),(ex,base+4),(ex+44,base+8)]
    else: p=[(ex-44,base+4),(ex,base-10),(ex+44,base-2)]
    tube(d,p,14*thick,7*thick,col,seed,sw=0)
def nose(d,cx,ny,kind,seed):
    if kind=='point': p=[(cx-6,ny-50),(cx+22,ny+14),(cx+2,ny+22),(cx-14,ny+14)]
    elif kind=='button': p=[(cx-16,ny+4),(cx,ny+16),(cx+16,ny+4)]
    elif kind=='tiny': p=[(cx-8,ny+6),(cx+2,ny+12),(cx+10,ny+4)]
    elif kind=='bulb':
        b=blob(cx+4,ny+6,36,28,10,seed,0.05); fill(d,b,SKN); ink(d,b,3.5,seed+1,closed=True); ink(d,[(cx-18,ny+22),(cx-10,ny+18)],2.5,seed+2); return
    else: p=[(cx-10,ny-60),(cx+18,ny+6),(cx+26,ny+26),(cx+6,ny+28),(cx-10,ny+18)]
    ink(d,p,4,seed)
def mouth(d,cx,my,expr,seed,w=1.0):
    if expr=='shock':
        m=blob(cx,my+26,46*w,74,14,seed,0.03); fill(d,m,(70,14,22))
        fill(d,blob(cx,my+70,32*w,20,8,seed+1),(196,72,84))                                     # tongue
        fill(d,[(cx-38*w,my-34),(cx+38*w,my-34),(cx+34*w,my-18),(cx-34*w,my-18)],(238,230,214),sharp=True)  # top teeth
        for i in range(-2,3): ink(d,[(cx+i*14*w,my-34),(cx+i*14*w,my-20)],1.6,seed+10+i,col=(140,120,110))
        ink(d,m,4.5,seed+2,closed=True)
    elif expr=='fear':
        m=[(cx-44*w,my+6),(cx-22*w,my-8),(cx,my+4),(cx+22*w,my-8),(cx+44*w,my+6),(cx,my+16)]
        fill(d,m,(70,14,22)); fill(d,[(cx-36*w,my+4),(cx+36*w,my+4),(cx+30*w,my+10),(cx-30*w,my+10)],(238,230,214),sharp=True); ink(d,m,3.5,seed+3,closed=True)
    elif expr=='sad': ink(d,[(cx-40*w,my+14),(cx-10,my-2),(cx+10,my-2),(cx+40*w,my+14)],5,seed+4)
    elif expr=='flat':
        m=[(cx-80*w,my-14),(cx-40*w,my+16),(cx+40*w,my+16),(cx+80*w,my-14),(cx,my)]; fill(d,m,(70,14,22))
        fill(d,[(cx-66*w,my-4),(cx+66*w,my-4),(cx+50*w,my+8),(cx-50*w,my+8)],(238,230,214),sharp=True)
        ink(d,[(cx-84*w,my-16),(cx-40*w,my+18),(cx+40*w,my+18),(cx+84*w,my-16)],4.5,seed+5)
        for s in(-1,1): ink(d,[(cx+s*86*w,my-30),(cx+s*96*w,my-8)],2.5,seed+6+(s>0))
    elif expr=='smile':
        m=[(cx-60*w,my-10),(cx,my+40),(cx+60*w,my-10),(cx,my+2)]; fill(d,m,(70,14,22)); fill(d,[(cx-50*w,my-6),(cx+50*w,my-6),(cx+40*w,my+6),(cx-40*w,my+6)],(238,230,214),sharp=True)
        ink(d,[(cx-64*w,my-12),(cx,my+42),(cx+64*w,my-12)],4.5,seed+8); ink(d,[(cx-60*w,my-12),(cx+60*w,my-12)],3,seed+9)
    elif expr=='angry':
        m=[(cx-46*w,my+8),(cx,my-6),(cx+46*w,my+8),(cx+40*w,my+22),(cx-40*w,my+22)]; fill(d,m,(238,230,214)); ink(d,m,4,seed+10,closed=True)
        ink(d,[(cx-44*w,my+15),(cx+44*w,my+15)],2,seed+11); [ink(d,[(cx+i*15,my+2),(cx+i*15,my+20)],1.6,seed+12+i) for i in range(-2,3)]
    elif expr=='confused': ink(d,[(cx-40*w,my+6),(cx-14,my-4),(cx+10,my+8),(cx+40*w,my-6)],5,seed+13)
    elif expr=='startled':
        m=blob(cx,my+8,20,26,10,seed+14,0.03); fill(d,m,(70,14,22)); ink(d,m,4,seed+15,closed=True)
    else: ink(d,[(cx-36*w,my+2),(cx-8,my+10),(cx+20,my+8),(cx+40*w,my-4)],5,seed+7)
def head(who,expr='neutral',size=760,drape=True,turn=0.0):
    W=H=800; im,d=canvas(W,H); S=SPEC[who]; sd=S['seed']; cx,cy=400,440; rx,ry=S['rx'],S['ry']; fo=turn*rx*0.42
    # back hair / hijab
    if who=='sekar':
        hj=blob(cx,cy+10,rx+95,ry+120,16,sd,0.03); fill(d,hj,(204,192,170))
        if drape: fill(d,[(cx-rx-110,cy+150),(cx+rx+110,cy+150),(cx+rx+190,H),(cx-rx-190,H)],(204,192,170),sharp=True)
        masked(im,(170,156,136),[[(cx+60,0),(W,0),(W,H),(cx-20,H)]],shade_mask(im,hj))
        ink(d,hj,5,sd+1,closed=True)
        for i in range(5): ink(d,[(cx+120+i*22,cy+170),(cx+150+i*30,H-20)],2.4,sd+60+i,col=(140,124,104))
    if who=='wulan':
        fill(d,blob(cx,cy-30,rx+60,ry+50,14,sd+1,0.04),HAIR)
        for s in(-1,1):
            for j in range(6):
                b=blob(cx+s*(rx+40)+s*(j%2)*8,cy+90+j*62,30,38,8,sd+j+(s>0)*9,0.05); fill(d,b,HAIR); ink(d,b,3,sd+40+j+(s>0)*9,closed=True)
            rb=[(cx+s*(rx+40)-30,cy+470),(cx+s*(rx+40),cy+455),(cx+s*(rx+40)+30,cy+470),(cx+s*(rx+40)+30,cy+440),(cx+s*(rx+40)-30,cy+440)]
            fill(d,rb,RED); ink(d,rb,2.8,sd+55+(s>0),closed=True)
    if who=='darmo':
        pass
    # ears
    if S['ears']:
        for s in((-1,) if turn>0.3 else (-1,1)):
            e=blob(cx+s*(rx+2),cy+18,30,46,10,sd+70+(s>0),0.05); fill(d,e,SKN if s<0 else SKS); ink(d,e,3.5,sd+72+(s>0),closed=True)
            ink(d,[(cx+s*(rx+8),cy+4),(cx+s*(rx+16),cy+24),(cx+s*(rx+6),cy+38)],2.2,sd+74+(s>0))
    face=face_pts(cx,cy,rx,ry,S['jaw'],sd+2); fill(d,face,SKN); face_shade(im,face,cx,cy-ry,cy+ry,rx)
    if who=='darmo':
        for s in(-1,1): ink(d,[(cx+s*55,cy+55),(cx+s*85,cy+120),(cx+s*82,cy+170)],3.2,sd+90+(s>0))   # nasolabial folds
        for i in range(3): ink(d,[(cx-70,cy-130+i*20),(cx-10,cy-138+i*20),(cx+60,cy-128+i*20)],2.4,sd+80+i)
        ink(d,[(cx-50,cy+ry-30),(cx,cy+ry-18),(cx+50,cy+ry-30)],2.6,sd+85)            # second chin line
    ink(d,face,5,sd+3,closed=True)
    # cheek ticks
    for s in(-1,1):
        for j in range(3): ink(d,[(cx+s*(rx*0.55)+j*10-10,cy+60),(cx+s*(rx*0.55)+j*10-16,cy+72)],2,sd+110+j+(s>0)*3,col=(170,80,80))
    # front hair / hats
    if who=='dimas':
        h=[(cx-rx-12,cy-40),(cx-rx+10,cy-150),(cx-60,cy-ry-20),(cx+60,cy-ry-25),(cx+rx+5,cy-140),(cx+rx+12,cy-50),(cx+rx-30,cy-110),(cx+60,cy-120),(cx+10,cy-95),(cx-50,cy-120),(cx-rx+30,cy-90)]
        fill(d,h,HAIR); fill(d,[(cx-60,cy-ry+5),(cx+20,cy-ry-10),(cx-10,cy-150)],HAIRL); ink(d,h,3.5,sd+4,closed=True)
        cap=[(cx-rx-10,cy-120),(cx-rx+10,cy-220),(cx-40,cy-ry-60),(cx+80,cy-ry-55),(cx+rx+5,cy-200),(cx+rx+15,cy-120)]
        fill(d,cap,JK); masked(im,JKS,[[(cx+30,0),(W,0),(W,cy),(cx-30,cy)]],shade_mask(im,cap))
        brim=[(cx-rx-30,cy-118),(cx+rx+20,cy-125),(cx+rx+120,cy-95),(cx+rx+90,cy-80),(cx-rx-20,cy-95)]
        fill(d,brim,JKS); ink(d,cap,4.5,sd+5,closed=True); ink(d,brim,4,sd+6,closed=True)
        for i in range(4): ink(d,[(cx-60+i*40,cy-ry-40),(cx-70+i*48,cy-130)],2,sd+7+i,col=(30,36,80))
        d.ellipse([(cx-16)*SS,(cy-200)*SS,(cx+16)*SS,(cy-168)*SS],fill=LAMP); ink(d,blob(cx,cy-184,16,16,8,sd+12,0),2,sd+13,closed=True)
    if who=='sekar':
        ink(d,blob(cx,cy-4,rx+16,ry+14,16,sd+4,0.01),6,sd+5,closed=True)
        fr=[(cx-rx-10,cy-60),(cx-rx+20,cy-ry+10),(cx,cy-ry-26),(cx+rx-20,cy-ry+10),(cx+rx+10,cy-60),(cx+rx-26,cy-ry+30),(cx,cy-ry+10),(cx-rx+26,cy-ry+30)]
        fill(d,fr,(204,192,170)); ink(d,fr[:5],3.5,sd+6)
        d.ellipse([(cx+rx-6)*SS,(cy+ry-10)*SS,(cx+rx+14)*SS,(cy+ry+10)*SS],fill=LAMP)   # small pin
    if who=='wulan':
        h=[(cx-rx-30,cy-20),(cx-rx,cy-140),(cx-40,cy-ry-40),(cx+60,cy-ry-36),(cx+rx+10,cy-130),(cx+rx+30,cy-20),(cx+rx-20,cy-90),(cx+70,cy-110),(cx+30,cy-80),(cx-20,cy-108),(cx-70,cy-84),(cx-rx+10,cy-100)]
        fill(d,h,HAIR); fill(d,[(cx-80,cy-ry-10),(cx+10,cy-ry-24),(cx-40,cy-150)],HAIRL); ink(d,h,3.5,sd+4,closed=True)
        for i in range(6): ink(d,[(cx-110+i*42,cy-ry-10),(cx-104+i*40,cy-110)],2,sd+20+i,col=(70,64,96))
    if who=='bayu':
        h=[(cx-rx-5,cy-60),(cx-rx+20,cy-170),(cx-60,cy-ry-30),(cx+80,cy-ry-30),(cx+rx-10,cy-170),(cx+rx+5,cy-60),(cx+rx-30,cy-130),(cx-rx+30,cy-130)]
        fill(d,h,HAIR); ink(d,h,3.5,sd+4,closed=True)
        rng=np.random.default_rng(sd)
        for i in range(70):   # stubble dots
            a=rng.uniform(0.15,0.85)*np.pi; r=rng.uniform(0.62,0.95)
            x=cx+rx*r*np.cos(a); y=cy+ry*r*np.sin(a)*0.95
            if y>cy+50: d.ellipse([(x-1.6)*SS,(y-1.6)*SS,(x+1.6)*SS,(y+1.6)*SS],fill=(90,50,60))
    if who=='darmo':
        kp=[(cx-rx-6,cy-100),(cx-rx+4,cy-230),(cx+rx-4,cy-230),(cx+rx+6,cy-100)]
        fill(d,kp,(18,16,22),sharp=True); fill(d,[(cx+30,cy-228),(cx+rx-4,cy-228),(cx+rx+6,cy-102),(cx+60,cy-102)],(40,36,50),sharp=True)
        ink(d,kp,4.5,sd+9,closed=True,sharp=True)
        for i in range(10): ink(d,[(cx-rx+20+i*26,cy-215),(cx-rx+24+i*26,cy-205)],1.8,sd+120+i,col=(90,80,100))
        for s in(-1,1): fill(d,blob(cx+s*(rx-4),cy-70,22,26,8,sd+130+(s>0)),(232,232,232))   # white sideburns
    ey=cy-10; big={'wulan':1.18,'bayu':0.85}.get(who,1.0); gap={'bayu':80,'wulan':66,'darmo':62}.get(who,70)*(1-0.22*turn)
    for k,ex in enumerate([cx-gap+fo,cx+gap+fo]):
        eye(d,ex,ey,expr,k,sd+200+k*10,old=(who=='darmo'),big=big*(1-0.25*turn if k==1 else 1))
        brow(d,ex,ey-(6 if who=='bayu' else 0),expr,k,sd+240+k*3,col=(236,236,236) if who=='darmo' else INK,thick=1.4 if who=='bayu' else 1.0)
    nose(d,cx+6+fo*1.3,ey+70,S['nose'],sd+260)
    my=cy+(ry*0.62 if who!='darmo' else ry*0.58)
    if who=='darmo':
        mo=[(cx-80,my-30),(cx-20,my-44),(cx,my-36),(cx+20,my-44),(cx+80,my-30),(cx+60,my-12),(cx,my-24),(cx-60,my-12)]
        mo=[(x+fo,y) for x,y in mo]; mouth(d,cx+fo,my,expr,sd+300,0.9); fill(d,mo,(234,234,234)); ink(d,mo,2.6,sd+310,closed=True)
    else: mouth(d,cx+fo,my,expr,sd+300,(1.15 if who=='bayu' else 1.0)*(1-0.15*turn))
    out=down(im)
    return out.resize((size,size),Image.LANCZOS) if size!=800 else out
# ---------------- bodies (with pose) ----------------
def jacket_torso(d,im,cx,top,hip,sh,sd,col=JK,shade=JKS,patch=True,shirt=SHIRT):
    t=[(cx-sh,top+30),(cx-sh+30,top),(cx+sh-30,top),(cx+sh,top+30),(cx+sh+12,hip),(cx-sh-12,hip)]
    fill(d,t,col); masked(im,shade,[[(cx+sh*0.3,top-20),(cx+sh*2,top-20),(cx+sh*2,hip+20),(cx+sh*0.05,hip+20)]],shade_mask(im,t))
    col_=[(cx-60,top),(cx,top+120),(cx+60,top)]; fill(d,col_,shirt); ink(d,col_,3,sd+1)
    for s in(-1,1):
        lap=[(cx+s*60,top),(cx+s*90,top+10),(cx+s*30,top+150),(cx,top+120)]; fill(d,lap,JKL if s<0 else shade); ink(d,lap,3.5,sd+2+(s>0),closed=True)
        pk=[(cx+s*sh*0.35,hip-170),(cx+s*sh*0.85,hip-170),(cx+s*sh*0.85,hip-90),(cx+s*sh*0.35,hip-90)]; ink(d,pk,3,sd+4+(s>0),closed=True,sharp=True)
    ink(d,[(cx,top+120),(cx+3,hip)],3,sd+6); 
    for i in range(8): ink(d,[(cx-6,top+150+i*((hip-top-160)/8)),(cx+6,top+150+i*((hip-top-160)/8))],1.8,sd+30+i)   # zipper ticks
    if patch:
        d.ellipse([(cx-sh*0.75)*SS,(top+70)*SS,(cx-sh*0.35)*SS,(top+110)*SS],fill=LAMP); ink(d,blob(cx-sh*0.55,top+90,sh*0.2,20,10,sd+7,0),2.5,sd+8,closed=True)
    ink(d,t,5,sd,closed=True)
    for i in range(5): ink(d,[(cx-sh+20,hip-40-i*14),(cx-sh+60,hip-34-i*14)],2,sd+40+i,col=shade)   # cloth fold ticks
def legs(d,cx,hip,foot,spread,sd,col=PANT,shade=PANTS):
    for s in(-1,1):
        l=[(cx+s*8,hip),(cx+s*(spread+40),hip),(cx+s*(spread+30),foot-30),(cx+s*(spread-50),foot-30),(cx+s*10,hip+40)]
        fill(d,l,col if s<0 else shade); ink(d,l,4,sd+s+5,closed=True,sharp=True)
        ink(d,[(cx+s*(spread-10),hip+180),(cx+s*(spread+5),hip+260)],2.4,sd+20+(s>0))
        shoe(d,cx+s*(spread-10),foot,s,sd+30+(s>0))
def figure(who,expr='neutral'):
    W,H=900,1900; im,d=canvas(W,H); cx=450; sd={'dimas':1000,'sekar':1100,'wulan':1200,'bayu':1300,'darmo':1400}[who]
    hs={'bayu':800,'darmo':740,'wulan':760,'sekar':780,'dimas':780}[who]
    top={'bayu':760,'darmo':760,'wulan':760,'sekar':800,'dimas':770}[who]
    foot=H-60; hip=top+430
    if who=='dimas':
        sh=150; legs(d,cx,hip,foot,70,sd)
        tube(d,[(cx-sh+10,top+40),(cx-sh-30,top+230),(cx-sh-20,hip-30)],78,62,JK,sd+50,JKS)
        hand(d,cx-sh-20,hip+5,np.pi/2,1.1,sd+60)
        jacket_torso(d,im,cx,top,hip,sh,sd)
        tube(d,[(cx+sh-10,top+40),(cx+sh+90,top+160),(cx+sh+90,top-30)],78,62,JK,sd+70,JKS)   # arm raised, selfie
        hand(d,cx+sh+92,top-70,-np.pi/2,1.1,sd+80,grip=True)
        cam=[(cx+sh+40,top-190),(cx+sh+170,top-190),(cx+sh+170,top-90),(cx+sh+40,top-90)]
        fill(d,cam,(22,20,28),sharp=True); ink(d,cam,4,sd+90,closed=True,sharp=True)
        d.ellipse([(cx+sh+75)*SS,(top-175)*SS,(cx+sh+135)*SS,(top-115)*SS],fill=(52,70,130)); d.ellipse([(cx+sh+95)*SS,(top-160)*SS,(cx+sh+110)*SS,(top-145)*SS],fill=PALE)
        d.ellipse([(cx+sh+150)*SS,(top-182)*SS,(cx+sh+162)*SS,(top-170)*SS],fill=RED)
    elif who=='sekar':
        sh=140; skirt=[(cx-sh-10,hip-20),(cx+sh+10,hip-20),(cx+sh+60,foot-30),(cx-sh-60,foot-30)]
        fill(d,skirt,PANT); masked(im,PANTS,[[(cx+20,hip-40),(W,hip-40),(W,H),(cx+60,H)]],shade_mask(im,skirt)); ink(d,skirt,4.5,sd+1,closed=True,sharp=True)
        for i in range(4): ink(d,[(cx-80+i*55,hip+80),(cx-100+i*65,foot-60)],2.4,sd+10+i)
        for s in(-1,1): shoe(d,cx+s*60,foot,s,sd+20+(s>0))
        jacket_torso(d,im,cx,top,hip,sh,sd,patch=False)
        hj=[(cx-sh-10,top-120),(cx+sh+10,top-120),(cx+sh+20,top+250),(cx,top+300),(cx-sh-20,top+250)]
        fill(d,hj,(204,192,170)); masked(im,(170,156,136),[[(cx+30,top-40),(W,top-40),(W,top+320),(cx-10,top+320)]],shade_mask(im,hj)); ink(d,hj,4.5,sd+30,closed=True)
        clip=[(cx-110,top+200),(cx+70,top+170),(cx+100,top+400),(cx-80,top+430)]       # clipboard hugged
        fill(d,clip,(150,110,80),sharp=True); fill(d,[(cx-90,top+215),(cx+60,top+190),(cx+85,top+385),(cx-62,top+410)],PALE,sharp=True); ink(d,clip,4,sd+31,closed=True,sharp=True)
        for i in range(5): ink(d,[(cx-60,top+250+i*30),(cx+50,top+235+i*30)],2,sd+32+i,col=(120,110,110))
        for s in(-1,1):
            tube(d,[(cx+s*(sh-10),top+40),(cx+s*(sh+20),top+220),(cx-s*20,top+330)],72,58,JK,sd+40+(s>0),JKS)
            hand(d,cx-s*30,top+330,np.pi if s>0 else 0,1.0,sd+50+(s>0),grip=True)
    elif who=='wulan':
        sh=125; skirt=[(cx-sh-10,hip-20),(cx+sh+10,hip-20),(cx+sh+70,foot-30),(cx-sh-70,foot-30)]
        fill(d,skirt,(108,80,130)); masked(im,(76,56,100),[[(cx+20,hip-40),(W,hip-40),(W,H),(cx+60,H)]],shade_mask(im,skirt)); ink(d,skirt,4.5,sd+1,closed=True,sharp=True)
        rng=np.random.default_rng(sd)
        for i in range(90):   # dotted pattern on skirt (real pattern)
            x=rng.uniform(cx-sh-40,cx+sh+40); y=rng.uniform(hip+10,foot-60)
            if abs(x-cx)<(sh+10)+(y-hip)/(foot-hip)*60: d.ellipse([(x-5)*SS,(y-5)*SS,(x+5)*SS,(y+5)*SS],fill=(214,200,220))
        for s in(-1,1): shoe(d,cx+s*55,foot,s,sd+20+(s>0),col=(110,40,40))
        cd=[(cx-sh,top+30),(cx+sh,top+30),(cx+sh+12,hip),(cx-sh-12,hip)]
        fill(d,cd,(150,132,176)); masked(im,(110,94,140),[[(cx+30,top),(W,top),(W,hip+40),(cx,hip+40)]],shade_mask(im,cd))
        fill(d,[(cx-50,top+20),(cx+50,top+20),(cx+30,hip),(cx-30,hip)],SHIRT,sharp=True); ink(d,cd,4.5,sd+3,closed=True)
        for i in range(6): ink(d,[(cx-sh+16,top+70+i*50),(cx-sh+30,top+74+i*50)],2,sd+60+i)   # knit ticks
        for s in(-1,1):   # hands clasped at chin (nervous)
            tube(d,[(cx+s*(sh-10),top+40),(cx+s*(sh+30),top+200),(cx+s*30,top+60)],64,52,(150,132,176),sd+40+(s>0),(110,94,140))
        hand(d,cx-20,top+20,-np.pi/2,0.95,sd+50,grip=True); hand(d,cx+20,top+30,-np.pi/2+0.2,0.95,sd+51,grip=True)
    elif who=='bayu':
        sh=210; legs(d,cx,hip,foot,95,sd)
        jacket_torso(d,im,cx,top,hip,sh,sd)
        tube(d,[(cx-sh+10,top+40),(cx-sh-40,top+240),(cx-sh-30,hip-10)],100,82,JK,sd+50,JKS); hand(d,cx-sh-30,hip+30,np.pi/2,1.3,sd+60)
        tube(d,[(cx+sh-10,top+40),(cx+sh+40,top+240),(cx+sh+50,hip-30)],100,82,JK,sd+70,JKS); hand(d,cx+sh+50,hip,np.pi/2,1.3,sd+80,grip=True)
        fl=[(cx+sh+30,hip+20),(cx+sh+80,hip+20),(cx+sh+85,hip+190),(cx+sh+25,hip+190)]; fill(d,fl,(70,70,84),sharp=True); ink(d,fl,4,sd+90,closed=True,sharp=True)
        d.ellipse([(cx+sh+28)*SS,(hip+180)*SS,(cx+sh+82)*SS,(hip+205)*SS],fill=LAMP)
    else:  # darmo
        sh=135; sar=[(cx-sh-10,hip-30),(cx+sh+10,hip-30),(cx+sh+30,foot-40),(cx-sh-30,foot-40)]
        fill(d,sar,(110,52,62)); 
        for i in range(7): ink(d,[(cx-sh+i*45,hip-20),(cx-sh+5+i*48,foot-50)],3,sd+10+i,col=(70,26,36))    # plaid
        for j in range(8): ink(d,[(cx-sh-12,hip+20+j*75),(cx+sh+12,hip+20+j*75)],3,sd+20+j,col=(150,80,80))
        masked(im,(76,34,44),[[(cx+40,hip-40),(W,hip-40),(W,H),(cx+80,H)]],shade_mask(im,sar)); ink(d,sar,4.5,sd+1,closed=True,sharp=True)
        for s in(-1,1):
            sd_=[(cx+s*40-36,foot-40),(cx+s*40+40,foot-40),(cx+s*40+44,foot+5),(cx+s*40-40,foot+5)]; fill(d,sd_,(80,56,40),sharp=True); ink(d,sd_,3,sd+30+(s>0),closed=True,sharp=True)
        kk=[(cx-sh,top+30),(cx+sh,top+30),(cx+sh+6,hip),(cx-sh-6,hip)]; fill(d,kk,(214,208,192)); masked(im,(170,164,150),[[(cx+30,top),(W,top),(W,hip+40),(cx,hip+40)]],shade_mask(im,kk)); ink(d,kk,4.5,sd+3,closed=True)
        ink(d,[(cx,top+20),(cx,top+200)],3,sd+4)
        for i in range(4): d.ellipse([(cx+8)*SS,(top+50+i*40)*SS,(cx+18)*SS,(top+60+i*40)*SS],fill=(120,110,100))
        tube(d,[(cx-sh+10,top+40),(cx-sh-20,top+230),(cx-sh-10,hip-30)],62,50,(214,208,192),sd+50,(170,164,150)); hand(d,cx-sh-10,hip,np.pi/2,0.95,sd+60)
        ink(d,[(cx+sh+90,top+150),(cx+sh+96,foot)],16,sd+70,col=(110,76,50),press=0.1); ink(d,[(cx+sh+90,top+150),(cx+sh+96,foot)],3,sd+71)   # walking stick
        tube(d,[(cx+sh-10,top+40),(cx+sh+40,top+170),(cx+sh+80,top+250)],62,50,(214,208,192),sd+72,(170,164,150)); hand(d,cx+sh+92,top+240,0.3,0.95,sd+80,grip=True)
    h=head(who,expr,800,drape=(who!='sekar')); hh=h.resize((hs,hs),Image.LANCZOS)
    body=down(im); out=Image.new('RGBA',(W,H)); out.alpha_composite(body)
    # neck shadow under chin
    nd=ImageDraw.Draw(out); 
    out.alpha_composite(hh,(cx-hs//2,top-int(hs*0.86)))
    return out
