import numpy as np,sys,time; from numba import njit; from PIL import Image
from things import ln,box,cap,cyl,sm,rot
from pack import km,fs,r5,bgr,UI
@njit(cache=False)
def chair(x,y,z):  # origin at floor, facing -z
    d=box(x,y-.46,z,.24,.035,.23,.02); a=box(x,y-.86,z-.22-.12*(y-.5),.23,.36,.035,.03); d=min(d,a)
    for sx in(-.2,.2):
        for sz in(-.19,.19): d=min(d,cap(x,y,z,sx,0,sz,sx*.95,.46,sz,.018,.022))
        d=min(d,cap(x,y,z,sx*1.18,.68,-.2,sx*1.18,.66,.17,.02,.02)); d=min(d,cap(x,y,z,sx*1.15,.45,.17,sx*1.18,.66,.17,.018,.018))
    return d
@njit(cache=False)
def room(x,y,z,t):
    d=9.;m=0
    q=y
    if q<d:d=q;m=1
    q=4.2-z
    if q<d:d=q;m=2
    q=3.1-abs(x-.2)
    if q<d:d=q;m=2
    q=2.9-y
    if q<d:d=q;m=6
    q=box(x+.1,y-.74,z-1.4,2.3,.035,.62,.02)
    if q<d:d=q;m=3
    for i in range(3):
        q=cap(x,y,z,-1.9+i*1.8,.0,1.4,-1.9+i*1.8,.72,1.4,.09,.05)
        if q<d:d=q;m=3
    for i in range(5):  # far side
        cx=-1.95+.92*i; q=chair(x-cx,y,-(z-2.35)*-1.) 
        if q<d:d=q;m=4
    for i in range(4):  # near side, the fifth pulled out
        cx=-1.95+.92*i
        if i==2: continue
        q=chair(x-cx,y,-(z-.45))
        if q<d:d=q;m=4
    c,s=.90,.436; X=x-.18;Z=z+.42; px=X*c+Z*s;pz=-X*s+Z*c; q=chair(px,y,-pz)
    if q<d:d=q;m=4
    q=max(box(px,y-.80,-pz-.27-.12*(y-.5)+.0,.275,.40,.075+.012*np.sin(px*38)*(1.25-y),.05),y-1.24)*.7   # the coat
    q=sm(q,cap(px,y,-pz,-.26,1.12,-.27,-.31,.60,-.30,.07,.055),.06); q=sm(q,cap(px,y,-pz,.26,1.12,-.27,.31,.58,-.26,.07,.055),.06); q=min(q,cap(px,y,-pz,-.13,1.22,-.31,.13,1.22,-.31,.045,.045))
    if q<d:d=q;m=5
    q=box(px,y-1.10,-pz+.40,.075,.028,.012,.003)
    if q<d:d=q;m=7
    q=max(abs(ln(x-.15,(y-1.62)*1.15,z-.55)-.26)-.012,1.60-y)
    if q<d:d=q;m=8
    q=cap(x,y,z,.15,1.84,.55,.15,2.9,.55,.012,.012)
    if q<d:d=q;m=8
    q=box(x+.95,y-.80,z-1.25,.17,.02,.12,.01)
    if q<d:d=q;m=7
    q=box(x-.75,y-.79,z-1.35,.14,.03,.1,.01)
    if q<d:d=q;m=9
    return d,m
@njit(cache=False)
def dock(x,y,z,t):
    d=9.;m=0; q=y
    if q<d:d=q;m=11
    for s in(-.72,.72):
        q=box(x-s,y-.09,z,.035,.07,30,.01)
        if q<d:d=q;m=8
    k=z-np.round(z/.6)*.6; q=box(x,y-.02,k,1.1,.035,.11,.01)
    if q<d:d=q;m=10
    # the car, side on at the end
    q=box(x+.1,y-1.75,z-7.5,2.7,1.2,1.2,.05); q=max(q,-box(x+.1,y-1.65,z-6.4,.72,.95,1.4,.02))
    if q<d:d=q;m=12
    for i in range(10):
        q=box(x+.1-(-2.6+i*.58),y-1.75,z-6.28,.03,1.2,.03,.01)
        if q<d and abs(x+.1)>.75:d=q;m=12
    q=box(x-1.35,y-1.65,z-6.22,.72,.95,.05,.01)
    if q<d:d=q;m=13
    for s in(-1.8,-1.1,1.1,1.8):
        q=cyl(x-s,y-.36,z-6.42,.27,.07)
        if q<d:d=q;m=6
        q=cyl(x-s,y-.36,z-6.36,.09,.09)
        if q<d:d=q;m=8
    for i,s in enumerate((-.42,-.12,.18,.46)):
        h=(1.02,1.12,1.06,1.0)[i]; Y=(y-.78)/h; X=(x-s)/h; Z=(z-6.1)/h; q=min(cap(X,Y,Z,-.045,0,0,-.05,.45,0,.04,.055),cap(X,Y,Z,.045,0,0,.05,.45,0,.04,.055)); q=sm(q,box(X,Y-.60,Z,.105,.19,.065,.05),.05); q=min(q,cap(X,Y,Z,-.125,.74,0,-.15,.42,-.03,.038,.03)); q=min(q,cap(X,Y,Z,.125,.74,0,.15,.42,-.03,.038,.03))*h
        if q<d:d=q;m=14+i
        q=ln(X,(Y-.93)*.85,Z)*h-.078
        if q<d:d=q;m=18
    return d,m
