import numpy as np
from PIL import Image, ImageDraw
from ink import *
import chars2 as C
D2R=np.pi/180
P={'dimas':dict(sh=150,hw=55,tor=430,ua=220,la=200,th=300,sn=290,aw=(74,58),lw=(92,74),top=C.JK,tops=C.JKS,low='pants',hs=700),
   'sekar':dict(sh=140,hw=50,tor=430,ua=210,la=195,th=290,sn=280,aw=(70,56),lw=(84,70),top=C.JK,tops=C.JKS,low='skirt',skirt=C.PANT,hs=700),
   'wulan':dict(sh=125,hw=46,tor=400,ua=200,la=185,th=280,sn=270,aw=(62,50),lw=(78,64),top=(150,132,176),tops=(110,94,140),low='skirt',skirt=(108,80,130),dots=True,hs=690),
   'bayu':dict(sh=210,hw=80,tor=450,ua=240,la=215,th=320,sn=300,aw=(100,82),lw=(116,94),top=C.JK,tops=C.JKS,low='pants',hs=730),
   'darmo':dict(sh=135,hw=52,tor=420,ua=210,la=195,th=290,sn=280,aw=(62,50),lw=(80,66),top=(214,208,192),tops=(170,164,150),low='sarung',skirt=(110,52,62),hs=680)}
IDLE=dict(lean=0,head=0,la=(-8,-4,'open'),ra=(8,4,'open'),ll=(-4,-4),rl=(4,4))
POSES={
 'idle':IDLE,
 'walk':dict(lean=3,head=0,la=(22,30,'open'),ra=(-22,-6,'open'),ll=(-24,-14),rl=(22,34)),
 'run':dict(lean=12,head=-6,la=(-55,40,'fist'),ra=(50,-40,'fist'),ll=(-42,-4),rl=(55,-30),y=-30),
 'bow':dict(lean=32,head=10,la=(15,15,'open'),ra=(25,25,'open'),ll=(-3,-3),rl=(3,3)),
 'sit':dict(lean=-4,head=0,la=(25,70,'open'),ra=(-25,-70,'open'),ll=(-80,-5),rl=(-86,-8),y=230,stone=True),
 'take':dict(lean=40,head=12,la=(-10,-10,'open'),ra=(45,30,'open'),ll=(-50,10),rl=(35,-20),y=130),
 'point':dict(lean=0,head=-4,la=(-10,-5,'open'),ra=(95,92,'point'),ll=(-6,-6),rl=(8,8)),
 'hold':dict(lean=0,head=0,la=(-10,-6,'open'),ra=(150,200,'camera'),ll=(-5,-5),rl=(5,5)),
 'talk':dict(lean=-2,head=5,la=(-40,-100,'spread'),ra=(40,100,'spread'),ll=(-5,-5),rl=(5,5)),
 'startle':dict(lean=-10,head=-10,la=(-140,-170,'spread'),ra=(140,170,'spread'),ll=(-5,-5),rl=(40,-10),y=-40,expr='shock',ticks=True),
}
def vec(a): return np.array([np.sin(a*D2R),np.cos(a*D2R)])
def torso_layer(who,view):
    p=P[who]; W,H=900,700; im,d=canvas(W,H); cx=450; top=60; hip=top+p['tor']
    if view=='back':
        t=[(cx-p['sh'],top+30),(cx-p['sh']+30,top),(cx+p['sh']-30,top),(cx+p['sh'],top+30),(cx+p['sh']+12,hip),(cx-p['sh']-12,hip)]
        fill(d,t,p['top']); C.masked(im,p['tops'],[[(cx+p['sh']*0.3,0),(W,0),(W,H),(cx,H)]],C.shade_mask(im,t)); ink(d,t,5,9,closed=True)
        ink(d,[(cx,top+20),(cx,hip)],2.5,8); ink(d,[(cx-p['sh']+10,top+90),(cx+p['sh']-10,top+90)],2.5,7)
        if who=='sekar':
            hj=[(cx-p['sh']-10,top-110),(cx+p['sh']+10,top-110),(cx+p['sh']+20,top+300),(cx,top+330),(cx-p['sh']-20,top+300)]; fill(d,hj,(204,192,170)); ink(d,hj,4.5,6,closed=True)
    elif who=='darmo':
        kk=[(cx-p['sh'],top+30),(cx+p['sh'],top+30),(cx+p['sh']+6,hip),(cx-p['sh']-6,hip)]; fill(d,kk,p['top']); C.masked(im,p['tops'],[[(cx+40,0),(W,0),(W,H),(cx+10,H)]],C.shade_mask(im,kk)); ink(d,kk,4.5,3,closed=True)
        ink(d,[(cx,top+20),(cx,top+200)],3,4)
        for i in range(4): d.ellipse([(cx+8)*SS,(top+50+i*40)*SS,(cx+18)*SS,(top+60+i*40)*SS],fill=(120,110,100))
    elif who=='wulan':
        cd=[(cx-p['sh'],top+30),(cx+p['sh'],top+30),(cx+p['sh']+12,hip),(cx-p['sh']-12,hip)]
        fill(d,cd,p['top']); C.masked(im,p['tops'],[[(cx+30,0),(W,0),(W,H),(cx,H)]],C.shade_mask(im,cd))
        fill(d,[(cx-50,top+20),(cx+50,top+20),(cx+30,hip),(cx-30,hip)],C.SHIRT,sharp=True); ink(d,cd,4.5,3,closed=True)
    else:
        C.jacket_torso(d,im,cx,top,hip,p['sh'],C.SPEC[who]['seed']+900,patch=(who!='sekar'))
        if who=='sekar':
            hj=[(cx-p['sh']-10,top-110),(cx+p['sh']+10,top-110),(cx+p['sh']+20,top+250),(cx,top+300),(cx-p['sh']-20,top+250)]
            fill(d,hj,(204,192,170)); C.masked(im,(170,156,136),[[(cx+30,0),(W,0),(W,H),(cx-10,H)]],C.shade_mask(im,hj)); ink(d,hj,4.5,31,closed=True)
    return down(im),(cx,hip),(cx,top)
