"""Cloth for Josie: denim and corduroy, woven out of sines and noise."""
from lib import *
def denim(n=512):
    y,x=np.mgrid[0:n,0:n]/n*TAU; tw=.5+.5*np.sin(x*64+y*64); wa=.5+.5*np.sin(x*128); no=spectral(n,.6,20,200,3); big=spectral(n,2.4,1,12,4); sl=spectral(n,1.2,2,160,5,(1,.08))
    v=.60+.16*(tw-.5)+.05*(wa-.5)+.42*(no-.5)+.34*(big-.5)+.5*(sl-.5)
    c=np.stack([v*.97,v*1.0,v*1.03],-1); c=c+(np.clip(big-.62,0,1)*.6)[...,None]
    save_img(os.path.join(TEX,'denim.png'),np.clip(c,0,1))
def cord(n=512):
    y,x=np.mgrid[0:n,0:n]/n*TAU; w=np.abs(np.sin(x*12))**.7; no=spectral(n,.8,10,180,7); big=spectral(n,2.2,1,10,8); fl=spectral(n,1,4,120,9,(1,.12))
    v=.30+.42*w+.30*(no-.5)+.30*(big-.5)+.25*(fl-.5); save_img(os.path.join(TEX,'cord.png'),np.clip(np.stack([v]*3,-1),0,1))

def haircard(n=1024,seed=3):
    """four locks side by side: fine strands, ragged at the edges, thinning to nothing at the tip (top row = root)"""
    from scipy.ndimage import distance_transform_edt as edt
    r=np.random.default_rng(seed); N=n; a=np.zeros((N,N)); l=np.zeros((N,N)); y=np.linspace(0,1,N); yi=np.arange(N); X=np.arange(N)
    for c in range(4):
        lo=[r.normal(0,.045) for _ in range(6)]
        for i in range(300):
            x0=r.normal(.5,.19)
            if not .05<x0<.95: continue
            edge=abs(x0-.5)*2; ln=np.clip(r.uniform(.66,.97)-.30*edge*r.uniform(0,1),.3,.97); st=r.uniform(0,.05) if edge<.5 else r.uniform(0,.22); amp=r.normal(0,.030); ph=r.uniform(0,TAU); x=(x0+(.5-x0)*1.30*np.clip(y-.35,0,1)**1.25+amp*np.sin(y*r.uniform(2,7)+ph)*(.2+y))*N/4+c*N/4
            w=r.uniform(1.6,4.2)*np.clip((ln-y)/.4,0,1)**.6*np.clip((y-st+.02)/.06,0,1); tone=.62+lo[int(x0*5.99)]+r.normal(0,.10)
            for dx in range(-3,4):
                xi=np.clip(np.floor(x).astype(int)+dx,c*N//4+3,(c+1)*N//4-4); k=np.clip(w/2-np.abs(xi+.5-x)+.5,0,1); m=k>.05; o=k[m]; l[yi[m],xi[m]]=l[yi[m],xi[m]]*(1-o)*(a[yi[m],xi[m]]>0)+(tone*(o if True else 1)+ (a[yi[m],xi[m]]==0)*tone*(1-o)); a[yi[m],xi[m]]=np.maximum(a[yi[m],xi[m]],o)
    idx=edt(a<.3,return_distances=False,return_indices=True); l=np.where(a<.3,l[idx[0],idx[1]],l); l=np.clip(.60+(l-l.mean())*1.0,.25,.95); save_img(os.path.join(TEX,'haircard.png'),np.stack([l,l,l,a],-1))
def satin(n=512):
    b=spectral(n,2.6,1,10,21,(1,.5)); f=spectral(n,.8,30,240,22,(1,.1)); v=.62+.09*(b-.5)+.05*(f-.5); save_img(os.path.join(TEX,'satin.png'),np.clip(np.stack([v]*3,-1),0,1))
denim(); cord(); haircard(); satin()
