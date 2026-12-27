# THE FIFTH CHAIR - the album. The theme is read from the bottom: every floor plays it backwards, the last track plays it forwards.
import sys,json,time,re; import numpy as np
from band import *
AEO=[0,2,3,5,7,8,10]; DOR=[0,2,3,5,7,9,10]; MIX=[0,2,4,5,7,9,10]; PHR=[0,1,3,5,7,8,10]; LYD=[0,2,4,6,7,9,11]; HM=[0,2,3,5,7,8,11]; OCT=[0,1,3,4,6,7,9,10]
from solo import solo
FW=[(0,3),(7,2),(12,4),(10,2),(8,3),(7,2),(3,2),(5,2),(7,8)]           # forwards, 28 sixteenths
def th(src=FW,sh=0,mul=1,rev=1,mj=0):
    q=src[::-1] if rev else src; f=lambda n:{3:4,8:9,10:11}.get(n%12,n%12)+n//12*12 if mj else n
    return ' '.join('%s%d:%g'%('~' if d*mul>=5 else '',f(n)+sh,d*mul) for n,d in q)+' '
R=th(); R2=th(mul=2)
def t0():  # The Fifth Chair (title)
    s=Song('title',112,40,5); s.bal=dict(clean=1.25,pad=1.2); ch='0m9 -4M7 3a9 -2s4'
    s.sec(4,(7,8),arp=ch,arpp='0 3 1 4 2 5 4',pad='0m -4M 3M -2M',padt='choir',crash=0)
    s.sec(4,(7,8),arp=ch,arpp='0 3 1 4 2 5 4',pad=ch,piano=R+R,drums=['kx.............','hx...x...x.x.x.'],fill=8,crash=0)
    r='0p - - 0m 0m 0m 7 - 0m 0m 10 - 8 -  -4p - - -4m -4m -4m 3 - -4m -4m 7 - 5 -'
    s.sec(8,(7,8),riff=r,drums=['k=riff','s....x.....x...','rx.x.x.x.x.x.x.'],org='0m -4M',lead=(R+R)*2,crash=2,fill=10)
    s.sec(4,(4,4),riff='3p - - - - - 3m 3m -2p - - - - - -2m -2m',drums=['kx.....x.x.x.....','s........x.......','bx...x...x...x...'],pad='3M:8 -2M:8 5m:8 -4M:8',padt='choir',lead='~15:10 14:2 10:4 ~12:12 7:4 ~17:10 15:2 14:4 ~12:16',crash=2,fill=8); return s
def t1():  # Do Not Lean on the Door (sub-basement)
    s=Song('annex',96,38,11); s.bal=dict(clean=1.3,bass=1.15); b='0 - - 0 . 0 3 - - 0 . -2 . -1'
    s.sec(4,(7,8),bass=b,bass8=1,drums=['kx..x.x.....x..','g......x.......','hx.x.x.x.x.x.x.'],crash=0,fill=0,pad='0m9:56',padt='choir')
    s.sec(8,(7,8),bass=b,bass8=1,drums=['kx..x.x.....x..','s......x.......','hx.x.x.x.x.x.x.','b..........o...'],arp='0m9 0m9 1M7 0m9',arpp='0 . 3 . 4 2 .',pad='0m 0m 1M 0m',crash=0)
    s.sec(8,(7,8),bass=b,bass8=1,drums=['kx..x.x.....x..','s......x.......','rx.x.x.x.x.x.x.'],org='0m 0m 1M 0m 0m 0m -4M7 -2M',orgr='x..x..x.......',slead=R+'r:28 '+R+'r:28 '+R+R,crash=8)
    s.sec(8,(6,8),riff='0p - - . 0m 0m 3 - 1 - 0m 0m',drums=['kx..x..x..x..','s......x.....','cx.....x.....'],pad='0m 1M 0m -4M',padt='choir',lead='~12:12 13:6 12:6 ~8:12 7:6 5:6 ~3:12 5:6 7:6 ~1:12 ~0:12',crash=2,fill=6)
    s.sec(8,(7,8),bass=b,bass8=1,drums=['kx..x.x.....x..','s......x.......','bx...x...x.x...'],arp='0m9 -2M 1M7 0m9',arpp='0 2 3 5 4 2 1',slead=solo(112,PHR,17,5,24,.6),crash=4,fill=8); return s
