"""曲・環境音・効果音を合成して mp3 にする(要 ffmpeg)。 python3 tools/bake_audio.py"""
import numpy as np, os, subprocess
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import butter,sosfilt,fftconvolve
SR=32000; O=os.path.join(os.path.dirname(__file__),'..','assets','snd'); R=np.random.default_rng(3); jobs=[]
T=lambda d:np.arange(int(d*SR))/SR
def filt(x,lo=None,hi=None,o=2):
    if lo and hi: s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo: s=butter(o,lo,'high',fs=SR,output='sos')
    else: s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x)
def out(n,x,q=64,peak=.9):
    x=x/np.abs(x).max()*peak; jobs.append((n,(x*32767).astype('<i2').tobytes(),q))
def enc(j): subprocess.run(['ffmpeg','-loglevel','error','-y','-f','s16le','-ar',str(SR),'-ac','1','-i','-','-b:a',f'{j[2]}k',f'{O}/{j[0]}.mp3'],input=j[1],check=True)
def koto(f,d=2.6,v=1):
    n=int(SR/f); N=int(d*SR); b=filt(R.uniform(-1,1,n+64),hi=min(7000,f*14))[64:]; b-=b.mean(); y=np.empty(N); y[:n]=b; g=.996 if f<400 else .993
    p=n
    while p<N: m=min(n,N-p); prev=y[p-n:p]; s=g*.5*(prev+np.roll(prev,1)); y[p:p+m]=s[:m]; p+=m
    y=y*np.minimum(1,(N-np.arange(N))/2000); return y/np.abs(y).max()*v
def fue(f,d,v=1):
    t=T(d); e=np.minimum(1,t/.12)*np.minimum(1,(d-t)/.18); vib=1+.007*np.sin(2*np.pi*5.1*t)*np.minimum(1,t/.6); b=1-.035*np.exp(-t*9); ph=2*np.pi*np.cumsum(f*vib*b)/SR
    y=np.sin(ph)+.35*np.sin(2*ph)+.12*np.sin(3*ph)+.05*np.sin(4*ph); n=filt(R.standard_normal(len(t)),f*.9,f*2.4)*.16; return (y+n)*e*v*.6