ALB=np.array([(0,0,0),(46,38,34),(24,66,50),(96,50,26),(70,42,28),(66,74,92),(40,38,34),(236,224,190),(200,150,70),(150,34,34),(66,50,38),(70,66,60),(104,44,36),(120,54,42),(30,140,136),(110,64,34),(60,64,80),(210,200,176),(206,160,130)],float)/255
@njit(cache=False,parallel=False)
def ren(sc,W,H,o,ta,foc,L,Lc,sky,AA,A,seed,refl):
    np.random.seed(seed); out=np.zeros((H,W,3)); f=ta-o; f/=np.sqrt((f*f).sum()); r=np.array([f[2],0.,-f[0]]); r/=np.sqrt((r*r).sum()); u=np.array([f[1]*r[2]-f[2]*r[1],f[2]*r[0]-f[0]*r[2],f[0]*r[1]-f[1]*r[0]])
    for j in range(H):
        for i in range(W):
            for q in range(AA):
                a=(i+np.random.random()-W/2)/foc;b=-(j+np.random.random()-H/2)/foc; D=f+a*r+b*u; D/=np.sqrt((D*D).sum()); P=o.copy(); w=np.ones(3)
                for bn in range(2):
                    T=0.;hit=False;m=0
                    for k in range(130):
                        d,m=(room if sc==0 else dock)(P[0],P[1],P[2],0.) if False else (room(P[0],P[1],P[2],0.) if sc==0 else dock(P[0],P[1],P[2],0.))
                        if d<.0015*(1+T): hit=True;break
                        P=P+D*d*.9;T+=d*.9
                        if T>40: break
                    if not hit:
                        h=max(0.,D[1]); s=np.exp(-h*5); sun=max(0.,D[0]*.0+D[1]*.12+D[2]*.99)**60
                        for c in range(3): out[j,i,c]+=w[c]*(sky[0,c]*(1-s)+sky[1,c]*s+sky[2,c]*sun)
                        break
                    e=.003; n=np.zeros(3)
                    for c in range(3):
                        Q=P.copy();Q[c]+=e;R=P.copy();R[c]-=e; n[c]=(room(Q[0],Q[1],Q[2],0.)[0]-room(R[0],R[1],R[2],0.)[0]) if sc==0 else (dock(Q[0],Q[1],Q[2],0.)[0]-dock(R[0],R[1],R[2],0.)[0])
                    n/=np.sqrt((n*n).sum())+1e-9; ao=0.
                    for k in range(1,6): Q=P+n*.07*k; ao+=max(0,.07*k-(room(Q[0],Q[1],Q[2],0.)[0] if sc==0 else dock(Q[0],Q[1],Q[2],0.)[0]))/2.**k
                    ao=max(.1,1-ao*5); col=np.zeros(3); alb=A[m]**2.2
                    if m==1: g=np.sin(P[0]*9+np.sin(P[2]*3)); alb=alb*(1.+.25*np.sign(np.sin(P[2]*16))+.1*g)
                    if m==2: alb=alb*(1+.25*np.sign(np.sin(P[0]*11)*np.sin(P[1]*11))) if P[1]>.95 else A[3]**2.2*(.55 if abs((P[0]*1.3)%1-.5)>.42 else .8)
                    if m in(3,4): alb=alb*(1+.2*np.sin(P[1]*60+P[0]*9+4*np.sin(P[2]*7)))
                    if m==11: alb=alb*(.6+.8*np.random.random())
                    for l in range(len(L)):
                        lp=L[l,:3]+(np.random.random(3)-.5)*L[l,3]; v=lp-P; dl=np.sqrt((v*v).sum()); v/=dl; nl=(n*v).sum()
                        if nl<=0: continue
                        if sc==0 and l==0 and v[1]<.55: continue
                        sh=1.;s=.02
                        for k in range(40):
                            Q=P+n*.004+v*s; d=room(Q[0],Q[1],Q[2],0.)[0] if sc==0 else dock(Q[0],Q[1],Q[2],0.)[0]
                            if d<.0008: sh=0.;break
                            s+=max(d,.012)
                            if s>dl-.05-(.0 if sc else .0): break
                        hv=v-D; hv/=np.sqrt((hv*hv).sum()); sp=max(0.,(hv*n).sum())**50*(.6 if m in(3,8,4,1) else .05)
                        col+=(alb*nl+sp)*Lc[l]*sh/(dl*dl if L[l,3]<3 else 1.)
                    col+=alb*ao*(sky[3]+sky[4]*max(0.,n[1]*.5+.5)); 
                    if m==8 and sc==0 and P[1]>1.55 and P[1]<1.9 and n[1]<0: col+=np.array([3.,2.1,1.])
                    fr=refl*(1+(n*D).sum())**3 if m in(1,3,4,8) and refl>0 else 0.; out[j,i]+=w*col*(1-fr); w=w*fr
                    if fr<.02: break
                    D=D-2*(D*n).sum()*n; P=P+n*.01
    return out/AA