def t2():  # Twelve Minutes Slow (records floor): 12/8 clock against 11/8 band
    s=Song('records',120,36,3); s.bal=dict(clean=1.3,keys=1.3); tick='z'+'..x.....'
    ap='0 2 4 2 3 5 4 2 1 3 2'; ch='0m9 5m7 3M7 -4M7'
    s.sec(4,(11,8),arp=ch,arpp=ap,arpi='seq',arpg=.6,drums=['hx...x...x...x...x...x.'],crash=0,fill=0,pad='0m:88',padt='choir')
    s.sec(8,(11,8),arp=ch,arpp=ap,arpi='seq',arpg=.5,bass='0 - - - 0 - 7 - 0 - - - 10 - 0 - 7 - 5 - 3 -',drums=['kx.....x.....x.x.....','s....x.........x.....','hx...x...x...x...x...x.'],piano=(th(mul=1)+'r:16 ')*4,crash=0,fill=8,key=36)
    s.sec(8,(11,8),riff='0p - - - 0m 0m 7 - 0m 0m 0m 0m 10 - 8 - 7 - 5 - 3 -',drums=['k=riff','s....x.........x.....','rx.x.x.x.x.x.x.x.x.x.x.'],org='0m 5m 3M -4M',lead=(R+'~7:16 ')*2+(th(sh=5)+'~12:16 ')*2,crash=2,fill=10)
    s.sec(8,(12,8),pad='-4M7:24 3M7:24 5m9:24 0m9:24',arp='-4M7:24 3M7:24 5m9:24 0m9:24',arpp='0 1 2 3 4 5 4 3 2 1 2 3',bass='0 - - - - - . . 0 - - .',drums=['kx.....x.....x.....x.....'[:25],'s......x...........x.....'[:25],'bx.....x.....x.....x.....'[:25]],slead='~15:12 14:6 12:6 ~10:18 7:6 ~8:12 10:6 12:6 ~12:24 '+solo(96,DOR,5,5,26,.8),crash=2)
    s.sec(4,(11,8),riff='0m 0m 0m 0m 0m 0m 7 - 0m 0m 0m 0m 10 - 8 - 7 - 5 - 3 -',drums=['kx.x.x.x.x.x.x.x.x.x.x.','s....x.........x.....','cx...x...x...x...x...x.'],org='0m 5m 3M -4M',lead2=R+'~7:16 '+R+'~0:16',lead=solo(88,DOR,9,7,26),crash=1,fill=12); return s
def t3():  # No Street Number (Wilmington): 5/4, whole-tone unease, sleek
    s=Song('orange',104,43-5,4); s.bal=dict(keys=1.2,clean=1.2); ch='0M7 2M 0M7 -1m7'
    b='0 - . 0 . . 7 - . 4 0 - . 0 . 6 - 4 2 -'
    s.sec(4,(5,4),arp='0L 2M 0L -1m7',arpp='0 2 1 3 2 4 3 1 2 0',drums=['hx.x.x.x.x.x.x.x.x.x.','kx..................'],crash=0,fill=0)
    s.sec(8,(5,4),bass=b,bass8=1,arp='0L 2M 0L -1m7',arpp='0 . 1 3 . 4 3 . 2 .',drums=['kx..x......x..x......','s....x.......x.......','hx.x.x.x.x.x.x.x.x.x.'],piano='11:6 9:4 7:10 6:6 4:4 7:10 9:6 7:4 2:10 6:20',pad='0M7 2M 0M7 -1m',crash=0)
    s.sec(8,(5,4),riff='0p - . 0m 0m - 0p - . 6 7 - . 0m 2p - . - 4p -',drums=['k=riff','s....x.......x...x...','rx.x.x.x.x.x.x.x.x.x.'],org='0M 2M 0M -1m',slead=(th(mj=1)+'~7:12 ')*2+(th(mj=1,sh=2)+'~9:12 ')*2,crash=2,fill=8)
    s.sec(6,(4,4),pad='-3m9:16 0M7:16 2M:16',padt='choir',arp='-3m9:16 0M7:16 2M:16',arpp='0 2 4 5 4 2 3 1',bass='0 - - - - - - . 0 - - - 7 - - .',drums=['kx.....x...x.....','g........x.......','rx...x...x...x...'],lead='~14:12 11:4 ~9:16 ~11:12 7:4 ~6:16 ~9:12 6:4 ~2:16',crash=2)
    s.sec(6,(5,4),riff='0p - . 0m 0m - 0p - . 6 7 - . 0m 2p - . - 4p -',drums=['k=riff','s....x.......x...x...','cx.......x.......x...'],lead=solo(120,LYD,13,5,26,.9),org='0M 2M -1m',crash=2,fill=12); return s
