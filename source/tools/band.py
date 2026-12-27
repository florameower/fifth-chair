# A small virtual prog band: strings are physically modelled, amps are waveshaped, everything is synthesized from scratch.
import numpy as np, re
from numba import njit
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
OUT=18157; SR=OUT*2; F=304
mt=lambda n:440*2**((np.asarray(n,float)-69)/12)
def filt(x,f,kind='low',o=2): return sosfilt(butter(o,np.clip(np.asarray(f)/(SR/2),1e-4,.98),kind,output='sos'),x)
def peak(x,f,q,db):
    A=10**(db/40); w=2*np.pi*f/SR; a=np.sin(w)/2/q; c=np.cos(w); s=np.array([[1+a*A,-2*c,1-a*A,1+a/A,-2*c,1-a/A]]); return sosfilt(s/s[0,3],x)
@njit(cache=True)
def ks(f,n,damp,bright,pick,seed,sr):
    np.random.seed(seed); P=sr/f; N=int(P-.5); fr=P-.5-N; d=np.empty(N+2); p=0.
    for i in range(N+2): p+=bright*(np.random.random()*2-1-p); d[i]=p
    k=max(1,int(N*pick)); e=d.copy()
    for i in range(N+2): d[i]=e[i]-e[(i-k)%(N+2)]
    o=np.empty(n); L=N+2; w=0; last=0.; g=.5**(1/(damp*f))
    for i in range(n):
        a=d[(w-N)%L]; b=d[(w-N-1)%L]; v=a+(b-a)*fr; y=g*(.5*v+.5*last) if damp<.2 else g*(.72*v+.28*last); last=v; d[w]=y; w=(w+1)%L; o[i]=v
    return o
@njit(cache=True)
def blsaw(f,sr,ph):
    o=np.empty(len(f)); p=ph
    for i in range(len(f)):
        dt=f[i]/sr; p+=dt
        if p>=1:p-=1
        v=2*p-1
        if p<dt: t=p/dt; v-=t+t-t*t-1
        elif p>1-dt: t=(p-1)/dt; v-=t*t+t+t+1
        o[i]=v
    return o
@njit(cache=True)
def ladder(x,fc,res,sr):
    a=b=c=d=0.; o=np.empty(len(x))
    for i in range(len(x)):
        g=1-np.exp(-6.2832*fc[i]/sr); u=np.tanh(x[i]-res*d); a+=g*(u-a); b+=g*(a-b); c+=g*(b-c); d+=g*(c-d); o[i]=d
    return o
def adsr(n,a,d,s,r):
    t=np.arange(n)/SR; T=n/SR; return np.minimum(1,t/a)*(s+(1-s)*np.exp(-np.maximum(t-a,0)/d))*np.clip((T-t)/r,0,1)
def drive(x,g,bias=.12):
    y=resample_poly(x,2,1)*g; y=np.tanh(y+bias)-np.tanh(bias); y=np.tanh(y*2.2); return resample_poly(y,1,2)
