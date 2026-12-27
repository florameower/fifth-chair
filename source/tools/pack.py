# Turn baked floors, monsters and stills into console data: palettes, dithering, mip levels, reflection tables.
import numpy as np,sys,os; from numba import njit; from maps import grid
P=lambda a:a.astype(np.uint8)
def km(X,k,it=14,seed=1):
    r=np.random.default_rng(seed); X=X.astype(np.float32); C=X[r.choice(len(X),k,replace=False)].copy()
    for t in range(it):
        a=near(X,C); n=np.bincount(a,minlength=k); 
        for c in range(3): C[:,c]=np.where(n>0,np.bincount(a,X[:,c],minlength=k)/np.maximum(n,1),C[:,c])
        e=np.where(n<2)[0]; 
        if len(e): d=((X-C[a])**2).sum(1); C[e]=X[np.argsort(-d)[r.integers(0,2000,len(e))]]
    return C
@njit(cache=True,fastmath=True)
def near(X,C):
    o=np.zeros(len(X),np.int64)
    for i in range(len(X)):
        b=1e9
        for j in range(len(C)):
            a0=X[i,0]-C[j,0];a1=X[i,1]-C[j,1];a2=X[i,2]-C[j,2]; d=a0*a0*.9+a1*a1*1.5+a2*a2*.6
            if d<b: b=d;o[i]=j
    return o
@njit(cache=True,fastmath=True)
def fs(im,C,st):   # error diffusion, serpentine
    H,W,_=im.shape; im=im.copy(); o=np.zeros((H,W),np.uint8)
    for y in range(H):
        for q in range(W):
            x=q if y&1==0 else W-1-q; s=1 if y&1==0 else -1; b=1e9;k=0
            for j in range(len(C)):
                a0=im[y,x,0]-C[j,0];a1=im[y,x,1]-C[j,1];a2=im[y,x,2]-C[j,2]; d=a0*a0*.9+a1*a1*1.5+a2*a2*.6
                if d<b: b=d;k=j
            o[y,x]=k
            for c in range(3):
                e=(im[y,x,c]-C[k,c])*st
                if 0<=x+s<W: im[y,x+s,c]+=e*7/16
                if y+1<H:
                    if 0<=x-s<W: im[y+1,x-s,c]+=e*3/16
                    im[y+1,x,c]+=e*5/16
                    if 0<=x+s<W: im[y+1,x+s,c]+=e/16
    return o
def r5(C): return np.clip(np.round(C*31),0,31)/31
def bgr(C): v=np.round(C*31).astype(int); return (v[:,0]|v[:,1]<<5|v[:,2]<<10).astype(np.uint16)
UI=np.array([(8,10,12),(250,244,226),(150,150,144),(222,172,78),(18,44,38),(34,78,64),(206,44,44),(142,92,232),(60,190,180),(84,190,90),(86,120,230),(236,130,50),(46,50,54),(120,88,40),(206,200,180),(232,218,178)],float)/255
MON=['loose','permit','binder','blot','carbon','shell','proxy','deadair','stamp','chair','redtape','clock','agent','sponsor','ledger']; HERO=['santos','welleson','kane','feld']; OBJ=['box','note','key']
def half(a): return ((a[0::2,0::2]**2.2+a[1::2,0::2]**2.2+a[0::2,1::2]**2.2+a[1::2,1::2]**2.2)/4)**(1/2.2)
def sprites():
    T={n:np.load(f'build/th_{n}.npy') for n in MON+HERO+OBJ}; X=[]
    for n,a in T.items(): q=a[a[...,3]>0][:,:3]; X.append(q[np.random.default_rng(1).integers(0,len(q),2600 if n not in HERO else 5000)])
    C=r5(km(np.concatenate(X),64,24)); C=C[np.argsort(C.sum(1))]; np.save('build/gpal.npy',C); o=b''; h='enum{'+','.join('T_'+n.upper() for n in T)+'};\ntypedef struct{u32 off;u8 w,h,n;}Thing;\nstatic const Thing things[]={'
    for n,a in T.items():
        h+='{%d,%d,%d,%d},'%(len(o),a.shape[2],a.shape[1],a.shape[0])
        for f in a: o+=(np.where(f[...,3]>0,fs(f[...,:3].astype(np.float64),C,.7)+176,0)).astype(np.uint8).tobytes()
    small=b''
    for n in HERO:
        f=T[n][0]; a=f[...,3:]; bg=np.array([.13,.24,.21])*(1.25-np.mgrid[0:56,0:56][0][...,None]/70); c=f[...,:3]*a+bg*(1-a); C2=np.vstack([C,UI]); s=c.reshape(28,2,28,2,3).mean((1,3)); small+=(fs(s.astype(np.float64),C2,.6)+176).astype(np.uint8).tobytes(); 
    open('data/things.bin','wb').write(o); open('data/faces.bin','wb').write(small); open('src/things.h','w').write(h+'};\n'); print('sprites',len(o))
