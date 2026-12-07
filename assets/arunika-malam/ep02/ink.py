import numpy as np
from PIL import Image, ImageDraw, ImageChops
SS=2
INK=(23,11,8); COB=(35,48,102); DEEP=(16,20,46); SKIN=(222,136,104); SKINS=(160,88,92)
PALE=(236,224,196); LAMP=(240,178,74); RED=(178,52,40); HAIR=(30,20,36)
def lin(pts,n=10,closed=False):
    P=np.array(pts,float)
    if closed: P=np.vstack([P,P[0]])
    out=[]
    for i in range(len(P)-1):
        for t in np.linspace(0,1,n,endpoint=False): out.append(P[i]*(1-t)+P[i+1]*t)
    if not closed: out.append(P[-1])
    return np.array(out)
def cr(pts,n=10,closed=False,sharp=False):
    if sharp: return lin(pts,n,closed)
    P=np.array(pts,float)
    if closed: P=np.vstack([P[-1],P,P[0],P[1]])
    else: P=np.vstack([P[0],P,P[-1]])
    out=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1],P[i],P[i+1],P[i+2]
        for t in np.linspace(0,1,n,endpoint=False):
            t2,t3=t*t,t*t*t
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t2+(-p0+3*p1-3*p2+p3)*t3))
    if not closed: out.append(P[-2])
    return np.array(out)
def ink(d,pts,w=4,seed=0,closed=False,col=INK,press=0.45,sharp=False):
    c=cr(pts,10,closed,sharp)*SS; n=len(c)
    if n<3: return
    rng=np.random.default_rng(seed)
    tg=np.gradient(c,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True)+1e-9
    nm=np.stack([-tg[:,1],tg[:,0]],1)
    u=np.linspace(0,1,n)
    prof=(1-press)+press*np.sin(np.pi*u) if not closed else (1-press)+press*(0.5+0.5*np.sin(2*np.pi*u*2+seed))
    if not closed: prof*=np.clip(np.minimum(u,1-u)*8,0.15,1)
    j=np.convolve(rng.normal(0,0.18,n),np.ones(5)/5,'same')
    wv=w*SS*0.5*prof*(1+j)
    wob=np.convolve(rng.normal(0,0.35*SS,n),np.ones(7)/7,'same')[:,None]*nm
    L=c+nm*wv[:,None]+wob; R=c-nm*wv[:,None]+wob
    d.polygon([tuple(p) for p in np.vstack([L,R[::-1]])],fill=col)
def fill(d,pts,col,closed=True,sharp=False):
    c=cr(pts,8,closed,sharp)*SS; d.polygon([tuple(p) for p in c],fill=col)
def blob(cx,cy,rx,ry,k=12,seed=0,lump=0.06,rot=0):
    rng=np.random.default_rng(seed); a=np.linspace(0,2*np.pi,k,endpoint=False)
    r=1+rng.normal(0,lump,k)
    x=rx*r*np.cos(a); y=ry*r*np.sin(a)
    cs,sn=np.cos(rot),np.sin(rot)
    return [(cx+x[i]*cs-y[i]*sn, cy+x[i]*sn+y[i]*cs) for i in range(k)]
def ticks(d,x0,y0,x1,y1,n,seed,col=INK,ln=10,w=2.5,ang=0.0):
    rng=np.random.default_rng(seed)
    for i in range(n):
        x=rng.uniform(x0,x1); y=rng.uniform(y0,y1); a=ang+rng.normal(0,0.25)
        l=ln*rng.uniform(0.6,1.2)
        ink(d,[(x,y),(x+l*np.cos(a),y+l*np.sin(a))],w,seed*1000+i)
def canvas(W,H,col=(0,0,0,0)):
    im=Image.new('RGBA',(W*SS,H*SS),col); return im,ImageDraw.Draw(im)
def down(im): return im.resize((im.width//SS,im.height//SS),Image.LANCZOS)
def masked(base,layer_col,mask_pts_list,clip_mask):
    """paint color into base where polygon AND clip_mask"""
    m=Image.new('L',base.size,0); dm=ImageDraw.Draw(m)
    for pts in mask_pts_list: dm.polygon([(x*SS,y*SS) for x,y in pts],fill=255)
    m=ImageChops.multiply(m,clip_mask)
    base.paste(Image.new('RGBA',base.size,layer_col+(255,)),(0,0),m)