_cache={}
def figure(who,pose='idle',expr=None,view='front',W=1400,H=2000):
    p=P[who]; q=dict(IDLE); q.update(POSES[pose] if isinstance(pose,str) else pose)
    expr=expr or q.get('expr','neutral')
    im,d=canvas(W,H); sd=C.SPEC[who]['seed']+3000
    hipx,hipy=W/2,H-80-p['th']-p['sn']+q.get('y',0)
    hip=np.array([hipx,hipy]); lean=q['lean']
    up=-vec(-lean)*1.0  # unit toward head
    neck=hip+np.array([np.sin(lean*D2R),-np.cos(lean*D2R)])*p['tor']
    perp=np.array([np.cos(lean*D2R),np.sin(lean*D2R)])
    shL=neck-perp*(p['sh']-25)+np.array([0,40]); shR=neck+perp*(p['sh']-25)+np.array([0,40])
    hL=hip-perp*p['hw']; hR=hip+perp*p['hw']
    if q.get('stone'):
        st=blob(hipx-10,hipy+120,260,110,12,sd,0.1); fill(d,st,(80,84,110)); fill(d,blob(hipx-80,hipy+70,110,40,8,sd+1,0.1),(120,120,150)); ink(d,st,4,sd+2,closed=True)
    def leg(h,a):
        k=h+vec(a[0])*p['th']; f=k+vec(a[1])*p['sn']; return k,f
    kL,fL=leg(hL,q['ll']); kR,fR=leg(hR,q['rl'])
    def arm(s,a):
        e=s+vec(a[0])*p['ua']; w=e+vec(a[1])*p['la']; return e,w
    eL,wL=arm(shL,q['la']); eR,wR=arm(shR,q['ra'])
    # legs / skirt
    if p['low']=='pants':
        for (h,k,f),s,col in [((hL,kL,fL),-1,C.PANT),((hR,kR,fR),1,C.PANTS)]:
            C.tube(d,[tuple(h),tuple(k),tuple(f)],p['lw'][0],p['lw'][1],col,sd+10+s)
            C.shoe(d,f[0],f[1]+10,1 if view!='back' and (s>0 or abs(q['ll'][1])<20) else -1,sd+20+s)
    else:
        for f,s in [(fL,-1),(fR,1)]: C.shoe(d,f[0],f[1]+10,s,sd+20+s,col=(110,40,40) if who=='wulan' else ((80,56,40) if who=='darmo' else (30,24,30)))
        lo=min(kL[1],kR[1])
        hem_l=np.array([min(fL[0],kL[0])-70,max(fL[1],fR[1])-40]); hem_r=np.array([max(fR[0],kR[0])+70,max(fL[1],fR[1])-40])
        if q.get('stone'): hem_l=np.array([min(kL[0],kR[0])-80,hipy+60]); hem_r=np.array([max(kL[0],kR[0])+40,hipy+140])
        sk=[tuple(hL-perp*20-np.array([0,20])),tuple(hR+perp*20-np.array([0,20])),tuple(hem_r),tuple(hem_l)]
        fill(d,sk,p['skirt'],sharp=True)
        if who=='darmo':
            for i in range(7):
                t=i/6; a=np.array(sk[0])*(1-t)+np.array(sk[1])*t; b=np.array(sk[3])*(1-t)+np.array(sk[2])*t; ink(d,[tuple(a),tuple(b)],3,sd+40+i,col=(70,26,36))
            for j in range(1,7):
                t=j/7; a=np.array(sk[0])*(1-t)+np.array(sk[3])*t; b=np.array(sk[1])*(1-t)+np.array(sk[2])*t; ink(d,[tuple(a),tuple(b)],3,sd+50+j,col=(150,80,80))
        if p.get('dots'):
            rng=np.random.default_rng(sd)
            for i in range(80):
                u,v=rng.random(),rng.random(); a=np.array(sk[0])*(1-u)+np.array(sk[1])*u; b=np.array(sk[3])*(1-u)+np.array(sk[2])*u; x,y=a*(1-v)+b*v
                d.ellipse([(x-5)*SS,(y-5)*SS,(x+5)*SS,(y+5)*SS],fill=(214,200,220))
        ink(d,sk,4.5,sd+30,closed=True,sharp=True)
    out=down(im)
    # torso layer rotated about hip
    key=(who,view)
    if key not in _cache: _cache[key]=torso_layer(who,view)
    tl,(tx,ty),_=_cache[key]
    r=tl.rotate(-lean,resample=Image.BICUBIC,center=(tx,ty))
    def drawarm(s,e,w,a,front=True):
        im2,d2=canvas(W,H)
        C.tube(d2,[tuple(s),tuple(e),tuple(w)],p['aw'][0],p['aw'][1],p['top'],sd+60+int(s[0])%7,p['tops'])
        hk=a[2]; ang=np.arctan2(*(w-e)[::-1])
        if hk=='camera':
            C.hand(d2,w[0],w[1],ang,1.05,sd+70,grip=True)
            cp=w+np.array([-60,-110]); cam=[tuple(cp+[-70,-50]),tuple(cp+[70,-50]),tuple(cp+[70,50]),tuple(cp+[-70,50])]
            fill(d2,cam,(22,20,28),sharp=True); ink(d2,cam,4,sd+71,closed=True,sharp=True); d2.ellipse([(cp[0]-30)*SS,(cp[1]-30)*SS,(cp[0]+30)*SS,(cp[1]+30)*SS],fill=(52,70,130)); d2.ellipse([(cp[0]+50)*SS,(cp[1]-42)*SS,(cp[0]+62)*SS,(cp[1]-30)*SS],fill=RED)
        else: C.hand(d2,w[0],w[1],ang,1.05 if who!='bayu' else 1.3,sd+72+int(w[0])%5,kind=hk if hk in('point','fist','spread') else None)
        return down(im2)
    if view=='back':
        out.alpha_composite(drawarm(shL,eL,wL,q['la'])); out.alpha_composite(drawarm(shR,eR,wR,q['ra']))
        out.alpha_composite(r,(int(hipx-tx),int(hipy-ty)))
    else:
        back_first = q['la'][0]>30 or view=='34'
        if back_first: out.alpha_composite(drawarm(shL,eL,wL,q['la']))
        out.alpha_composite(r,(int(hipx-tx),int(hipy-ty)))
        if not back_first: out.alpha_composite(drawarm(shL,eL,wL,q['la']))
        out.alpha_composite(drawarm(shR,eR,wR,q['ra']))
    # head
    hs=p['hs']
    if view=='back': hd=head_back(who,hs)
    else: hd=C.head(who,expr,800,drape=(who!='sekar'),turn=0.8 if view=='34' else 0).resize((hs,hs),Image.LANCZOS)
    hd=hd.rotate(-(q['head']+lean*0.5),resample=Image.BICUBIC)
    out.alpha_composite(hd,(int(neck[0]-hs/2),int(neck[1]-hs*0.86+40)))
    if q.get('ticks'):
        im3,d3=canvas(W,H)
        for i,(x,y,a) in enumerate([(neck[0]-260,neck[1]-520,-2.3),(neck[0]+260,neck[1]-520,-0.8),(neck[0],neck[1]-640,-1.57)]):
            ink(d3,[(x,y),(x+60*np.cos(a),y+60*np.sin(a))],7,sd+90+i)
        out.alpha_composite(down(im3))
    return out
