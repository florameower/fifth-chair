import numpy as np; from scipy.signal import butter,sosfilt; from PIL import Image,ImageDraw,ImageFont
SR=18157; rng=np.random.default_rng(4); bp=lambda x,f,k='low',o=2: sosfilt(butter(o,np.asarray(f)/(SR/2),k,output='sos'),x); T=lambda s:np.arange(int(s*SR))/SR; N=lambda t:rng.standard_normal(len(t)); s2=lambda f,t:np.sin(2*np.pi*f*t)
S={}
t=T(.16); S['STEP']=bp(N(t),420)*np.exp(-t*42)*3+s2(70,t)*np.exp(-t*40)*.8+bp(N(t),[1500,4000],'band')*np.exp(-t*90)*.25
t=T(.16); S['STEP2']=bp(N(t),360)*np.exp(-t*44)*3+s2(62,t)*np.exp(-t*40)*.8+bp(N(t),[1200,3600],'band')*np.exp(-np.abs(t-.03)*90)*.25
t=T(.18); S['TURN']=bp(N(t),[300,1400],'band')*np.sin(np.pi*t/.18)**2
t=T(.75); S['DOOR']=bp(N(t),900)*(.5+.5*np.sign(s2(19,t)))*np.exp(-t*2)*1.6+s2(48,t)*np.exp(-t*4)+bp(N(t),500)*np.exp(-np.abs(t-.66)*40)*4
t=T(.5); S['STAMP']=np.tanh(2.6*(s2(58,t+.02*(1-np.exp(-t*40)))*np.exp(-t*11)+bp(N(t),1100)*np.exp(-t*38)*2.2))+.25*bp(N(t),[800,3000],'band')*np.exp(-np.abs(t-.2)*50)
t=T(.35); S['PAPER']=bp(N(t),[1500,7000],'band')*(np.exp(-t*9)*(.55+.45*np.sign(s2(23,t)+.3*s2(37,t))))
t=T(.32); S['HIT']=np.tanh(3*(bp(N(t),1600)*np.exp(-t*24)*1.5+s2(92,t)*np.exp(-t*15)))
t=T(.42); S['HURT']=np.tanh(3*(bp(N(t),700)*np.exp(-t*16)*1.8+s2(140-120*t,t)*np.exp(-t*8)))
ch=lambda fs,L,d=7:sum(np.sin(2*np.pi*f*np.maximum(T(L)-a,0))*np.exp(-np.maximum(T(L)-a,0)*d)*(T(L)>a) for f,a in fs)
S['HEAL']=ch([(659,0),(831,.07),(988,.14),(1319,.21)],.7,6); S['CHIME']=ch([(587,0),(880,.08),(1175,.16)],.6); S['LEVEL']=ch([(523,0),(659,.09),(784,.18),(1047,.27),(1319,.36)],1.0,5)
t=T(.07); S['BLIP']=s2(740,t)*np.exp(-t*45); t=T(.1); S['OK']=s2(880+500*(t>.03),t)*np.exp(-t*30); t=T(.12); S['NO']=np.sign(s2(150,t))*np.exp(-t*20)
t=T(.10); S['TICK']=bp(N(t),[1500,6000],'band')*np.exp(-t*170)*2+s2(1900,t)*np.exp(-t*90)*.5
t=T(1.0); S['VOID']=np.tanh(2*s2(44,t)*np.exp(-t*4)+2*bp(N(t),2000)*np.exp(-t*12))+sum(s2(f,t)*np.exp(-t*r)*.22 for f,r in((1864,5),(2217,6),(2793,7),(3520,9)))
t=T(.2); S['BUMP']=np.tanh(2*(s2(80,t)*np.exp(-t*22)+bp(N(t),500)*np.exp(-t*40)))
t=T(.4); S['LOCK']=bp(N(t),[700,4000],'band')*(np.exp(-t*90)+np.exp(-np.abs(t-.11)*120)+np.exp(-np.abs(t-.2)*140))*2
t=T(1.0); k=lambda a:np.exp(-np.maximum(t-a,0)*24)*(t>=a); S['KNOCK']=sum((s2(310,t-a)+.6*s2(742,t-a)+.4*s2(1290,t-a))*k(a) for a in(0,.24,.48))
t=T(.55); S['WARP']=s2(220+500*t*t*4,t)*np.sin(np.pi*t/.55)*.7+s2(331+480*t*t*4,t)*np.sin(np.pi*t/.55)*.5
t=T(.6); S['ENC']=np.tanh(3*(s2(55,t)*np.exp(-t*5)+bp(N(t),[300,2500],'band')*np.exp(-t*9)*1.2+.4*np.sign(s2(233,t))*np.exp(-t*7)))
o=b'';h='enum{'+','.join('S_'+n for n in S)+'};\nstatic const u32 sfxtab[][2]={'
for n,x in S.items(): x=np.concatenate([x/np.abs(x).max()*112*(.6 if n in('STEP','STEP2','TURN','TICK','BLIP') else 1),np.zeros(32)]); h+='{%d,%d},'%(len(o),len(x)-32); o+=np.round(x).astype(np.int8).tobytes()
open('data/sfx.bin','wb').write(o); open('src/sfx.h','w').write(h+'};\n')
from band import dtab
t,n=dtab(); np.clip(t,-32767,32767).astype(np.int16).tofile('data/adt.bin'); n.astype(np.uint8).tofile('data/adn.bin'); np.round(np.sin(np.arange(1024)/1024*2*np.pi)*16384).astype(np.int16).tofile('data/sin.bin')
F=ImageFont.truetype('C:/Windows/Fonts/tahoma.ttf',11); G=[];W=[]
for c in range(32,127):
    im=Image.new('1',(16,14),0); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((1,0),chr(c),font=F,fill=1); a=np.asarray(im).astype(int); G.append((a<<np.arange(16)).sum(1)); W.append(int(round(F.getlength(chr(c)))))
