# Every wall face, floor tile and ceiling tile gets its own painted texture and its own ray-traced light.
import numpy as np,sys,time; from numba import njit,prange; from PIL import Image,ImageDraw,ImageFont
from maps import grid,SOLID
T=128; YY,XX=np.mgrid[0:T,0:T]/T
def rgb(*c): return np.array(c,float)/255
def lin(c): return np.asarray(c,float)**2.2
def noise(r,s,o=4,t=(T,T)):
    o_=np.zeros(t); a=1.
    for k in range(o):
        n=max(1,int(s*2**k)); g=r.random((n+1,n+1)); y=np.linspace(0,n,t[0],endpoint=False);x=np.linspace(0,n,t[1],endpoint=False); yi=y.astype(int);xi=x.astype(int); fy=(y-yi)[:,None];fx=(x-xi)[None]; fy=fy*fy*(3-2*fy);fx=fx*fx*(3-2*fx)
        o_+=a*((g[yi][:,xi]*(1-fx)+g[yi][:,xi+1]*fx)*(1-fy)+(g[yi+1][:,xi]*(1-fx)+g[yi+1][:,xi+1]*fx)*fy); a*=.5
    return o_/(2-2**(1-o))
class C:
    def __init__(s,base): s.a=np.ones((T,T,3))*base; s.e=np.zeros((T,T,3))
    def m(s,x0,y0,x1,y1): return (XX>=x0)&(XX<x1)&(YY>=y0)&(YY<y1)
    def r(s,x0,y0,x1,y1,c,b=0.,e=None):   # box with a lit top/left edge and dark bottom/right edge
        q=s.m(x0,y0,x1,y1); s.a[q]=c
        if b:
            p=1.6/T; s.a[s.m(x0,y0,x1,y0+p)]*=1+b; s.a[s.m(x0,y0,x0+p,y1)]*=1+b*.6; s.a[s.m(x0,y1-p,x1,y1)]*=1-b*.8; s.a[s.m(x1-p,y0,x1,y1)]*=1-b*.6
        if e is not None: s.e[q]=e
        return q
    def disk(s,x,y,rad,c,b=0,e=None):
        d=np.hypot(XX-x,YY-y); q=d<rad; s.a[q]=c
        if b: s.a[q]*=(1+b*np.clip(-(XX-x+YY-y)/rad,-1,1))[q][:,None]
        if e is not None: s.e[q]=e
        return q
    def txt(s,x,y,t,c,size=20,font='georgiab.ttf',e=None,anchor='mm'):
        im=Image.new('L',(T,T)); ImageDraw.Draw(im).text((x*T,y*T),t,font=ImageFont.truetype('C:/Windows/Fonts/'+font,size),fill=255,anchor=anchor); k=np.asarray(im)[...,None]/255.; s.a=s.a*(1-k)+np.asarray(c)*k
        if e is not None: s.e=s.e*(1-k)+np.asarray(e)*k
BR=rgb(196,150,72); INK=rgb(24,22,28); PAP=rgb(222,210,176)
def boxes(c,r,x0,y0,x1,y1,rows,cols,pal,lab=1):   # a shelf of archive boxes, no two the same
    h=(y1-y0)/rows
    for j in range(rows):
        c.r(x0,y0+j*h,x1,y0+(j+1)*h,rgb(16,15,16)); x=x0+.01
        while x<x1-.05:
            w=min(r.uniform(.6,1.25)*(x1-x0)/cols,x1-x-.005); t=r.uniform(0,.22) if r.random()<.5 else .06; 
            if r.random()<.09: x+=w; continue
            col=pal[r.integers(len(pal))]*r.uniform(.75,1.15); c.r(x,y0+(j+t+.08)*h,x+w-.006,y0+(j+.93)*h,col,.35)
            if lab and w>.08: c.r(x+w*.25,y0+(j+.5)*h,x+w*.75,y0+(j+.72)*h,PAP*r.uniform(.8,1)); c.r(x+w*.3,y0+(j+.59)*h,x+w*.65,y0+(j+.62)*h,INK)
            x+=w
        c.r(x0,y0+(j+.93)*h,x1,y0+(j+1)*h,rgb(74,80,78),.4)
def frame(c,col,w=.07,b=.4):
    c.r(0,0,1,w,col,b); c.r(0,0,w,1,col,b); c.r(1-w,0,1,1,col,b)
