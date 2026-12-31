"""Surfaces for the yard, painted with noise and a brush filter."""
from lib import *
from PIL import Image
N=512
yy,xx=np.mgrid[0:N,0:N]/N
def out(n,c,kuw=2):
    c=np.clip(c,0,1); c=c if c.ndim==3 else np.stack([c]*3,-1); save_img(f'{TEX}/{n}.png',kuwahara(c,kuw) if kuw else c)
S=spectral
def siding():                                   # 8 boards to the tile
    k=8; f=(yy*k)%1; v=.74+.10*f; v=v-.42*np.exp(-((1-f)/.035)**2)-.20*np.exp(-(f/.10)**2)+.12*np.exp(-((f-.16)/.05)**2)
    b=np.floor(yy*k); r=np.random.default_rng(1).uniform(-.03,.03,k)[b.astype(int)%k]; out('siding',v+r+.10*(S(N,1.3,2,90,2,(1,.12))-.5)+.05*(S(N,2.2,1,12,3)-.5))
def asphalt_shingle():
    k=10; m=6; row=np.floor(yy*k).astype(int); f=(yy*k)%1; r=np.random.default_rng(4); off=r.uniform(0,1,k)[row%k]; u=(xx*m+off)%m; t=np.floor(u).astype(int)%m; fu=u%1
    tone=r.uniform(-.10,.10,(k,m))[row%k,t]; v=.62+tone+.10*f-.36*np.exp(-((1-f)/.05)**2)-.30*np.exp(-(np.minimum(fu,1-fu)/.025)**2)*(f>.0)+.30*(S(N,.4,30,250,5)-.5)+.16*(S(N,2.2,1,10,6)-.5); out('roof',v)
def lawn():
    a=S(N,.7,14,200,11); b=S(N,2.2,1,14,12); fl=S(N,.6,20,220,13,(1,.35)); v=.50+.95*(a-.5)+.7*(fl-.5); im=mix(np.array([.30,.40,.16]),np.array([.58,.66,.27]),np.clip(v,0,1)[...,None])
    im=mix(im,np.array([.62,.58,.30]),(np.clip(b-.60,0,1)*1.6)[...,None]); out('grass',im,2)
def dirt():
    v=.55+.5*(S(N,1.2,3,160,21)-.5)+.5*(S(N,2.4,1,10,22)-.5); im=mix(np.array([.42,.32,.23]),np.array([.70,.57,.43]),np.clip(v,0,1)[...,None]); out('dirt',im)
def concrete():
    v=.66+.26*(S(N,.5,20,240,31)-.5)+.34*(S(N,2.2,1,16,32)-.5); cr=np.abs(S(N,2.6,2,40,33)-.5); v=v-.34*np.exp(-(cr/.0035)**2)*(S(N,2,1,5,34)>.56); out('concrete',v)
def asphalt():
    v=.52+.5*(S(N,.2,40,256,41)-.5)+.28*(S(N,2.2,1,14,42)-.5); out('asphalt',v,1)
def shag():
    out('shag',.58+.9*(S(N,.7,20,180,51)-.5)+.2*(S(N,2.2,1,10,52)-.5))
def panel():                                    # rec-room panelling
    k=6; f=(xx*k)%1; v=.62-.42*np.exp(-(np.minimum(f,1-f)/.03)**2)+.5*(S(N,1.2,2,120,61,(.07,1))-.5)+np.random.default_rng(3).uniform(-.05,.05,k)[(xx*k).astype(int)%k]; out('panel',v)
def flower():                                   # kitchen wallpaper
    v=np.full((N,N),.80); 
    for i in range(4):
        for j in range(4):
            cx,cy=(i+.5*(j%2)+.25)/4,(j+.5)/4; dx=(xx-cx+.5)%1-.5; dy=(yy-cy+.5)%1-.5; r=np.hypot(dx,dy); a=np.arctan2(dy,dx); v=np.where(r<.052+.018*np.cos(5*a),.56,v); v=np.where(r<.018,.95,v)
    out('wallpaper',v+.08*(S(N,2,1,20,71)-.5),1)