QU={'M':(0,4,7),'m':(0,3,7),'5':(0,7,12),'s2':(0,2,7),'s4':(0,5,7),'M7':(0,4,7,11),'m7':(0,3,7,10),'7':(0,4,7,10),'a9':(0,4,7,14),'m9':(0,3,7,14),'d':(0,3,6),'aug':(0,4,8),'L':(0,4,6,11),'6':(0,4,7,9)}
class Song:
    def __init__(s,name,bpm,key,seed=1): s.name,s.bpm,s.key=name,bpm,key; s.rng=np.random.default_rng(seed); s.ev=[]; s.pos=0.; s.secs=[]
    def step(s): return SR*60/s.bpm/4
    def sec(s,bars,sig,bpm=None,**k):
        if bpm: s.bpm=bpm
        a,b=sig; n16=a*16//b; k.update(bars=bars,sig=sig,n16=n16,tot=bars*n16,t0=s.pos,st=s.step(),key=k.get('key',s.key)); s.secs.append(k); s.pos+=k['tot']*k['st']; return s
    # -- render
    def go(s):
        s.L=int(np.ceil(s.pos/(2*F)))*2*F; sc=s.L/s.pos
        for k in s.secs: k['t0']*=sc; k['st']*=sc
        s.tail=SR*4; s.b={n:np.zeros((2,s.L+s.tail),np.float64) for n in('gtr','bass','drum','lead','slead','org','pad','clean','keys')}
        for i,k in enumerate(s.secs):
            nx=s.secs[(i+1)%len(s.secs)]
            if 'riff'in k: s.guitars(k)
            if 'riff'in k or 'bass' in k: s.bass(k)
            if 'drums'in k: s.drums(k,nx)
            for nm in('lead','slead','lead2'):
                if nm in k: s.mel(k,nm,k[nm])
            if 'org'in k: s.organ(k)
            if 'pad'in k: s.pad(k)
            if 'arp'in k: s.arp(k)
            if 'piano'in k: s.piano(k)
        return s.mix()
    def add(s,bus,x,t,l=1.,r=None):
        r=l if r is None else r; i=int(max(t,0)); n=min(len(x),s.L+s.tail-i)
        if n>0: s.b[bus][0,i:i+n]+=x[:n]*l; s.b[bus][1,i:i+n]+=x[:n]*r
    def toks(s,k,txt):
        T=txt.split(); u=k.get('u',1); out=[]; i=0; j=0; N=k['tot']//u
        full=[T[q%len(T)] for q in range(N)]
        while i<N:
            t=full[i]; j=i+1
            while j<N and full[j]=='-': j+=1
            if t not in('.','-'): out.append((i*u,(j-i)*u,t))
            i=j
        return out
    def guitars(s,k):
        st=k['st']; g=k.get('gg',1.)
        for q,d,t in s.toks(k,k['riff']):
            m=re.match(r'(-?\d+)(.*)',t); n=k['key']+int(m[1]); fl=m[2]; mu='m'in fl; notes=[n,n+7,n+12] if 'p'in fl else [n,n+5] if 'f'in fl else [n,n+12] if 'o' in fl else [n]
            for side in(0,1):
                ln=int(st*d*(.62 if mu else .97)); tail=int(SR*.05); tt=k['t0']+q*st+s.rng.normal(0,.0022)*SR+side*.004*SR
                x=np.zeros(ln+tail)
                for z,m_ in enumerate(notes): x+=ks(mt(m_+s.rng.normal(0,.045)),ln+tail,.09 if mu else 2.6,.55 if mu else .75,.13,int(s.rng.integers(1<<30)),SR)*(1 if z==0 else .8)
                e=np.ones(ln+tail); e[ln:]=np.linspace(1,0,tail)**2; acc=1.15 if 'a' in fl else 1.
                s.add('gtr',x*e*acc*(1.25 if mu else 1.)*g,tt,1-side,side)
    def bass(s,k):
        st=k['st']; src=k.get('bass',k.get('riff')); key=k['key']-12*(0 if k.get('bass8') else 1)
        while key<26: key+=12
        for q,d,t in s.toks(k,src):
            n=key+int(re.match(r'-?\d+',t)[0]); 
            while n<26:n+=12
            ln=int(st*d*(.7 if 'm'in t else .95)); 
            if ln<400: continue
            f=float(mt(n)); x=ks(f,ln,1.2,.5,.2,int(s.rng.integers(1<<30)),SR)*1.1; tt=np.arange(ln)/SR; x+=np.sin(2*np.pi*f*tt)*.55*np.exp(-tt*1.2)+.18*blsaw(np.full(ln,f),SR,.3)
            s.add('bass',x*adsr(ln,.002,1.5,.6,.02),k['t0']+q*st)
    # ---- drums
    kit={}
    def drm(s,n):
        if n in s.kit: return s.kit[n]
        r=np.random.default_rng(sum(map(ord,n))); T=lambda z:np.arange(int(z*SR))/SR
        def modal(t,fs,dc,g): return sum(a*np.sin(2*np.pi*f*t+r.random()*6)*np.exp(-t*c) for f,c,a in zip(fs,dc,g))
        if n=='k': t=T(.32); x=np.sin(2*np.pi*(47*t+3.4*(1-np.exp(-t*48))+.9*(1-np.exp(-t*300))))*np.exp(-t*13)*1.3+filt(r.standard_normal(len(t)),[2200,5200],'band')*np.exp(-t*160)*1.1; x=np.tanh(x*1.6)
        elif n=='s': t=T(.42); nz=r.standard_normal(len(t)); x=(np.sin(2*np.pi*(182*t+.9*(1-np.exp(-t*70))))*np.exp(-t*19)+.5*np.sin(2*np.pi*331*t)*np.exp(-t*26))*.9+filt(nz,[900,7600],'band')*np.exp(-t*15)*.75+filt(nz,3500,'high')*np.exp(-t*60)*.6; x=np.tanh(x*1.7)
        elif n=='g': x=s.drm('s')[:int(.12*SR)]*np.linspace(1,0,int(.12*SR))*.28
        elif n[0]=='t': f={'1':168,'2':128,'3':96,'4':70}[n[1]]; t=T(.55); x=np.tanh(1.6*(np.sin(2*np.pi*(f*t+1.7*(1-np.exp(-t*30))))*np.exp(-t*7.5)+.35*np.sin(2*np.pi*f*1.59*t)*np.exp(-t*12)+filt(r.standard_normal(len(t)),3000)*np.exp(-t*50)*.5))
        else:
            L,dc,lo=dict(h=(.07,75,5200),o=(.5,8,4600),r=(1.1,3.6,3800),b=(1.0,4.2,2600),c=(2.2,2.1,2300),x=(2.0,2.3,2900),z=(1.0,6.,1500))[n]; t=T(L)
            fs=r.uniform(lo*.55,9000,46); m=modal(t,fs,dc*r.uniform(.6,2.2,46),r.uniform(.2,1,46))/6; nz=filt(r.standard_normal(len(t)),lo,'high')*np.exp(-t*dc*1.15)
            x=m*.6+nz*.55
            if n=='b': x=x*.45+modal(t,[1180,1770,2630,3540,4720],[4,5,6,8,9],[.5,.45,.35,.2,.15])*.8
            if n=='z': x=np.tanh(x*2.4)*.7*np.minimum(1,t*200)
            x*=np.minimum(1,t*2500)
        s.kit[n]=x; return x
    PAN=dict(k=(1,1),s=(1,.94),g=(1,.94),t1=(1,.45),t2=(.85,.7),t3=(.65,.9),t4=(.45,1),h=(.95,.5),o=(.95,.5),r=(.45,1),b=(.45,1),c=(1,.5),x=(.5,1),z=(.6,1))
    VOL=dict(k=1.05,s=.95,g=1,t1=.8,t2=.85,t3=.9,t4=.95,h=.26,o=.3,r=.3,b=.34,c=.5,x=.5,z=.55)
    def hit(s,n,t,v=1.): l,r=s.PAN[n]; v*=s.VOL[n]*s.rng.uniform(.9,1.06); s.add('drum',s.drm(n),t+s.rng.normal(0,.0012)*SR,l*v,r*v)
    def drums(s,k,nx):
        st=k['st']; tot=k['tot']; t0=k['t0']; D=k['drums']; fill=k.get('fill',k['n16']//2); fs=tot-fill if fill else tot
        for ln in D:
            n,pat=ln[0],ln[1:].replace(' ','')
            if pat=='=riff':
                src=k.get('bass',k.get('riff')); qs=[(q,1.) for q,d,t in s.toks(k,src)]
            else: qs=[(q,{'x':1.,'X':1.15,'o':.6,'-':0}.get(pat[q%len(pat)],0)) for q in range(tot)]
            for q,v in qs:
                if v and q<fs: s.hit({'T':'t1','U':'t2','V':'t3','W':'t4'}.get(n,n),t0+q*st,v)
        if fill:
            orders=[['s','s','t1','t1','t2','t2','t3','t4'],['s','k','t1','k','t2','k','t4','k'],['t1','t2','k','t3','t4','k','s','s'],['s','t1','t2','t4','s','t1','t2','t4']]; o=orders[int(s.rng.integers(4))]
            dbl=k.get('dbl',0)
            for q in range(fill*(2 if dbl else 1)): s.hit(o[int(q*8/(fill*(2 if dbl else 1)))] if not dbl else o[q%8],t0+(fs+q/(2 if dbl else 1))*st,.72+.4*q/fill/(2 if dbl else 1))
        if k.get('crash',1): s.hit('c' if s.rng.random()<.5 else 'x',t0); 
        if k.get('crash',1)>1:
            for b in range(k['crash'],k['bars'],k['crash']): s.hit('x',t0+b*k['n16']*st,.8)
    # ---- melody
    def mel(s,k,nm,txt):
        st=k['st']; p=0; ev=[]
        for t in txt.split():
            n,_,d=t.partition(':'); d=float(d or 1); sl='~'in n; n=n.replace('~','')
            if n!='r': ev.append([p,d,k['key']+24+int(n),sl])
            p+=d
        syn=nm=='slead'; tot=int(k['tot']*st)+int(.3*SR); f=np.zeros(tot); a=np.zeros(tot); harm=nm=='lead2'
        prev=None
        for q,d,n,sl in ev:
            i=int(q*st); m=min(int((q+d)*st),tot); ln=m-i
            if ln<=0: continue
            t=np.arange(ln)/SR; vib=np.sin(2*np.pi*5.6*t+.4)*np.clip((t-.22)*4,0,1)*(.2 if syn else .3)
            c=np.full(ln,float(n))+vib
            if sl and prev is not None: c+=(prev-n)*np.exp(-t*(16 if syn else 24))
            elif not syn and d>=4: c-=1.6*np.exp(-t*20)
            f[i:m]=c; e=np.minimum(1,t/.004)*(.82+.18*np.exp(-t*6))*np.clip((ln/SR-t)/.012,.0,1); a[i:m]=e; prev=n
        g=f==0; idx=np.where(~g,np.arange(tot),0); np.maximum.accumulate(idx,out=idx); f=f[idx]; f[f==0]=60; hz=mt(f)
        if syn:
            x=blsaw(hz,SR,.1)+.7*blsaw(hz*1.006,SR,.5)+.5*np.sign(blsaw(hz*.5,SR,.2)); x=ladder(x*.5*a,np.clip(hz*3+2200*filt(a,9,o=1),200,7500),1.6,SR); s.add('slead',x*1.1,k['t0'],.8,1)
        else:
            x=(blsaw(hz,SR,.1)+.35*blsaw(hz*2,SR,.3))*a; x=filt(x,[180,4200],'band',1); x=drive(x,3.2)*np.sqrt(np.clip(filt(a,25,o=1),0,1)); x=peak(filt(x,3900,o=3),1100,.8,4)*a**.3; s.add('lead',x*.62,k['t0'],.95 if not harm else .5,.75 if not harm else 1)
    def ch(s,k,key):
        o=[]; p=0; C=k[key].split(); i=0
        while p<k['tot']:
            t=C[i%len(C)]; c,_,d=t.partition(':'); d=float(d or k['n16']); m=re.match(r'(-?\d+)(.*)',c); r=int(m[1]); o.append((p,min(d,k['tot']-p),r,[r+z for z in QU[m[2]or'M']])); p+=d; i+=1
        return o
    def organ(s,k):
        st=k['st']; rh=k.get('orgr')
        for p,d,r,c in s.ch(k,'org'):
            hits=[(p,d)] if not rh else [(p+q,k.get('orgl',1.6)) for q in range(int(d)) if rh[int(p+q)%len(rh)]=='x']
            for q,l in hits:
                n=int(l*st*.97); t=np.arange(n)/SR; x=np.zeros(n)
                for z in c:
                    nn=k['key']+12+z
                    while nn>k['key']+27: nn-=12
                    f=mt(nn); x+=sum(a*np.sin(2*np.pi*f*h*t+h) for h,a in((.5,.5),(1,1),(1.5,.6),(2,.7),(3,.35),(4,.4),(6,.15)))
                x+=np.exp(-t*160)*np.sin(2*np.pi*2600*t)*1.5; s.add('org',x*np.minimum(1,t*400)*np.clip((n/SR-t)*150,0,1)*.12,k['t0']+q*st)
    def pad(s,k):
        st=k['st']; ty=k.get('padt','str')
        for p,d,r,c in s.ch(k,'pad'):
            n=int(d*st*1.12)+2000; t=np.arange(n)/SR; 
            for j,z in enumerate(c+[c[0]+12]):
                nn=k['key']+12+z+(12 if ty=='choir' and z<5 else 0); L=np.zeros(n);R=np.zeros(n)
                for v in range(3):
                    f=mt(nn+.05*np.sin(2*np.pi*(4.6+.4*v)*t+v*2)+.07*(v-1)+.03*np.sin(2*np.pi*.7*t+j)); w=blsaw(f,SR,s.rng.random()); L+=w*(1-.35*v); R+=w*(.3+.35*v)
                e=adsr(n,.11 if ty=='str' else .16,3,.85,.2)
                for q,w in((0,L),(1,R)):
                    if ty=='choir': w=filt(w,[480,880],'band',1)*1.5+filt(w,[1000,1450],'band',1)*.8+filt(w,[2500,3100],'band',1)*.4
                    else: w=filt(filt(w,3200),160,'high',1)
                    s.add('pad',w*e*.075,k['t0']+p*st,1-q,q)
    def arp(s,k):
        st=k['st']; pat=k.get('arpp','0 2 1 3 2 4').split(); u=k.get('arpu',2); inst=k.get('arpi','clean'); i=0; o=k.get('arpo',12)
        for p,d,r,c in s.ch(k,'arp'):
            for q in range(int(d/u)):
                w=pat[i%len(pat)]; i+=1
                if w=='.': continue
                w=int(w); n=k['key']+o+c[w%len(c)]+12*(w//len(c)); 
                if inst=='seq': m=int(u*st*.9); t=np.arange(m)/SR; x=ladder(blsaw(np.full(m,float(mt(n))),SR,0)*.6,900+3800*np.exp(-t*14),2.2,SR)*np.exp(-t*7)*.7; pan=.5+.4*np.sin(i*.7); s.add('keys',x*k.get('arpg',1),k['t0']+(p+q*u)*st,1-pan+.2,pan+.2)
                else: m=int(SR*1.7); x=ks(float(mt(n)),m,1.4,.8,.22,int(s.rng.integers(1<<30)),SR)*adsr(m,.001,1,1,.4)*.8; pan=.5+.35*((i%2)*2-1); s.add('clean',x*k.get('arpg',1)*s.rng.uniform(.85,1.1),k['t0']+(p+q*u)*st,1-pan+.15,pan+.15)
    def piano(s,k):
        p=0; st=k['st']
        for t in k['piano'].split():
            n,_,d=t.replace('~','').partition(':'); d=float(d or 1)
            if n!='r':
                for z in n.split('+'):
                    nn=k['key']+12+int(z); f=float(mt(nn)); m=int(SR*2.6); tt=np.arange(m)/SR; x=sum(np.sin(2*np.pi*f*h*np.sqrt(1+.0004*h*h)*tt+h)*np.exp(-tt*(1.1+f/500+h*.55))/h**1.25 for h in range(1,9)); x+=filt(s.rng.standard_normal(m),1800)*np.exp(-tt*90)*.2
                    e=np.where(tt<d*st*1.6/SR+.1,1,np.exp(-(tt-d*st*1.6/SR-.1)*7)); pan=np.clip((nn-60)/50+.5,.2,.8); s.add('keys',x*e*np.minimum(1,tt*900)*.34,k['t0']+p*st,1.2*(1-pan)+.2,1.2*pan+.2)
            p+=d
    # ---- mix
    def mix(s):
        L=s.L; b={}
        for n,x in s.b.items(): x[:,:s.tail]+=x[:,L:]; b[n]=x[:,:L]
        dup=lambda x:np.concatenate([x[-SR:],x])
        g=[]
        for c in(0,1):
            x=dup(b['gtr'][c]); x=filt(x,140,'high'); x=peak(x,750,.7,5); x=drive(x,9+c); x=filt(x,85,'high',2); x=peak(x,420,.9,-5); x=peak(x,110,1,4); x=peak(x,2600,1,5); x=filt(x,4700,o=5); g.append(x[SR:])
        g=np.array(g)*.33
        x=dup(b['bass'][0]); lo=filt(x,220); hi=filt(drive(filt(x,250,'high'),4.),3000); ba=(lo*.75+hi*.14)[SR:]; ba=np.tanh(ba*1.1)
        env=filt(np.abs(dup(b['drum'][0]))*1.,12)[SR:]; duck=1/(1+.35*np.clip(env,0,1))
        x=dup(b['org'].sum(0)*.5); t=np.arange(len(x))/SR; x=drive(x,1.5,.2); rot=2*np.pi*np.cumsum(5.9+.8*np.sin(t*.4))/SR; org=np.array([filt(x,5200)*(1+.33*np.sin(rot)),filt(x,5200)*(1+.33*np.sin(rot+1.9))])[:,SR:]*.36
        def echo(z,d,fb,cr=1):
            d=int(d); o=z.copy(); w=z.copy()
            for i in range(1,6): w=np.roll(w[::-1] if cr else w,d,axis=1)*fb; o+=w
            return o
        e8=s.secs[0]['st']*3
        lead=b['lead']+.0; lead=lead+.32*(echo(lead,e8,.45)-lead); sl=b['slead']; sl=sl+.35*(echo(sl,e8*4/3,.4)-sl)
        cl=b['clean']; n=np.arange(L)/SR; w=(np.arange(L)-(.011+.003*np.sin(2*np.pi*.6*n))*SR).astype(int)%L; cl=cl+.6*cl[::-1][:,w]; cl=cl+.4*(echo(cl,e8,.45)-cl)
        rr=np.random.default_rng(9); m=int(1.7*SR); tt=np.arange(m)/SR
        ir=np.array([filt(filt(rr.standard_normal(m),5200,o=1)*np.exp(-tt*3.6)*np.minimum(1,tt*60),250,'high') for _ in(0,1)])*.017
        room=np.array([filt(rr.standard_normal(m//5),6500,o=1)*np.exp(-tt[:m//5]*17) for _ in(0,1)])*.03
        cv=lambda z,h:np.array([(lambda y:(y[:L]+np.pad(y[L:2*L],(0,max(0,2*L-len(y))))))(fftconvolve(z[c],h[c])) for c in(0,1)])
        dr=b['drum']; dr=dr+cv(dr,room)*.9
        send=lead*.35+sl*.3+b['pad']*.7+cl*.45+b['keys']*.45+dr*.10+org*.2
        G=dict(gtr=1,bass=1,drum=1,lead=1,slead=1,org=1,pad=1,clean=1,keys=1); G.update(getattr(s,'bal',{}))
        mx=(g*G['gtr']+ba*.62*G['bass'])*duck+dr*.62*G['drum']+lead*.40*G['lead']+sl*.34*G['slead']+org*G['org']+b['pad']*.8*G['pad']+cl*.42*G['clean']+b['keys']*.55*G['keys']+cv(send,ir)*.9
        return mx
def master(mx,name,drv=1.0,D='data/'):
    y=np.array([resample_poly(np.concatenate([c[-2000:],c,c[:2000]]),1,2)[1000:-1000] for c in mx])
    y=np.array([filt2(c) for c in y]); lev=np.sqrt(np.convolve((y**2).mean(0),np.ones(OUT//3)/(OUT//3),'same')); ref=np.percentile(lev,90)
    gain=(ref/np.maximum(lev,ref*.22))**.35; y=y*gain/ref*.30*drv; y=np.tanh(y*1.15); y=y/np.abs(y).max()*.97
    return y
def filt2(c): s=butter(2,28/(OUT/2),'high',output='sos'); return sosfilt(s,c)
STEP=[7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767]
IDX=[-1,-1,-1,-1,2,4,6,8]
SA=np.array(STEP); 
def dtab():
    t=np.zeros((89,16),np.int64); n=np.zeros((89,16),np.int64)
    for i in range(89):
        for c in range(16):
            d=(STEP[i]>>3)+(STEP[i]>>2)*(c&1)+(STEP[i]>>1)*(c>>1&1)+STEP[i]*(c>>2&1); t[i,c]=-d if c&8 else d; n[i,c]=min(88,max(0,i+IDX[c&7]))
    return t,n
@njit(cache=True)
def enc(x,T,N,i0):
    p=0; i=i0; o=np.empty(len(x),np.uint8); q=np.empty(len(x),np.int64)
    for k in range(len(x)):
        be=1<<60; bc=0
        for c in range(16):
            v=p+T[i,c]
            if v>32600 or v<-32600: continue
            e=abs(x[k]-v)
            if e<be: be=e; bc=c
        p+=T[i,bc]; i=N[i,bc]; o[k]=bc; q[k]=p
    return o,q
def adpcm(y,path):
    T,N=dtab(); T=np.where(np.abs(T)>32767,np.sign(T)*32767,T); x=np.round(y*31500).astype(np.int64); a,qa=enc(x[0],T,N,30); b,qb=enc(x[1],T,N,30); (a|b<<4).astype(np.uint8).tofile(path)
    snr=10*np.log10((x**2).mean()/(((x[0]-qa)**2+(x[1]-qb)**2).mean()/2)); return snr