def t4():  # Channel 62: sequencers, 15/16, static
    s=Song('channel',132,40,8); s.bal=dict(keys=1.25,slead=1.1); a='0m7 0m7 3M7 -2M'; p='0 2 4 1 3 5 2 4 3 1 4 2 5 3 1'
    s.sec(4,(15,16),arp=a,arpp=p,arpu=1,arpi='seq',arpg=.7,crash=0,drums=['zx.......x......'],fill=0)
    s.sec(8,(15,16),arp=a,arpp=p,arpu=1,arpi='seq',arpg=.6,bass='0 . 0 . 0 - . 0 . 0 - . 3 - 5',drums=['kx...x...x...x..','s....x.......x..','h..x...x...x...x'],pad='0m 0m 3M -2M',crash=0,fill=7)
    s.sec(12,(15,16),riff='0m 0m 0p - 0m 0m 7 - 0m 0m 10 - 8 7 5',drums=['k=riff','s....x.......x..','rx.x.x.x.x.x.x.x'],arp=a,arpp=p,arpu=1,arpi='seq',arpg=.35,slead=(R+'~0:17 ')*4,crash=4,fill=8)
    s.sec(8,(4,4),riff='-4p - - - -4m -4m - . -2p - - - -2m -2m 3 -',drums=['kx...x...x...x...','s....x.......x...','h..x...x...x...x.'],pad='-4M:8 -2M:8 0m:8 3M:8',padt='choir',arp='-4M:8 -2M:8 0m:8 3M:8',arpp='0 1 2 3 4 3 2 1',arpu=1,arpi='seq',arpg=.4,lead='~8:8 7:4 10:4 ~12:12 10:4 ~12:8 14:4 17:4 ~15:16',crash=2)
    s.sec(12,(15,16),riff='0m 0m 0p - 0m 0m 7 - 0m 0m 10 - 8 7 5',drums=['kx.x.x.x.x.x.x.x','s....x.......x..','bx...x...x...x..'],lead=solo(180,AEO,29,5,27),org='0m 0m 3M -2M',crash=3,dbl=1,fill=15); return s
def t5():  # The Fortieth Floor: 9/8 waltz of emerald and brass
    s=Song('crown',108,37,6); s.bal=dict(pad=1.25,keys=1.25); ch='0m9 5m9 -4M7 7M'
    s.sec(4,(9,8),piano='0+7:6 12:6 15:6 5+12:6 8:6 14:6 -4+3:6 8:6 12:6 -5+2:6 7:6 11:6',pad=ch,padt='choir',crash=0)
    s.sec(8,(9,8),piano='0+7:6 12:6 15:6 5+12:6 8:6 14:6 -4+3:6 8:6 12:6 -5+2:6 7:6 11:6',bass='0 - - - - - 0 - - - . . 7 - - - . .',drums=['kx.....x...........','g......x.....x.....','rx...x.x...x.x...x.'],pad=ch,slead='~7:18 8:6 7:6 5:6 ~3:18 ~2:18 '+'~12:18 14:6 12:6 8:6 ~7:18 ~11:18',crash=0,fill=6)
    r='0p - - - 0m 0m 7p - - - 0m 0m 8p - 7p - 3 -'
    s.sec(8,(9,8),riff=r,drums=['k=riff','s......x.....x.....','cx.....x.....x.....'],org='0m 5m -4M 7M',lead=(R+'~7:8 ')*4,pad=ch,padt='choir',crash=2,fill=9)
    s.sec(8,(9,8),riff='0m 0m 0m 0m 0m 0m 3p - - - 0m 0m 5p - 7p - 11 -',drums=['kx.x.x.x.x.x.x.x.x.','s......x.....x.....','rx.x.x.x.x.x.x.x.x.'],lead=solo(144,HM,41,5,28),org='0m 5m -4M 7M',crash=2,dbl=1,fill=9); return s
def t6():  # Service of Process (battle)
    s=Song('battle',164,40,2); r='0m 0m 0m 0m 7 - 0m 0m 10 - 0m 9 7 -  0m 0m 0m 0m 7 - 0m 0m 3p - 5p - 1p -'
    s.sec(2,(7,8),riff=r,drums=['k=riff','cx...x...x.x...'],crash=1,fill=6)
    s.sec(8,(7,8),riff=r,drums=['kx.x.x.x.x.x.x.','s....x.....x...','rx.x.x.x.x.x.x.'],org='0m 0m 0m 1M',orgr='x..x..x..x..x.',slead=(R+R)*2,crash=2)
    s.sec(8,(4,4),riff='0p - 0m 0m 3p - 0m 0m 5p - 0m 0m 6 5 3 1',drums=['kx..x..x.x..x..x.','s....x.......x...','bx...x...x...x...'],lead=solo(128,PHR,51,5,28),pad='0m 0m 1M -2m',crash=2,fill=8)
    s.sec(8,(7,8),riff='-4p - -4m -4m -4m -4m -2p - -2m -2m 3 - 2 -',drums=['kx...x...x.x...','s....x.....x...','cx...x...x.x...'],pad='-4M -2M 0m 3M',padt='choir',lead='~12:14 10:6 8:8 ~7:14 ~15:14 14:6 12:8 ~10:14 '+th(mul=2),crash=2,fill=10)
    s.sec(6,(7,8),riff=r,drums=['kx.x.x.x.x.x.x.','s....x.....x...','rx.x.x.x.x.x.x.'],org='0m 0m 1M',slead=solo(84,OCT,3,7,27),crash=2,dbl=1,fill=14); return s