GLOSS=[(.30,.22,.14),(.10,.07,.04),(.42,.30,.19),(.50,.38,.24),(.62,.48,.33)]
def level(lv):
    z=np.load(f'build/lv{lv}.npz'); idx=z['idx']; H=z['H'].astype(np.float64)/255; g=grid(lv); G=np.load('build/gpal.npy'); r=np.random.default_rng(lv)
    wl=[(y,x,f) for y in range(16) for x in range(16) for f in range(4) if idx[y,x,f]>=0]; used=[idx[k] for k in wl]
    X=H.reshape(-1,3)[r.integers(0,H.size//3,70000)]; C=np.vstack([[0,0,0],r5(km(X,175,18))]); C[1:]=C[1:][np.argsort(C[1:].sum(1))]
    fi=np.zeros((16,16,4),np.uint16); w=[];w1=[];w2=[]
    for n,(k,i) in enumerate(zip(wl,used)): fi[k]=n; a=H[i]; b=half(a); c=half(b); w.append(fs(a,C[1:],.65).T+1); w1.append(fs(b,C[1:],.5).T+1); w2.append(fs(c,C[1:],.4).T+1)
    F=np.zeros((1024,1024,3)); K=np.zeros((512,512,3))
    for y in range(16):
        for x in range(16):
            if idx[y,x,4]>=0: F[y*64:y*64+64,x*64:x*64+64]=H[idx[y,x,4]]; K[y*32:y*32+32,x*32:x*32+32]=half(H[idx[y,x,5]])
    f1=half(F);f2=half(f1);k1=half(K); q=lambda a,s:P(fs(a,C[1:],s)+1)
    out=[P(np.array(w)),P(np.array(w1)),P(np.array(w2)),q(F,.6),q(f1,.5),q(f2,.4),q(K,.6),q(k1,.4),fi]
    full=np.vstack([C,G,UI]); lc=C**2.2; bl=[]
    for s in GLOSS[lv]:
        t=lc[:,None]*(1-s*.45)+lc[None]*s; bl.append(near(np.clip(t,0,1).reshape(-1,3)**(1/2.2),C[1:]).reshape(176,176)+1)
    B=np.zeros((3,176,256),np.uint8); B[:,:,:176]=np.array(bl); fl=full**2.2; dark=np.array([near((fl*k)**(1/2.2),full[1:240])+1 for k in(.55,.22)]); out+=[B,P(dark),bgr(full)]
    off=[];o=b''
    for a in out: off.append(len(o)); o+=a.tobytes(); o+=b'\0'*(-len(o)%4)
    open(f'data/lv{lv}.bin','wb').write(o); open(f'build/lv{lv}.off','w').write(','.join(map(str,off))); print('level',lv,'faces',len(wl),len(o),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='s': sprites()
    else: [level(int(a)) for a in sys.argv[1:]]
