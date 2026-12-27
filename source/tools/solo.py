# solo(): writes guitar and synth solos. Shared with ODD METER, the album before this one.
import numpy as np
def solo(n16,sc,seed,lo=0,hi=26,fast=1.):
    """phrases built like a player would: a sequenced run, a leap, then a long bent note on a strong tone"""
    r=np.random.default_rng(seed); L=[s+12*o for o in range(-1,4) for s in sc]; L=[x for x in L if lo<=x<=hi]; i=len(L)//3; out=[]; p=0
    cells=[(0,1,2,1),(0,1,2,3),(0,2,1,3),(3,2,1,0),(0,-1,0,2),(0,1,0,-1),(2,0,1,-1)]
    while p<n16:
        c=cells[r.integers(len(cells))]; dirn=1 if i<len(L)*.45 else -1 if i>len(L)*.7 else r.choice([1,-1]); d=1 if r.random()<fast else 2; reps=int(r.integers(3,6))
        for k in range(reps):
            for q in c:
                if p>=n16: break
                j=int(np.clip(i+q*dirn,0,len(L)-1)); out.append((L[j],min(d,n16-p))); p+=d
            i=int(np.clip(i+dirn*(1 if r.random()<.7 else 2),0,len(L)-1))
        if p<n16:
            tgt=[j for j,x in enumerate(L) if x%12 in(0,sc[4],sc[2])]; j=min(tgt,key=lambda j:abs(j-i-dirn*2)+r.random()); d=int(r.choice([5,6,8,10])); d=min(d,n16-p); out.append((L[j],d)); p+=d; i=j
            if p<n16 and r.random()<.6: d=min(int(r.choice([1,2])),n16-p); out.append(('r',d)); p+=d
    return ' '.join('%s%s:%d'%('~' if d>=5 else '',n,d) for n,d in out)