def finish(im,exp,name):
    im=im*exp; from scipy.ndimage import gaussian_filter
    g=sum(gaussian_filter(np.maximum(im-.8,0),(s,s,0)) for s in(3,9))*.35; im=im+g; im=im*(1+im/12)/(1+im); im=np.clip(im*1.2,0,1)**(1/2.2); np.save(f'build/still_{name}.npy',im); Image.fromarray((im*255).astype(np.uint8)).resize((720,480),0).save(f'build/still_{name}.png')
N=np.array; lamp=N([[.15,1.68,.55,.14],[-1.,2.5,-1.5,.6]]); lc=N([[6.,4.3,2.2],[.35,.75,.7]]); sk=N([[.02,.03,.04]]*3+[[.012,.02,.018],[.01,.016,.018]])
def one(n):
    t=time.time()
    if n=='title': im=ren(0,240,160,N([1.75,1.55,-2.35]),N([-.12,.72,.75]),225.,lamp,lc,sk,20,ALB,1,.55); finish(im,1.9,n)
    if n=='coat': im=ren(0,240,160,N([.72,1.42,-1.62]),N([.12,.90,-.35]),300.,lamp,N([[4.,3.,1.6],[1.6,2.4,2.6]]),sk*1.6,11,ALB,2,.4); finish(im,2.9,n)
    if n=='night': im=ren(1,240,160,N([1.1,1.25,.2]),N([-.15,1.45,6.]),190.,N([[-.0,1.9,7.0,.5],[-4.,9.,0.,2.]]),N([[2.6,1.6,.7],[7.,11.,17.]])*1.,N([[.01,.02,.05],[.03,.06,.10],[0,0,0],[.012,.02,.035],[.01,.015,.03]]),16,ALB,3,.35); finish(im,2.2,n)
    if n=='dawn': im=ren(1,240,160,N([1.1,1.25,.2]),N([-.15,1.45,6.]),190.,N([[-9.,5.,1.,3.5],[-.0,1.9,7.0,.5]]),N([[2.6,1.7,1.0],[.7,.5,.3]]),N([[.16,.30,.52],[1.3,.62,.34],[1.,.8,.5],[.10,.12,.16],[.10,.14,.20]]),16,ALB,4,.35); finish(im,1.6,n)
    print(n,'%.0fs'%(time.time()-t),flush=True)
if __name__=='__main__':
    if sys.argv[1]=='pack':
        o=b'';p=b''
        from PIL import ImageDraw,ImageFont
        for n in('title','night','dawn','coat'):
            im=np.load(f'build/still_{n}.npy').astype(np.float64)
            if n=='title':
                y=np.arange(160)[:,None,None]; X0=84; im*=1-.75*np.clip((y-96)/40,0,1); k=Image.new('L',(960,640)); d=ImageDraw.Draw(k); F=lambda z:ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf',z); x=0
                for t,z in(('T',104),('HE ',79),('F',104),('IFTH ',79),('C',104),('HAIR',79)): d.text((X0+x,540),t,font=F(z),fill=255,anchor='ls'); x+=F(z).getlength(t)+3
                d.line([(X0,556),(X0+x,556)],fill=255,width=4); k=np.asarray(k.resize((240,160),Image.LANCZOS))[...,None]/255.; sh=np.roll(np.roll(k,1,0),1,1); im=im*(1-sh*.9); g=np.array([.98,.84,.52])*(1.1-.35*np.clip((y-112)/24,0,1)); im=im*(1-k)+g*k
            C=r5(km(im.reshape(-1,3),239,16)); C=C[np.argsort(C.sum(1))]; o+=(fs(im,C,.7)+1).astype(np.uint8).tobytes(); p+=bgr(np.vstack([[0,0,0],C,UI])).tobytes()
        open('data/stills.bin','wb').write(o);open('data/stillpal.bin','wb').write(p); print(len(o))
    else:
        for n in sys.argv[1:]: one(n)
