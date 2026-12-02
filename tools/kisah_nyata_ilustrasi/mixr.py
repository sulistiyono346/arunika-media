import json, os
import numpy as np, scipy.io.wavfile as wav
from scipy.signal import butter, lfilter
SR=44100; LEAD=0.3; TOTAL=float(os.environ["TOTAL"])
sr,vo=wav.read("vo.wav"); vo=vo.astype(np.float64)/32768
N=int(TOTAL*SR); ov=np.zeros(N); s=int(LEAD*SR); ov[s:s+len(vo)]=vo[:N-s]; ov*=0.707/np.abs(ov).max()
t=np.arange(N)/SR; rng=np.random.default_rng(7)
def lp(x,fc,o=2):
    b,a=butter(o,fc/(SR/2),"low"); return lfilter(b,a,x)
def bp(x,lo,hi,o=2):
    b,a=butter(o,[lo/(SR/2),hi/(SR/2)],"band"); return lfilter(b,a,x)
ts=json.load(open("timing.json")); T_RES=ts[59]["start"]+LEAD  # "KALI INI" -> mayor
minor=[[110,130.81,164.81],[87.31,130.81,174.61],[98,123.47,146.83],[82.41,123.47,164.81]]
major=[[130.81,164.81,196],[98,123.47,146.83],[110,130.81,164.81],[87.31,110,130.81]]
bar=60/72*4; mu=np.zeros(N)
for i in range(int(TOTAL/bar)+1):
    a0=int(i*bar*SR); a1=min(N,int((i+1)*bar*SR))
    if a0>=N: break
    c=(major if i*bar>=T_RES else minor)[i%4]
    tt=t[a0:a1]-i*bar; env=np.minimum(1,tt/0.8)*np.minimum(1,(bar-tt)/0.8)
    for f in c:
        mu[a0:a1]+=env*(np.sin(2*np.pi*f*tt)+0.4*np.sin(2*np.pi*2*f*tt)+0.15*np.sin(2*np.pi*3*f*tt))/3
    for k in range(2):
        p0=a0+int(k*bar/2*SR); L=int(1.2*SR)
        if p0+L>N: continue
        tp=np.arange(L)/SR; f=c[(k*2)%3]*4
        mu[p0:p0+L]+=0.25*np.exp(-tp*3)*np.sin(2*np.pi*f*tp)
mu=lp(mu,1800); mu*=0.25/np.abs(mu).max()
env=np.sqrt(np.maximum(lp(ov**2,8),0)); env=lp(np.clip(env/0.05,0,1),3)
mu*=1-0.75*np.clip(env,0,1); mu*=np.minimum(1,t/1.0)*np.minimum(1,(TOTAL-t)/1.2)
sfx=np.zeros(N)
def add(x,at,g):
    i=int(at*SR); j=min(N,i+len(x))
    if i<N: sfx[i:j]+=g*x[:j-i]
def pop():
    L=int(.12*SR); tp=np.arange(L)/SR; return np.exp(-tp*35)*np.sin(2*np.pi*(880+600*np.exp(-tp*40))*tp)
def whoosh():
    L=int(.45*SR); tp=np.arange(L)/SR; return bp(rng.standard_normal(L),400,4000)*np.sin(np.pi*tp/tp[-1])**2*.5
def ding():
    L=int(.9*SR); tp=np.arange(L)/SR; return (np.sin(2*np.pi*1318.5*tp)+.5*np.sin(2*np.pi*1975.5*tp))*np.exp(-tp*4)/1.5
def splash():
    L=int(1.1*SR); tp=np.arange(L)/SR; n=rng.standard_normal(L)
    return (lp(n,1800)*np.exp(-tp*4)*1.2+bp(n,2000,7000)*np.exp(-tp*7)*0.4)
def thud():
    L=int(.5*SR); tp=np.arange(L)/SR; return np.sin(2*np.pi*(60+80*np.exp(-tp*20))*tp)*np.exp(-tp*8)
F={"pop":pop,"whoosh":whoosh,"ding":ding,"splash":splash,"thud":thud}
for e in json.load(open("events.json")): add(F[e["sfx"]](),e["t"],e.get("gain",.35))
m=ov+mu+sfx; m*=0.89/np.abs(m).max()
wav.write("mix.wav",SR,(np.stack([m,m],1)*32767).astype(np.int16)); print("ok")