def head_back(who,hs):
    W=H=800; im,d=canvas(W,H); S=C.SPEC[who]; sd=S['seed']+700; cx,cy=400,440; rx,ry=S['rx'],S['ry']
    if who=='sekar':
        b=blob(cx,cy+10,rx+95,ry+120,16,sd,0.03); fill(d,b,(204,192,170)); C.masked(im,(170,156,136),[[(cx+60,0),(W,0),(W,H),(cx-20,H)]],C.shade_mask(im,b)); ink(d,b,5,sd+1,closed=True)
    else:
        for s in(-1,1):
            if S['ears']: e=blob(cx+s*(rx+2),cy+18,30,46,10,sd+5+(s>0),0.05); fill(d,e,C.SKN); ink(d,e,3.5,sd+7+(s>0),closed=True)
        f=C.face_pts(cx,cy,rx,ry,S['jaw'],S['seed']+2); fill(d,f,C.SKS if who=='darmo' else C.SKN); ink(d,f,5,sd+2,closed=True)
        hair=blob(cx,cy-30 if who!='darmo' else cy-80,rx+10,ry*0.9 if who!='darmo' else ry*0.5,14,sd+3,0.04)
        if who!='darmo': fill(d,hair,HAIR); ink(d,hair,4,sd+4,closed=True)
        for i in range(8): ink(d,[(cx-rx*0.7+i*rx*0.2,cy-ry*0.7),(cx-rx*0.7+i*rx*0.2+6,cy+ry*0.3)],2,sd+10+i,col=(70,64,96))
        if who=='wulan':
            for s in(-1,1):
                for j in range(6): b=blob(cx+s*50,cy+120+j*62,30,38,8,sd+20+j,0.05); fill(d,b,HAIR); ink(d,b,3,sd+30+j,closed=True)
        if who=='dimas':
            cap=[(cx-rx-10,cy-100),(cx-rx+10,cy-210),(cx,cy-ry-60),(cx+rx-10,cy-210),(cx+rx+10,cy-100)]; fill(d,cap,C.JK); ink(d,cap,4.5,sd+40,closed=True)
            ink(d,[(cx-40,cy-110),(cx+40,cy-110)],6,sd+41,col=(30,36,80))
        if who=='darmo':
            kp=[(cx-rx-6,cy-100),(cx-rx+4,cy-230),(cx+rx-4,cy-230),(cx+rx+6,cy-100)]; fill(d,kp,(18,16,22),sharp=True); ink(d,kp,4.5,sd+42,closed=True,sharp=True)
            fill(d,blob(cx,cy+90,rx-20,40,10,sd+43),(232,232,232))
    return down(im).resize((hs,hs),Image.LANCZOS)
