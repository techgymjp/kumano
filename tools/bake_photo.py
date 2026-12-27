"""実写素材(CC0)から地面・岩・樹皮のテクスチャを作る。 python3 tools/bake_photo.py <素材フォルダ>
素材: Poly Haven の mossy_rock, bark_brown_02, rock_05, forrest_ground_03, aerial_grass_rock (2K JPG)
出力: 色 name.webp(1024) / name_l.webp(512, 軽量版) / 法線 name_n.webp(1024)"""
import sys,os,numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
from scipy.ndimage import gaussian_filter
A=sys.argv[1]; O=os.path.join(os.path.dirname(__file__),'..','assets','tex'); N=1024
def rd(p): return np.asarray(Image.open(p).convert('RGB').resize((N,N),Image.LANCZOS))/255.
def src(n):
    d=f'{A}/{n}_2k_jpg/'; f={k.lower():k for k in os.listdir(d)}
    c,nr,ao=(rd(d+f[f'{n}_{k}_2k.jpg']) for k in('diff','nor','ao')); return c*(.35+.65*ao),nr
def lum(c): return c@np.array([.3,.59,.11])
def flat(c,s=90): # 大きなむらを消して繰り返しを目立たなくする
    l=lum(c); g=gaussian_filter(l,s,mode='wrap'); return c*(l.mean()/g)[...,None]
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def sat(c,k): l=lum(c)[...,None]; return l+(c-l)*k
def ramp(l,cols): # 明るさに色を割り当てる
    q=np.argsort(np.argsort(l.ravel())).reshape(l.shape)/l.size; xs=np.linspace(0,1,len(cols)); return np.stack([np.interp(q,xs,[c[i] for c in cols]) for i in range(3)],-1)
H=lambda h: [int(h[i:i+2],16)/255 for i in(0,2,4)]
def out(n,c,nr=None,mean=None):
    if mean: c=c*(mean/lum(c).mean())
    im=Image.fromarray((np.clip(c,0,1)*255).astype('uint8')); im.save(f'{O}/{n}.webp',quality=80,method=6); im.resize((512,512),Image.LANCZOS).save(f'{O}/{n}_l.webp',quality=76,method=6)
    if nr is not None: Image.fromarray((np.clip(nr,0,1)*255).astype('uint8')).save(f'{O}/{n}_n.webp',quality=84,method=6)
def green(c): return ss(.02,.12,c[...,1]-c[...,2])
def bark():
    c,n=src('bark_brown_02'); c=flat(c,120); l=lum(c)[...,None]; g=ss(.0,.06,c[...,1]-c[...,0])[...,None]; brown=l*np.array([1.28,.98,.76]); c=brown*(1-g*.55)+c*g*.55; out('bark',c,n,.36)
def stone():
    c,n=src('mossy_rock'); c=flat(c); y=green(c)[...,None]; l=lum(c)[...,None]; gray=l*np.array([1.02,1.0,.95]); moss=l*np.array([.82,1.08,.42]); c=gray*(1-y*.3)+moss*y*.3; out('stone',c,n,.40)
def rock():
    c,n=src('mossy_rock'); r,_=src('rock_05'); c=flat(np.rot90(c)); l=lum(c); k=lum(flat(r)); y=green(c)[...,None]; b=(l*(.6+.4*k/k.mean()))[...,None]*np.array([1.03,1.,.94]); b=b*(1-y*.3)+c*y*.3
    nn=np.rot90(n).copy(); x=nn[...,0].copy(); nn[...,0]=1-nn[...,1]; nn[...,1]=x; out('rock',b,nn,.42)
def litter():
    c,n=src('forrest_ground_03'); c=flat(c); l=lum(c); l=l.mean()+(l-l.mean())*1.5; d=ramp(l,[H('20140c'),H('4a3221'),H('6b4b31'),H('86613f'),H('b08c60')]); out('litter',d*.8+sat(c,1.)*.12,n,.29)
def path():
    c,n=src('rock_05'); f,m=src('forrest_ground_03'); c=flat(c); f=flat(f); l=lum(c)*.55+lum(f)*.45; l=l.mean()+(l-l.mean())*1.4; d=ramp(l,[H('3a2f26'),H('6d5b4a'),H('85715d'),H('9c8973'),H('c4b49c')]); out('path',d,np.clip(n+m-.5,0,1),.42)
def moss():
    c,n=src('aerial_grass_rock'); c=flat(c,60); l=lum(c); l=l-gaussian_filter(l,14,mode='wrap')*.7; d=ramp(l,[H('141e08'),H('2b3d10'),H('42571a'),H('5c7326'),H('93a24a')]); out('moss',d,n,.27)
def grass():
    c,n=src('aerial_grass_rock'); c=np.flip(c,0); n=np.flip(n,0).copy(); n[...,1]=1-n[...,1]; c=flat(c,70); y=green(c)[...,None]; l=lum(c); d=ramp(l-gaussian_filter(l,20,mode='wrap')*.6,[H('20260f'),H('46501f'),H('66702f'),H('838943'),H('b7ad72')]); out('grass',d*(.55+.45*y)+c*(1-y)*.45,n,.36)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as x: [f.result() for f in [x.submit(g) for g in(bark,stone,rock,litter,path,moss,grass)]]