def panel(c,x0,y0,x1,y1,col,b=.35): c.r(x0,y0,x1,y1,col*.72,-b); c.r(x0+.03,y0+.03,x1-.03,y1-.03,col,b)
def door(c,lv,col,name=None,lock=0):
    frame(c,col*.5,.08); c.r(.08,.06,.92,1,col,.3)
    if lv in(0,3):
        for k in range(5): c.r(.12,.12+k*.175,.88,.27+k*.175,col*(.92+.05*(k%2)),.3)
        for y in(.1,.95):
            for x in np.linspace(.14,.86,7): c.disk(x,y,.012,col*1.5,.5)
    else:
        panel(c,.14,.12,.86,.5,col*1.05); c.r(.2,.18,.8,.44,rgb(150,176,160) if lv==1 else col*1.3,.2)
        if lv==1: c.a[c.m(.2,.18,.8,.44)]*=(.8+.35*((XX*T//3+YY*T//3)%2))[c.m(.2,.18,.8,.44)][:,None]
        panel(c,.14,.58,.47,.93,col); panel(c,.53,.58,.86,.93,col)
    c.disk(.83,.54,.035,BR*1.2,.5)
    if name: c.r(.2,.24,.8,.42,rgb(30,34,34)); c.txt(.5,.33,name,BR*1.3,17)
    if lock: c.disk(.5,.54,.11,BR,.4); c.disk(.5,.52,.03,INK); c.r(.485,.52,.515,.6,INK); [c.r(0,y,1,y+.05,BR*.7,.4) for y in(.36,.68)]
def wall(lv,ch,r,border,x,y,d):
    n=noise(r,4)[...,None]; f=noise(r,24,2)[...,None]; v=r.random()
    if lv==0:
        c=C(rgb(120,66,50)); bh=1/11
        for j in range(11):
            o=(j%2)*.0833
            for i in range(-1,7): c.r(i/6+o,j*bh,i/6+o+1/6-.012,(j+1)*bh-.014,rgb(132,70,52)*r.uniform(.72,1.2),.25)
        mort=(c.a==rgb(120,66,50)).all(2); c.a[mort]=rgb(74,66,58)
        dado=YY>.56; c.a[dado]=c.a[dado]*.35+rgb(44,92,76)*.65*(c.a[dado].mean(1,keepdims=True)*2.4); c.r(0,.545,1,.57,rgb(30,60,50),.4)
        if ch=='#':
            if v<.4: boxes(c,r,.04,.06,.96,.98,5,5,[rgb(122,118,108),rgb(140,112,76),rgb(94,112,104),rgb(150,140,116)]); c.r(0,.02,.05,1,rgb(70,78,76),.4); c.r(.95,.02,1,1,rgb(70,78,76),.4)
            elif v<.55:
                for px in(.2,.34): c.r(px,0,px+.09,1,rgb(92,98,96)); c.a[c.m(px,0,px+.09,1)]*=(1.35-np.abs((XX-px-.03)/.045))[c.m(px,0,px+.09,1)].clip(.4,1.4)[:,None]; c.r(px-.012,.4,px+.102,.46,rgb(110,80,50),.4)
                c.disk(.64,.36,.13,rgb(150,40,30),.4); c.disk(.64,.36,.09,rgb(40,34,32)); c.r(.62,.24,.66,.48,rgb(150,40,30),.3); c.r(.52,.34,.76,.38,rgb(150,40,30),.3)
            elif v<.66: c.r(.12,.1,.88,.52,PAP,.2); [c.txt(.5,.18+k*.13,t,INK,19,'arialbd.ttf') for k,t in enumerate(('PLEASE','DO NOT','LEAN'))]
    elif lv==1:
        w=rgb(112,68,38); c=C(w); g=np.sin((XX*3+noise(r,3)*1.2)*22)[...,None]; c.a*=1+.09*g
        c.r(0,0,1,.05,w*1.2,.4); c.r(0,.93,1,1,w*.8,.4)
        if ch=='#':
            if v<.5:
                q=6; c.r(.03,.1,.97,.9,w*.5)
                for j in range(6):
                    for i in range(5):
                        a=.045+i*.184;b=.115+j*.13; c.r(a,b,a+.172,b+.118,w*r.uniform(.95,1.35),.4); c.r(a+.04,b+.02,a+.13,b+.055,PAP*r.uniform(.75,1.)); c.r(a+.06,b+.075,a+.11,b+.095,BR*1.1,.5)
            elif v<.78:
                c.r(0,.05,1,.6,rgb(40,84,62)); s=c.m(0,.05,1,.6); c.a[s]*=(1+.16*np.sign(np.sin(XX*2*np.pi*8)))[s][:,None]; c.r(0,.58,1,.64,w*1.25,.4)
                if v>.62: c.r(.24,.14,.76,.5,BR,.5); c.r(.28,.18,.72,.46,PAP*.8); [c.r(.33,.22+k*.042,.33+r.uniform(.2,.34),.232+k*.042,INK*2) for k in range(5)]; c.disk(.64,.41,.035,rgb(96,60,170),.2)
                panel(c,.06,.68,.47,.9,w); panel(c,.53,.68,.94,.9,w)
            else: boxes(c,r,.04,.08,.96,.92,4,8,[rgb(116,36,32),rgb(34,74,60),rgb(38,48,86),rgb(120,92,44),rgb(80,54,36)],0)
    elif lv==2:
        c=C(rgb(176,172,160)); ve=np.abs(noise(r,3)-.5)[...,None]; c.a*=.82+.3*n; c.a[(ve<.012)[...,0]]*=.72
        for j in(0,.333,.667): c.r(0,j,1,j+.012,rgb(120,116,106))
        for j,o in((0,.5),(.333,0),(.667,.5)): c.r(o,j,o+.012,j+.333,rgb(120,116,106))
        if ch=='#':
            if v<.42:
                c.r(.05,.12,.95,.88,rgb(60,46,24),.4)
                for j in range(6):
                    for i in range(6): a=.07+i*.144;b=.14+j*.12; c.r(a,b,a+.136,b+.112,BR*r.uniform(.8,1.2),.5); c.r(a+.045,b+.02,a+.09,b+.05,INK*1.5); c.disk(a+.068,b+.08,.013,INK)
            elif v<.62: door(c,2,rgb(54,62,74)); c.r(.36,.2,.64,.28,rgb(170,160,130),.3)
            elif v<.72: c.r(.12,.24,.88,.42,rgb(24,66,50),.3); c.txt(.5,.33,'ORANGE ST',PAP,17)
    elif lv==3:
        c=C(rgb(46,44,58)); 
        for j in range(8):
            for i in range(8):
                a,b=i/8,j/8; q=c.m(a,b,a+1/8,b+1/8); sh=(1-np.maximum(np.abs(XX-a-1/16),np.abs(YY-b-1/16))*16); c.a[q]=(rgb(66,62,84)*(.4+.9*sh[...,None]))[q]
        if ch=='#':
            if v<.4:
                c.r(.03,.1,.97,.92,rgb(30,30,34),.5)
                for j in range(3):
                    for i in range(3):
                        a,b=.07+i*.295,.14+j*.255; c.r(a,b,a+.27,b+.23,rgb(56,54,54),.5); k=r.random(); q=c.m(a+.025,b+.025,a+.245,b+.205); c.a[q]=.02; s=r.random((T,T))
                        s=s[(YY*42).astype(int)%T,(XX*42).astype(int)%T]; 
                        em=np.stack([s*.8,s*.9,s],2)*1.1 if k<.45 else np.stack([.9*((XX-a)*28//1%2),.2+0*XX,.7*((XX-a)*14//1%2)],2)*.9 if k<.6 else np.ones((T,T,3))*rgb(20,150,140)*(1.2+.6*np.sin(YY*300))[...,None] if k<.75 else np.zeros((T,T,3)); c.e[q]=em[q]*.75
            elif v<.55: c.r(.16,.24,.84,.44,rgb(20,16,18),.5); c.txt(.5,.345,'ON AIR',rgb(255,90,70),24,'arialbd.ttf',e=[2.4,.25,.2])
            elif v<.7:
                for k in range(5): xx=.1+k*.17; q=np.abs(XX-xx-.05*np.sin(YY*5+k))<.022; c.a[q]=rgb(150,40,40) if k%2 else rgb(28,28,30)
            elif v<.82: q=np.abs(np.hypot(XX-.5,YY-.4)-.24)<.018; c.e[q]=[.15,1.7,1.5]; c.a[q]=.8; c.txt(.5,.4,'62',rgb(200,255,240),38,'arialbd.ttf',e=[.12,1.3,1.1])
    else:
        c=C(rgb(26,30,32)); ve=np.abs(noise(r,3)-.5)[...,None]; c.a*=.8+.5*n; c.a[(ve<.007)[...,0]]=rgb(150,130,80)
        g=BR*1.15; c.r(0,0,1,.07,g,.5); c.r(0,.09,1,.1,g); c.r(0,.9,1,.92,g); c.r(0,.95,1,1,g*.7,.4)
        if ch=='#' and border and v<.62:
            c.r(.1,.12,.9,.9,g,.5); s=c.r(.14,.15,.86,.88,rgb(10,14,30)); sky=np.stack([.05+.25*YY**2,.06+.12*YY,.16+.1*YY],2); c.e[s]=sky[s]*1.1; c.a[s]=.02; hx=.14
            while hx<.86:
                w=r.uniform(.05,.14); hh=r.uniform(.35,.75); q=c.m(hx,hh,min(hx+w,.86),.88); c.e[q]=[.02,.025,.05]; wn=q&((XX*T%6<2.6)&(YY*T%6<3))&(r.random((22,22))[(YY*T//6).astype(int),(XX*T//6).astype(int)]<.45); c.e[wn]=[1.3,.95,.45]; hx+=w
            for a in(.375,.615): c.r(a,.15,a+.018,.88,g,.5)
            c.r(.14,.36,.86,.375,g,.5)
        elif ch=='#':
            if v<.8 or border:
                c.r(.12,.16,.88,.86,g,.5); s=c.r(.15,.185,.85,.835,rgb(18,104,74)); q=((XX*8+YY*8)%1-.5)*((XX*8-YY*8)%1-.5); c.a[s]*=(1+.28*np.sign(q))[s][:,None]
            else:
                for k in range(9): a=np.pi*(k+1)/10; q=(np.abs((XX-.5)*np.sin(a)-(.9-YY)*np.cos(a))<.009)&(YY<.88)&(np.hypot(XX-.5,.9-YY)<.72); c.a[q]=g*1.1
                c.disk(.5,.88,.13,g,.5); c.r(0,.9,1,1,rgb(26,30,32)); c.r(0,.9,1,.92,g)
    c.a*=(.86+.28*f)*(.9+.2*n)
    # features
    if ch=='D': door(c,lv,[rgb(62,86,78),rgb(116,66,36),rgb(120,118,112),rgb(84,80,96),rgb(20,92,66)][lv],['RECORDS','3C',None,'STUDIO',None][lv])
    if ch=='K': door(c,lv,[rgb(80,52,44),rgb(86,40,30),rgb(70,60,70),rgb(96,50,60),rgb(16,60,46)][lv],lock=1)
    if ch=='W':
        c.r(.04,.06,.96,.96,BR*.8,.4); c.r(.1,.24,.9,.7,rgb(250,220,150),0,[1.5,1.05,.5]); c.r(.1,.7,.9,.8,rgb(130,80,44),.5); c.r(.14,.09,.86,.2,rgb(24,56,44)); c.txt(.5,.145,'RECORDS',PAP,15)
        for k in range(1,8): c.r(.1+k*.1,.24,.108+k*.1,.7,BR*.5,0,[0,0,0])
        k=(np.hypot((XX-.5)/.1,(YY-.42)/.12)<1)|((np.hypot((XX-.5)/.22,(YY-.74)/.24)<1)&(YY<.7)); c.a[k]=rgb(50,40,44); c.e[k]=0
    if ch=='E':
        frame(c,BR*.9,.1); c.r(.1,.1,.5,1,rgb(150,130,90),.4); c.r(.5,.1,.9,1,rgb(150,130,90),.4)
        for k in range(1,6): q=np.abs(np.hypot(XX-.5,YY-.55)-k*.07)<.008; c.a[q]=BR*.6
        c.r(.3,.015,.7,.085,INK); c.txt(.5,.05,'UP',rgb(255,220,120),13,'arialbd.ttf',e=[1.8,1.2,.4])
    if ch=='h': c.r(.08,.42,.92,.46,rgb(8,8,8)); c.r(.4,.47,.6,.51,BR*1.6,.6)
    if ch in '1234':
        h,m={'1':(9,52),'2':(9,43),'3':(9,31),'4':(9,2)}[ch]; c.r(.14,.08,.86,.92,rgb(84,48,28),.5); c.disk(.5,.4,.3,BR,.4); c.disk(.5,.4,.26,PAP*1.05); 
        for k in range(12): c.disk(.5+.22*np.sin(k*np.pi/6),.4-.22*np.cos(k*np.pi/6),.014,INK)
        for a,l,w in((np.pi/6*(h+m/60),.13,.016),(np.pi/30*m,.2,.01)):
            ux,uy=np.sin(a),-np.cos(a); p=(XX-.5)*ux+(YY-.4)*uy; q=(np.abs((XX-.5)*uy-(YY-.4)*ux)<w)&(p>-.03)&(p<l); c.a[q]=INK
        c.r(.42,.74,.58,.86,rgb(20,16,14)); c.disk(.5,.8,.045,BR*1.3,.5)
    if ch=='s': c.r(.26,.2,.74,.8,rgb(70,72,80),.5); c.disk(.5,.36,.09,rgb(220,60,50),.4,[1.6,.2,.15]); c.r(.44,.5,.56,.74,rgb(200,50,40),.5); c.r(.3,.74,.7,.79,rgb(20,20,20))
    if ch in 'Gg':
        q=C(rgb(18,18,24)); c=q; em=np.array([1.7,.16,.2]) if ch=='G' else np.array([.1,1.2,1.3])
        for k in range(9): yy=.06+k*.11; c.r(0,yy,1,yy+.045,em/2,0,em*(.55+.3*(k%2)))
        frame(c,rgb(80,80,92),.09); c.r(.09,.42,.91,.6,rgb(14,14,18),.4); c.txt(.5,.51,'ON AIR' if ch=='G' else 'OFF AIR',em/1.7,22,'arialbd.ttf',e=em*1.2)
    return c
def floor(lv,r,x,y,ch):
    n=noise(r,4)[...,None]; f=noise(r,30,2)[...,None]
    if lv==0:
        c=C(rgb(96,92,84)); c.a*=.7+.6*n; [(c.r(k/2,0,k/2+.01,1,rgb(40,38,36)),c.r(0,k/2,1,k/2+.01,rgb(40,38,36))) for k in(0,1)]; q=np.abs(noise(r,3)-.5)<.01; c.a[q]*=.45
    elif lv==1:
        c=C(rgb(30,74,56)); c.a*=1+.12*np.sign(np.sin(XX*T*1.2)*np.sin(YY*T*1.2))[...,None]; q=(np.abs(XX-.5)+np.abs(YY-.5)); c.a[np.abs(q-.36)<.02]=rgb(150,118,60); c.a[q<.07]=rgb(150,118,60)
    elif lv==2:
        c=C(rgb(190,184,170)); k=((XX*2).astype(int)+(YY*2).astype(int))%2; c.a[k==1]=rgb(58,58,62); c.a*=(.85+.3*n); [(c.r(q/2,0,q/2+.008,1,rgb(90,88,84)),c.r(0,q/2,1,q/2+.008,rgb(90,88,84))) for q in(0,1)]
    elif lv==3:
        c=C(rgb(40,42,52)); c.a*=.9+.2*n; q=((XX*16+(YY*16).astype(int)%2*.5)%1<.3)&((YY*16)%1<.3); c.a[q]*=1.5
        if r.random()<.5: q=np.abs(XX-.5-.2*np.sin(YY*6.283+0))<.02; c.a[q]=rgb(14,14,16)
        if r.random()<.3: c.r(.2,.3,.5,.34,rgb(210,180,40)); c.r(.33,.18,.37,.48,rgb(210,180,40))
    else:
        c=C(rgb(16,18,20)); c.a*=.8+.5*n; ve=np.abs(noise(r,2)-.5); c.a[ve<.006]=rgb(140,130,110); d=np.maximum(np.abs(XX-.5),np.abs(YY-.5)); c.a[np.abs(d-.45)<.012]=BR*1.1; q=np.abs(XX-.5)+np.abs(YY-.5); c.a[q<.2]=rgb(14,96,68); c.a[np.abs(q-.2)<.014]=BR*1.1
    c.a*=.88+.24*f; return c
def ceil(lv,r,lit,col):
    n=noise(r,5)[...,None]; c=C([rgb(70,66,62),rgb(150,136,108),rgb(200,196,186),rgb(26,26,32),rgb(30,30,32)][lv]); c.a*=.8+.4*n
    if lv==0:
        for k in(.2,.7): c.r(k,0,k+.1,1,rgb(60,52,46),.4)
        c.r(0,.44,1,.5,rgb(104,70,44),.4)
    elif lv in(1,2): [(c.r(k,0,k+.02,1,c.a.mean()*.55),c.r(0,k,1,k+.02,c.a.mean()*.55)) for k in(0,.5)]
    elif lv==3:
        for k in(.1,.45,.8): c.r(k,0,k+.04,1,rgb(80,80,88),.5)
    else:
        for k in range(1,6): d=np.maximum(np.abs(XX-.5),np.abs(YY-.5)); c.a[np.abs(d-k*.09)<.009]=BR
    if lit:
        E=np.array(col)
        if lv in(0,3): c.disk(.5,.5,.27,rgb(120,120,110),.4); c.disk(.5,.5,.21,rgb(255,250,230),0,E*1.5)
        elif lv==4: q=np.abs(XX-.5)+np.abs(YY-.5)<.34; c.a[q]=BR; q=np.abs(XX-.5)+np.abs(YY-.5)<.3; c.e[q]=E*1.4; q&=((XX*10)%1<.12)|((YY*10)%1<.12); c.e[q]=E*.4
        else: c.r(.18,.24,.82,.76,rgb(90,90,80),.4); c.r(.22,.28,.78,.72,rgb(255,255,240),0,E*1.4); c.r(.49,.28,.51,.72,rgb(90,90,80),0,[.1]*3)
    return c
LCOL=[(1.9,1.25,.6),(1.75,1.35,.8),(1.35,1.45,1.5),(.75,1.0,1.7),(1.8,1.35,.7)]; AMB=[.024,.024,.02,.024,.024]; EXPO=[3.0,2.7,1.9,3.0,3.2]
# ---- light. Unit cells, camera space z up, 0 floor .. 1 ceiling
@njit(cache=True)
def trace(op,x,y,z,dx,dy,dz,tmax):
    # returns t,cellx,celly,face(0-3 walls by side seen,4 floor,5 ceil),u,v ; face -1 when nothing before tmax
    cx=int(x);cy=int(y); sx=1 if dx>0 else -1; sy=1 if dy>0 else -1; ax=abs(1/dx) if dx!=0 else 1e9; ay=abs(1/dy) if dy!=0 else 1e9
    tx=((cx+1-x) if dx>0 else (x-cx))*ax; ty=((cy+1-y) if dy>0 else (y-cy))*ay; tz=((1-z)/dz if dz>0 else -z/dz) if dz!=0 else 1e9
    for _ in range(40):
        t=min(tx,ty)
        if tz<=t:
            if tz>=tmax: return tmax,0,0,-1,0.,0.
            u=x+dx*tz;v=y+dy*tz; return tz,cx,cy,5 if dz>0 else 4,min(max(u-cx,0),.9999),min(max(v-cy,0),.9999)
        if t>=tmax: return tmax,0,0,-1,0.,0.
        if tx<ty: cx+=sx; tx+=ax; f=3 if sx>0 else 1
        else: cy+=sy; ty+=ay; f=0 if sy>0 else 2
        if cx<0 or cy<0 or cx>15 or cy>15: return t,0,0,-1,0.,0.
        if not op[cy,cx]:
            h=(x+dx*t-cx) if f in(0,2) else (y+dy*t-cy); 
            if f==0 or f==1: h=1-h   # texture runs left to right for the viewer
            return t,cx,cy,f,min(max(h,0),.9999),min(max(1-(z+dz*t),0),.9999)
    return tmax,0,0,-1,0.,0.
@njit(parallel=True,cache=True)
def light(op,pos,nrm,lights,rad,idx,LR,nray,seed):
    # direct (area lamps) when rad is empty, else one gathered bounce of rad[surface,j,i]
    N=len(pos); out=np.zeros((N,3))
    for q in prange(N):
        np.random.seed(seed+q); x,y,z=pos[q]; nx,ny,nz=nrm[q]
        if nray==0:
            for l in range(len(lights)):
                lx,ly,r,g,b=lights[l]
                if abs(lx-x)+abs(ly-y)>9: continue
                s=0.
                for k in range(20):
                    ax=lx+((k%5+np.random.random())/5-.5)*.5; ay=ly+((k//5+np.random.random())/4-.5)*.5; dx=ax-x;dy=ay-y;dz=.995-z; d=np.sqrt(dx*dx+dy*dy+dz*dz)+1e-6; dx/=d;dy/=d;dz/=d; c=dx*nx+dy*ny+dz*nz
                    if c<=0 or dz<=0: continue
                    t,_,_,f,_,_=trace(op,x,y,z,dx,dy,dz,d-.012)
                    if f==-1: s+=c*dz/(d*d+.05)
                s=s/20*.25; out[q,0]+=s*r; out[q,1]+=s*g; out[q,2]+=s*b
        else:
            if abs(nz)>.5: tx,ty,tz=1.,0.,0.
            else: tx,ty,tz=0.,0.,1.
            bx=ny*tz-nz*ty;by=nz*tx-nx*tz;bz=nx*ty-ny*tx
            for k in range(nray):
                u=(k+np.random.random())/nray; p=6.2831853*((k*.61803398875)%1+np.random.random()*.05); rr=np.sqrt(u); h=np.sqrt(1-u); a=rr*np.cos(p);b=rr*np.sin(p)
                dx=tx*a+bx*b+nx*h;dy=ty*a+by*b+ny*h;dz=tz*a+bz*b+nz*h
                t,cx,cy,f,fu,fv=trace(op,x,y,z,dx,dy,dz,60.)
                if f<0: continue
                i=idx[cy,cx,f]
                if i<0: continue
                w=rad[i,int(fv*LR),int(fu*LR)]; out[q]+=w
            out[q]/=nray
    return out
D=[(0,-1),(1,0),(0,1),(-1,0)]
def bake(lv,LR=16):
    t0=time.time(); g=grid(lv); op=np.array([[c not in '#WE1234s' for c in r] for r in g]); hard=np.array([[c in SOLID and c!='C' for c in r] for r in g]); rng=np.random.default_rng(100+lv)
    # lamps: marked cells, then wherever it would be too dark
    L=[(x,y) for y in range(16) for x in range(16) if g[y][x]=='L']
    def dist():
        d=np.full((16,16),99); q=list(L); 
        for x,y in q: d[y,x]=0
        for x,y in q:
            for a,b in D:
                if op[y+b,x+a] and d[y+b,x+a]>d[y,x]+1 : d[y+b,x+a]=d[y,x]+1; q.append((x+a,y+b))
        return d
    while 1:
        d=dist(); d=np.where(hard,-1,d); j=np.unravel_index(np.argmax(np.where(d<99,d,-1)),d.shape)
        if d[j]<4: break
        L.append((j[1],j[0]))
    col=LCOL[lv]; S=[]; idx=np.full((16,16,6),-1,np.int64)   # surfaces: cell, face (0-3: which side of the wall block is seen)
    for y in range(16):
        for x in range(16):
            if op[y,x]:
                for f in(4,5): idx[y,x,f]=len(S); S.append((x,y,f,C_floor(lv,x,y,g) if f==4 else ceil(lv,np.random.default_rng(x*97+y*13+lv),(x,y) in L,col)))
            if hard[y,x]:
                for f,(a,b) in enumerate(D):
                    X,Y=x+a,y+b
                    if 0<=X<16 and 0<=Y<16 and op[Y,X]: idx[y,x,f]=len(S); S.append((x,y,f,wall(lv,g[y][x],np.random.default_rng(x*1009+y*31+f*7+lv*5003),x in(0,15) or y in(0,15),x,y,f)))
    n=len(S); A=np.array([lin(np.clip(s[3].a,0,1)) for s in S]); Em=np.array([s[3].e for s in S]); k=T//LR; Al=A.reshape(n,LR,k,LR,k,3).mean((2,4)); El=Em.reshape(n,LR,k,LR,k,3).mean((2,4))
    pos=[];nr=[]; c=(np.arange(LR)+.5)/LR; U,V=np.meshgrid(c,c); e=.004
    for x,y,f,_ in S:
        o=np.ones_like(U)
        if f==4: p=(x+U,y+V,o*e); m=(0,0,1)
        elif f==5: p=(x+U,y+V,o*(1-e)); m=(0,0,-1)
        elif f==0: p=(x+1-U,o*(y-e),1-V); m=(0,-1,0)
        elif f==2: p=(x+U,o*(y+1+e),1-V); m=(0,1,0)
        elif f==1: p=(o*(x+1+e),y+1-U,1-V); m=(1,0,0)
        else: p=(o*(x-e),y+U,1-V); m=(-1,0,0)
        pos.append(np.stack(p,-1).reshape(-1,3)); nr.append(np.tile(m,(LR*LR,1)))
    pos=np.concatenate(pos); nr=np.concatenate(nr).astype(float); pos=np.clip(pos,.001,15.999); pos[:,2]=np.clip(pos[:,2],.004,.996)
    sh=(n,LR,LR,3); lt=np.array([(x+.5,y+.5)+tuple(col) for x,y in L],float); Z=np.zeros((1,1,1,3))
    dl=light(op,pos,nr,lt,Z,idx,LR,0,1).reshape(sh)*3.2
    isl=np.array([s[2]==5 and (s[0],s[1]) in L for s in S]); Es=El.copy(); Es[isl]=0; R=dl*Al+Es*.55; tot=dl.copy()
    for b in range(3): gi=light(op,pos,nr,lt,R,idx,LR,72,1000*b).reshape(sh); R=gi*Al; tot+=gi*(1.15 if b else 1.25)
    tot+=np.array(col)*AMB[lv]
    # soft contact shade where surfaces meet, then smooth upsample
    fl=np.zeros((n,64,64,3)); 
    from scipy.ndimage import zoom,gaussian_filter
    # borrow the light of the panels next door before smoothing, so it runs on across every join
    pd=np.pad(tot,((0,0),(3,3),(3,3),(0,0)),mode='reflect',reflect_type='odd'); pd=np.maximum(pd,tot.min((1,2),keepdims=True)*.6); side={0:(-1,0),1:(0,-1),2:(1,0),3:(0,1)}
    nb=lambda X,Y,f: idx[Y,X,f] if 0<=X<16 and 0<=Y<16 else -1
    for i,(x,y,f,_) in enumerate(S):
        if f<4:
            a,b=side[f]; r=nb(x+a,y+b,f); l=nb(x-a,y-b,f)
            if r>=0: pd[i,3:-3,-3:]=tot[r][:,:3]
            if l>=0: pd[i,3:-3,:3]=tot[l][:,-3:]
        else:
            r,l,d,u=nb(x+1,y,f),nb(x-1,y,f),nb(x,y+1,f),nb(x,y-1,f)
            if r>=0: pd[i,3:-3,-3:]=tot[r][:,:3]
            if l>=0: pd[i,3:-3,:3]=tot[l][:,-3:]
            if d>=0: pd[i,-3:,3:-3]=tot[d][:3]
            if u>=0: pd[i,:3,3:-3]=tot[u][-3:]
    pd=gaussian_filter(pd,(0,.7,.7,0),mode='nearest'); w=(np.arange(64)+.5)*LR/64-.5+3; a=np.floor(w).astype(int); t=(w-a)[None,:,None,None]
    t1=pd[:,a]*(1-t)+pd[:,a+1]*t; t=t.transpose(0,2,1,3); fl=t1[:,:,a]*(1-t)+t1[:,:,a+1]*t
    A2=A.reshape(n,64,2,64,2,3).mean((2,4)); E2=Em.reshape(n,64,2,64,2,3).mean((2,4)); H=(A2*fl+E2*.5)*EXPO[lv]
    H=H*(1+H/9)/(1+H); H=np.clip(H*1.18,0,1)**(1/2.2)
    print('level',lv,'surfaces',n,'lamps',len(L),'mean',H.mean().round(3),'%.0fs'%(time.time()-t0),flush=True); return g,S,idx,H,L
def C_floor(lv,x,y,g): return floor(lv,np.random.default_rng(x*7+y*131+lv*17),x,y,g[y][x])
def view(idx,H,px,py,ang,W=240,Hh=128,foc=143):   # reference picture of what the console will draw
    im=np.zeros((Hh,W,3)); g=None; op=idx[:,:,4]>=0; hd=(idx[:,:,:4]>=0).any(2); f=(np.cos(ang),np.sin(ang)); r=(-f[1],f[0]); o2=~hd&op
    for c in range(W):
        k=(c+.5-W/2)/foc; dx=f[0]+r[0]*k;dy=f[1]+r[1]*k; t,cx,cy,fa,u,v=trace(o2,px,py,.5,dx,dy,0.,60.)
        for y in range(Hh):
            s=(y+.5-Hh/2)/foc
            if fa>=0 and abs(s)*t<.5: im[y,c]=H[idx[cy,cx,fa],min(63,int((s*t+.5)*64)),min(63,int(u*64))]
            else: d=.5/abs(s); X,Y=px+dx*d,py+dy*d; i=idx[int(Y),int(X),4 if s>0 else 5]; im[y,c]=H[i,int(Y%1*64),int(X%1*64)] if i>=0 else 0
    return Image.fromarray((im*255).astype(np.uint8))
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    sh=Image.new('RGB',(240*4,128*5)); 
    for lv in map(int,sys.argv[1:] or '01234'):
        g,S,idx,H,L=bake(lv); np.savez_compressed(f'build/lv{lv}.npz',idx=idx,H=(H*255).astype(np.uint8),L=np.array(L)); sx,sy=[(x,y) for y in range(16) for x in range(16) if g[y][x]=='S'][0]; o=[(x,y) for y in range(16) for x in range(16) if g[y][x] in '.L']; r=np.random.default_rng(4)
        P=[(sx,sy,3)]; 
        while len(P)<4:
            x,y=o[r.integers(len(o))]; d=int(r.integers(4)); a,b=D[d]
            if all(0<=x+a*k<16 and 0<=y+b*k<16 and g[y+b*k][x+a*k] in '.LnkCSMB' for k in(1,2,3)): P.append((x,y,(d+3)%4))
        for i,(x,y,d) in enumerate(P): a=d*np.pi/2; sh.paste(view(idx,H,x+.5-.35*np.cos(a),y+.5-.35*np.sin(a),a),(i*240,lv*128))
    sh.crop((0,int(sys.argv[1])*128,960,int(sys.argv[1])*128+128)).save(f'build/view{sys.argv[1]}.png')