np.array(G,np.uint16).tofile('data/font.bin'); np.array(W,np.uint8).tofile('data/fontw.bin')
def tiles(a):
    o=b''
    for y in range(0,a.shape[0],8):
        for x in range(0,a.shape[1],8): t=a[y:y+8,x:x+8].astype(int); o+=(t[:,0::2]|t[:,1::2]<<4).astype(np.uint8).tobytes()
    return o
def outline(a):
    b=np.pad(a,1); s=np.zeros_like(b)
    for dy in(-1,0,1):
        for dx in(-1,0,1): s|=np.roll(np.roll(b,dy,0),dx,1)
    return np.where(a>0,1,np.where(s[1:-1,1:-1]>0,2,0))
hf=ImageFont.truetype('C:/Windows/Fonts/tahomabd.ttf',9); ob=b''
for c in range(32,128):
    im=Image.new('1',(8,8),0); d=ImageDraw.Draw(im); d.fontmode='1'; ch=chr(c) if c<127 else ' '; w=hf.getlength(ch); d.text((max(0,(7-w)//2),-2),ch,font=hf,fill=1); ob+=tiles(outline(np.asarray(im).astype(int)))
# wax seals 16x16: 1 ink 2 outline 3 light 4 mid 5 dark
Y,X=np.mgrid[0:16,0:16]+.5
sym=["DATE",[(5,5,11,11,1),(5,5,11,7,2)],"NUM",[(6,4,7.1,12,1),(9,4,10.1,12,1),(4,6,12,7.1,1),(4,9,12,10.1,1)],"NAME",[],"SEAL",[]]
for k in range(4):
    a=np.zeros((16,16),int); an=np.arctan2(Y-8,X-8); r=np.hypot(X-8,Y-8); R=7.6+.35*np.cos(an*9); a[r<R]=2; a[r<R-1]=4; a[(r<R-1)&(X+Y>19)]=5; a[(r<R-1)&(X+Y<12)]=3
    for q in(sym[k*2+1]): a[(X>q[0])&(X<q[2])&(Y>q[1])&(Y<q[3])]=q[4]
    if k==0:
        for x,y in((6,8),(8,8),(10,8),(6,10),(8,10)): a[y,x]=2
    if k==2: a[np.hypot(X-8,Y-6)<2.1]=1; a[(np.hypot((X-8)*.8,Y-12.4)<3.1)&(Y<12)]=1
    if k==3: rr=5.2*(.62+.38*np.cos(5*(an+np.pi/2))); a[r<rr]=1
    ob+=tiles(a)
def img(w,h,f,S_=8):
    im=Image.new('L',(w*S_,h*S_),0); f(ImageDraw.Draw(im),S_); return np.asarray(im.resize((w,h),Image.LANCZOS))>115
# clock 32x32, hand 32x32, cursor 16x16, burst 32x32, VOID stamp 64x64, slash 64x64, key 16x16, arrow
Y,X=np.mgrid[0:32,0:32]+.5; r=np.hypot(X-16,Y-16); a=np.zeros((32,32),int); a[r<15]=2; a[r<14]=4; a[r<11.6]=2; a[r<11]=1
for q in range(12): x,y=16+9.2*np.sin(q*np.pi/6),16-9.2*np.cos(q*np.pi/6); a[np.hypot(X-x,Y-y)<(1.3 if q%3==0 else .8)]=6 if q==0 else 2
ob+=tiles(a); h_=np.zeros((32,32),int); h_[(np.abs(X-16)<1.1)&(Y>7)&(Y<18)]=6; h_[np.hypot(X-16,Y-16)<2]=2; ob+=tiles(h_)
c=img(16,16,lambda d,s:d.polygon([(2*s,3*s),(13*s,8*s),(2*s,13*s)],fill=255)); ob+=tiles(outline(c.astype(int)))
b=img(32,32,lambda d,s:d.polygon([((16+(14 if q%2 else 6)*np.cos(q*np.pi/8))*s,(16+(14 if q%2 else 6)*np.sin(q*np.pi/8))*s) for q in range(16)],fill=255)); ob+=tiles(outline(b.astype(int)))
def void(d,s):
    d.rounded_rectangle([3*s,18*s,61*s,46*s],5*s,outline=255,width=int(2.6*s)); d.text((32*s,32*s),'VOID',font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',int(20*s)),fill=255,anchor='mm')
v=img(64,64,void); v&=rng.random((64,64))>.07; ob+=tiles(v.astype(int))
def held(d,s):
    d.rounded_rectangle([3*s,18*s,61*s,46*s],5*s,outline=255,width=int(2.6*s)); d.text((32*s,32*s),'HELD',font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',int(19*s)),fill=255,anchor='mm')
ob+=tiles(img(64,64,held).astype(int))
k=img(16,16,lambda d,s:(d.ellipse([1*s,4*s,8*s,11*s],outline=255,width=2*s),d.line([(8*s,7.5*s),(15*s,7.5*s)],fill=255,width=2*s),d.line([(13*s,7*s),(13*s,11*s)],fill=255,width=2*s))); ob+=tiles(outline(k.astype(int)))
open('data/obj.bin','wb').write(ob); print('sfx',len(o),'obj tiles',len(ob)//32)
