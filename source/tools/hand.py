# hand.py: builds key lists. each item: (frame, key)
import sys
def ks(seq): return ' '.join(f'{f}:{k:X} {f+4}:0' for f,k in seq)
base=[(60,1),(140,1),(150,8)]+[(230+i*20,1) for i in range(38)]   # through intro
n=int(sys.argv[1]); t=1050
if n==1: s=[(t,0x10),(t+40,0x40)]+[(t+90+i*25,1) for i in range(5)]+[(t+260,1),(t+300,1),(t+330,1),(t+400,0x80),(t+430,1),(t+470,2),(t+520,8),(t+560,1),(t+590,1),(t+620,1),(t+650,2),(t+690,2)]
if n==2: s=[(t,8),(t+40,0x80),(t+50,0x80),(t+80,1),(t+110,1),(t+150,2),(t+190,2)]+[(t+240+i*22,0x40) for i in range(16)]+[(t+620,0x10)]+[(t+650+i*22,0x40) for i in range(30)]

if n==3:   # pace up and down until something objects, then use every kind of command
    s=[(t+i*24,0x40 if i%2==0 else 0x80) for i in range(18)]; b=t+18*24+90
    s+=[(b,0x40),(b+20,0x80),(b+40,0x10),(b+60,1),(b+90,1),(b+120,1),(b+260,0x10),(b+280,0x10),(b+300,1),(b+330,1),(b+350,1),(b+460,1),(b+480,0x10),(b+500,1),(b+620,1),(b+640,1)]; print('B',b,file=sys.stderr)
if n==4: s=[(t,0x40),(t+40,0x10)]+[(t+80,0x40)]+[(t+130+i*30,1) for i in range(5)]+[(t+300,1),(t+340,1),(t+380,1),(t+420,1),(t+460,0x80),(t+490,1),(t+530,2),(t+600,8)]
if n in(3,4): print(ks(base+s),file=open(f'build/k{n}.txt','w'))