def taiko(v=1,f=62,d=.9): t=T(d); return (np.sin(2*np.pi*(f*t+14*(1-np.exp(-t*22))/22*4))*np.exp(-t*6)+filt(R.standard_normal(len(t)),hi=900)*np.exp(-t*45)*.9)*v
def tick(v=1): t=T(.09); return filt(R.standard_normal(len(t)),1500,5000)*np.exp(-t*70)*v
IR=lambda d:R.standard_normal(int(d*SR))*np.exp(-T(d)*6.5/d)
def song(name,bpm,scale,root,seed,drums,flute,dens,wet=.25):
    r=np.random.default_rng(seed); beat=60/bpm; bars=16; D=bars*4*beat; N=int(D*SR); y=np.zeros(N)
    def put(x,t,g=1): i=int(t*SR)%N; k=np.arange(len(x)); np.add.at(y,(i+k)%N,x*g)
    F=lambda k:root*2**((scale[k%5]+12*(k//5))/12)
    motif=[[(b*.5,int(r.integers(4,11))) for b in range(8) if r.random()<dens or b in(0,)] for _ in range(3)]
    for b in range(bars):
        m=motif[[0,1,0,2][b%4]]; sh=[0,0,-1,1][b//4]
        for t,k in m: put(koto(F(k+sh),2.4),(b*4+t*(1 if b%4<3 else 1))*beat,.42)
        for t,k in((0,0),(2,2 if b%2 else 3)): put(koto(F(k)/1,3),(b*4+t)*beat,.45)
        if b%4==3: 
            for q in range(5): put(koto(F(9-q),1.6),(b*4+3+q*.16)*beat,.28)
        if drums:
            for t,v in[(0,1),(1.5,.6),(2,.8),(3,.55),(3.5,.5)] if drums>1 else [(0,.8),(2.5,.5)]: put(taiko(v),(b*4+t)*beat,.7)
            for q in range(8 if drums>1 else 4): put(tick(.5 if q%2 else .28),(b*4+q*(.5 if drums>1 else 1)+.5)*beat,.5)
        if flute and b%4 in(0,1,2) and b>=4:
            for t,k,l in[(0,[7,9,6][b%4],2.2),(2.3,[8,7,5][b%4],1.6)]: put(fue(F(k)*1,l*beat),(b*4+t)*beat,.34*flute)
    ir=IR(1.8); w=fftconvolve(np.tile(y,2),ir)[N:2*N]; y=y+w/np.abs(w).max()*np.abs(y).max()*wet; loop(name,y,80)
def loop(name,y,q=64):
    p=int(.12*SR); out(name,np.concatenate([y[-p:],y,y[:p]]),q)
yo=[0,2,5,7,9]; miyako=[0,1,5,7,8]; ritsu=[0,2,5,7,10]
song('bgm_dawn',104,yo,146.8,4,1,1,.62); song('bgm_run',132,ritsu,146.8,11,2,.8,.72); song('bgm_deep',96,miyako,130.8,5,1,1.1,.5,.4); song('bgm_storm',146,miyako,146.8,21,2,.7,.8)
# 環境音(継ぎ目のないループ)
def nl(d,f):
    p=int(.6*SR); x=f(R.standard_normal(int(d*SR)+p)); a=x[:p]*np.linspace(0,1,p)+x[-p:]*np.linspace(1,0,p); return np.concatenate([a,x[p:-p]])
def add(y,x,t,g): i=int(t*SR); k=np.arange(len(x)); np.add.at(y,(i+k)%len(y),x*g)
def lfo(n,k,a): t=np.arange(n)/n; return 1+a*sum(np.sin(2*np.pi*(j*t+R.random())) for j in k)/len(k)
r=nl(9,lambda x:filt(x,900,9000)*.5+filt(x,hi=500)*.5)
for _ in range(500): t=T(.03); add(r,np.sin(2*np.pi*R.uniform(1500,4500)*t)*np.exp(-t*180),R.uniform(0,8.3),R.uniform(.1,.5))
loop('amb_rain',r); 
s=nl(9,lambda x:filt(x,300,2600)); s*=lfo(len(s),(7,13,23,31),.7)
for _ in range(260): t=T(.07); f=R.uniform(400,1400); add(s,np.sin(2*np.pi*(f*t+f*3*t*t))*np.exp(-t*45),R.uniform(0,8.3),R.uniform(.1,.35))
loop('amb_river',s); loop('amb_fall',nl(8,lambda x:filt(x,60,700)*1.6+filt(x,700,6000)*.7))
w=nl(12,lambda x:filt(x,120,700)); w*=lfo(len(w),(1,2,3,5),1.4)**2; loop('amb_wind',w)
b=nl(14,lambda x:filt(x,2000,5000)*.05)
def hoke():
    a=T(1.1); x=np.sin(2*np.pi*1450*a)*np.sin(np.pi*np.minimum(1,a/1.1))**.5*.6; f=np.interp(T(.42),[0,.08,.16,.26,.42],[2300,3300,2500,3500,2100]); return np.concatenate([x,np.zeros(1500),np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*T(.42)/.42)**.5])
add(b,hoke(),2,.8); add(b,hoke()*.4,9,.8)
for _ in range(16):
    t0=R.uniform(0,13); f=R.uniform(3000,5200)
    for k in range(R.integers(2,6)): t=T(.09); add(b,np.sin(2*np.pi*(f*t+R.uniform(-6000,6000)*t*t))*np.sin(np.pi*t/.09),t0+k*.13,.22)
loop('amb_bird',b)
c=nl(10,lambda x:filt(x,3800,6500,4)); t=np.arange(len(c))/SR; c*=(1+.8*np.sign(np.sin(2*np.pi*42*t)))*lfo(len(c),(2,3,5),.7); loop('amb_cicada',c)
v=nl(12,lambda x:filt(x,80,3500)); tt=np.arange(len(v))/len(v); v*=.18+np.clip(np.sin(2*np.pi*2*tt),0,1)**2+.6*np.clip(np.sin(2*np.pi*(3*tt+.3)),0,1)**3; loop('amb_wave',v)
n=nl(8,lambda x:filt(x,hi=300)*.15); t=np.arange(len(n))/SR
for f,m in((2900,5),(3350,7)): n+=np.sin(2*np.pi*f*t)*np.clip(np.sin(2*np.pi*m*t*2),0,1)*np.clip(np.sin(2*np.pi*t*(3 if m==5 else 4)/8*2),0,1)*.15
loop('amb_night',n)
# 効果音
E=lambda x,d,p=1:x*(1-np.arange(len(x))/len(x))**p*np.exp(-np.arange(len(x))/SR*d)
def sweep(f0,f1,d): t=T(d); return np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*t/d)/SR)
t=T(.25); out('jump',E(filt(R.standard_normal(len(t)),500,2500)*.8+sweep(260,620,.25)*.35,9))
out('land',E(filt(R.standard_normal(int(.2*SR)),hi=500),22)); t=T(.5); out('grab',E(filt(R.standard_normal(len(t)),700,4000)*(1+np.sin(2*np.pi*23*t)),6)+np.pad(taiko(.4,110,.3),(0,int(.2*SR))))
x=np.zeros(int(.5*SR)); 
for k,f in enumerate((1318,1976)): t=T(.4); add(x,np.sin(2*np.pi*f*t)*np.exp(-t*11)+.3*np.sin(4*np.pi*f*t)*np.exp(-t*18),k*.06,.6)
out('mikan',x); x=np.zeros(int(1.6*SR)); 
for k in range(5): add(x,koto(293.7*2**(yo[k]/12)*2,1.1),k*.07,.6)
out('item',x); t=T(1.6); out('bell',sum(np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,d in((2093,3),(3150,4),(4710,6),(5630,8)))*(1+.6*np.sin(2*np.pi*9*t)))
out('hit',E(filt(R.standard_normal(int(.4*SR)),hi=1400)*1.3,10)+np.pad(taiko(1,75,.4),(0,0))[:int(.4*SR)]); t=T(.6); out('slip',E(np.sin(2*np.pi*np.cumsum(900-900*t+160*np.sin(2*np.pi*14*t))/SR)*.5+filt(R.standard_normal(len(t)),1800,5000)*.5,3))
t=T(1.7); g=np.cumsum(70+45*np.sin(np.pi*t/1.7)+9*R.standard_normal(len(t)).cumsum()/60)/SR; s=((g%1)*2-1)+.6*R.standard_normal(len(t)); out('roar',filt(filt(s*(1+.7*np.sin(2*np.pi*27*t)),90,1300),hi=1100)*np.sin(np.pi*np.minimum(1,t/1.7))**.7)
t=T(.75); out('horn',np.tanh(sum(np.sign(np.sin(2*np.pi*f*t))*.4+np.sin(2*np.pi*f*t) for f in(392,494)))*np.minimum(1,np.minimum(t/.02,(.75-t)/.04))); t=T(1.4); e=np.exp(-((t-.7)/.28)**2); out('car',(filt(R.standard_normal(len(t)),200,1800)*1.2+np.sin(2*np.pi*np.cumsum(105-25*np.tanh((t-.7)*6))/SR)*.7)*e)
t=T(3.6); out('thunder',filt(R.standard_normal(len(t)),hi=220)*np.exp(-t*1.1)*(1+1.2*np.abs(np.sin(t*5+np.sin(t*11))))+filt(R.standard_normal(len(t)),hi=2500)*np.exp(-t*7)*.6)
t=T(3.2); f=np.interp(t,[0,.25,1.5,1.7,3.2],[185,220,220,330,325]); ph=2*np.pi*np.cumsum(f*(1+.004*np.sin(2*np.pi*5*t)))/SR; out('horagai',np.tanh((np.sin(ph)+.6*np.sin(2*ph)+.4*np.sin(3*ph)+.2*np.sin(4*ph))*1.4)*np.minimum(1,np.minimum(t/.15,(3.2-t)/.5)))
t=T(3.5); out('gong',sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,a,d in((98,1,1),(147,.6,1.4),(233,.5,2),(311,.3,2.6),(523,.2,4)))+np.pad(taiko(.8),(0,len(t)-int(.9*SR)))); t=T(.35); out('splash',E(filt(R.standard_normal(int(.8*SR)),400,5000),5))
out('caw',np.concatenate([E(filt(np.sign(sweep(620,480,.3))+R.standard_normal(int(.3*SR))*.4,700,3000),1.5),np.zeros(2500),E(filt(np.sign(sweep(600,440,.34))+R.standard_normal(int(.34*SR))*.4,700,3000),1.5)]))
with ThreadPoolExecutor(4) as x: list(x.map(enc,jobs))