def t7():  # Void Ab Initio (bosses)
    s=Song('boss',148,35,12); r='0a - 0m 0m 6 - 0m 0m 7 0m 0m 10 0m 11 0m 0m 1 0m 3 -  0a - 0m 0m 6 - 0m 0m 7 0m 0m 13 - 12 - 0m 8p - 7p -'
    s.sec(2,(5,4),riff=r,drums=['k=riff','cx.......x.......x...'],fill=8)
    s.sec(8,(5,4),riff=r,drums=['k=riff','s....x.......x...x...','rx.x.x.x.x.x.x.x.x.x.'],org='0m 0m 1M 0d',orgr='x..x..x..x..x..x..x.',crash=2,fill=10)
    s.sec(8,(7,8),riff='0p - 0m 0m 0m 0m 3p - 0m 0m 1p - 6p -',drums=['kx.x.x.x.x.x.x.','s....x.....x...','cx...x...x.x...'],pad='0m 0m 1M -4M',padt='choir',lead=(R+th(sh=1))*2,lead2=(th(sh=-5)+th(sh=-4))*2,crash=2,fill=8)
    s.sec(8,(4,4),riff='0p - - - - - - - 1p - - - 6p - - -',drums=['kx.....x...x.....','s........x.......','cx...x...x...x...'],pad='0m:16 1M:16 -4M:16 6M:16',padt='choir',slead='~12:12 11:4 ~7:16 ~8:12 7:4 ~5:16 ~12:12 15:4 ~18:16 ~19:16 ~13:16',crash=2,fill=12)
    s.sec(8,(5,4),riff='0m 0m 0m 0m 0m 0m 6 - 0m 0m 7 - 0m 0m 0m 10 - 11 1 -',drums=['kx.x.x.x.x.x.x.x.x.x.','s....x.......x...x...','bx...x...x...x...x...'],lead=solo(160,HM,77,4,28),org='0m 1M',crash=2,dbl=1,fill=20); return s
def t8():  # Read From the Stamp Up (ending): the theme, finally forwards, in major
    s=Song('ending',100,40,21); s.bal=dict(pad=1.2,keys=1.25); F=th(rev=0,mj=1); F2=th(rev=0,mj=1,sh=5)
    s.sec(4,(7,8),piano=th(rev=0)+F,pad='0m -4M 0M 5M',padt='choir',crash=0)
    s.sec(4,(7,8),piano=F+F,arp='0a9 5M7 -3m7 7s4',arpp='0 2 4 3 5 4 2',pad='0M 5M -3m 7M',bass='0 - - - - - 0 - - - 7 - - .',drums=['kx.....x...x...','g....x.....x...','rx.x.x.x.x.x.x.'],crash=0,fill=8)
    s.sec(8,(7,8),bpm=126,riff='0p - - 0m 0m 0m 7p - - 0m 5p - 4p -',drums=['kx.x...x.x.x...','s....x.....x...','bx...x...x.x...'],org='0M 5M -3m 7M',lead=(F+F2)*2,lead2=(th(rev=0,mj=1,sh=-5)+F)*2,pad='0M 5M -3m 7M',padt='choir',crash=2,fill=14)
    s.sec(2,(4,4),bpm=92,riff='0p - - - - - - - - - - - - - - - - - - - - - - - - - . . . . . .',drums=['kx...............................','cx...............................'],pad='0M',padt='choir',piano='0+7+16:32',crash=0,fill=0); return s
S=[t0,t1,t2,t3,t4,t5,t6,t7,t8]
def run(i):
    t=time.time(); s=S[i](); mx=s.go(); y=master(mx,s.name,[.8,.75,.8,.8,.85,.85,1,1,.9][i]); snr=adpcm(y,f'data/mus{i}.bin'); np.save(f'build/mus{i}.npy',y.astype(np.float32))
    sec=' '.join('%.0f'%(np.sqrt((a**2).mean())*1000) for a in np.array_split(y.mean(0),12))
    return '%d %s %.1fs snr %.1f rms L %.3f R %.3f frames %d | %s (%.0fs)'%(i,s.name,y.shape[1]/OUT,snr,y[0].std(),y[1].std(),y.shape[1]//F_,sec,time.time()-t)
F_=304
if __name__=='__main__':
    for i in map(int,sys.argv[1:]):
        try: print(run(i),flush=True)
        except Exception as e: import traceback; print(i,'FAIL',repr(e)); traceback.print_exc()