def plaid():
    a=lambda t:(np.abs(((t*4)%1)-.5)<.16)*.16+(np.abs(((t*4+.5)%1)-.5)<.04)*.2; out('plaid',.45+a(xx)+a(yy)+.3*(S(N,.6,20,200,81)-.5),1)
def webbing():
    k=6; fx,fy=(xx*k)%1,(yy*k)%1; ov=(np.floor(xx*k)+np.floor(yy*k))%2; e=lambda f:np.exp(-(np.minimum(f,1-f)/.07)**2); out('webbing',.78-.34*np.where(ov,e(fx),e(fy))-.12*np.where(ov,e(fy),e(fx))+.1*(S(N,1,10,120,91)-.5),1)
def grey(n,o,tone=.62):
    a=np.asarray(Image.open(f'{TEX}/{n}.png').convert('RGBA')).astype(float)/255; l=a[...,:3]@np.array([.35,.5,.15]); m=(l*a[...,3]).sum()/a[...,3].sum(); l=np.clip(tone+(l-m)*1.35,.12,1); a[...,:3]=l[...,None]; save_img(f'{TEX}/{o}.png',a)
for f in (siding,asphalt_shingle,lawn,dirt,concrete,asphalt,shag,panel,flower,plaid,webbing): f()
grey('c_leaves','leafcard'); grey('c_grass','grasscard')
def boards2():                                  # porch planks, painted grey some summers ago
    k=8; f=(xx*k)%1; b=(xx*k).astype(int)%k; r=np.random.default_rng(6).uniform(-.05,.05,k)[b]; v=.66+r-.42*np.exp(-(np.minimum(f,1-f)/.035)**2)+.22*(S(N,1.2,3,150,111,(.05,1))-.5)+.20*(S(N,2.0,1,20,112)-.5); w=np.clip((S(N,1.7,2,60,113,(.3,1))-.62)*5,0,1); out('boards2',v*(1-w*.22),1)
def sky(W=2048,H=1024):
    """after rain: one soft lid of cloud, a paler seam low in the north-west where the day went. x runs the way Blender's environment map does"""
    v,u=np.mgrid[0:H,0:W]; az=-(((u+.5)/W)-.5)*TAU; el=(.5-(v+.5)/H)*math.pi; ad=np.abs(np.angle(np.exp(1j*(az-math.radians(118))))); e=np.degrees(el)
    base=lambda stops:np.stack([np.interp(e,[s[0] for s in stops],lin([int(s[1][i:i+2],16)/255 for s in stops])) for i in (1,3,5)],-1)
    far=base([(-20,'#5d635f'),(-1,'#a3aaa6'),(6,'#b0b7b4'),(20,'#9ba4a4'),(45,'#828c90'),(90,'#6f7a80')]); lit=base([(-20,'#6a6a62'),(-2,'#e2dccb'),(5,'#dcd8ca'),(14,'#c6c8c0'),(30,'#a6adac'),(60,'#879196'),(90,'#6f7a80')])
    w=np.exp(-(ad/1.25)**2)[...,None]; im=far*(1-w)+lit*w
    wrap2=lambda a:np.concatenate([a]*2,1); n1=wrap2(S(1024,2.5,2,40,101,(1.2,.42))); n2=wrap2(S(1024,2.0,4,120,103,(1.3,.55))); c=(n1-.5)*.85+(n2-.5)*.40; k=np.clip((e+4)/14,0,1)*np.clip((88-e)/25,0,1); im=im*(1+.62*c*k)[...,None]
    im=im*mix(np.ones(3),np.array([1.03,1.0,.96]),np.clip(c*3*k,0,1)[...,None]); save_img(f'{TEX}/sky.png',srgb(im)); a=srgb(im); a+=(np.random.default_rng(1).random(a.shape)-.5)/255; save_img(f'{ASSETS}/sky.webp',a,96)
boards2(); sky()
