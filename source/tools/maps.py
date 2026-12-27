# five floors, read from the stamp up.  # wall  D door  K locked  W records window  E lift  C box  n note  k key  B boss  M guardian  h hidden  1-4 clocks  u corridor that repeats  s switch  G/g gates
M=[
"""################
#C..#....L..#.C#
#.#.#.####..#..#
#L#.D.#C.#.nD.L#
#.#.#.##D#..#..#
#...#..L....####
##.##.####.#...#
#..L..#..#.#.E.#
#.##.##.L#.#.B.#
#.#C.#...D.##K##
#.####.#.#....L#
#.L..D.#.###.#.#
#.##.###.#kL.#.#
#.W..#.L..##.#.#
#S#.C#.#.C##...#
################""",
"""################
#C.L..D..L.#..E#
#.###.#..#.#.###
#.#C#.####.#.B.#
#.#h#...L#.###K#
#.L..2.#.#..L..#
###D##.#.##.##.#
#.....L#..D.#C.#
#.##.###.##.####
#.1#.#n..#..L..#
#.##.#.#.#.###.#
#L.......D.#C#.#
#.####.#.###h#.3
#.WC.D.#L....D.#
#S#..#.4.##.C#.#
################""",
"""################
#C...L#..L..#C.#
#.##..#.##..h..#
#..#D##.##D#####
##L....n.L...u.#
#.##D##.######.#
#.#..L#...C##L.#
#.#.C.####.##k##
#L######L..#####
#.#..L.D..#E...#
#.#.##.#######L#
#.D.#C.#C.##.B.#
#.#.####.h..#K##
#.W...L..D.L...#
#S##C#.C##.#.C.#
################""",
"""################
#C.L..#..C#L..C#
#.###.#.#.#.##.#
#.s.#.D.#.g..#.#
#.#.#G###.##.#h#
#...L...#L...#.#
##.####.###g##.#
#L...n#...#..L.#
#.##.####.s.##.#
#.#C.D.L..#.#..#
#.####.##.#.G.k#
#.L..G.#C.#.####
#.##.#.####L..K#
#.W..s.L..G.##B#
#S#.C###C.##.E.#
################""",
"""################
#C.L.##..##.L.C#
#.##.##L.##.##.#
#.#M..#BB#..M#.#
#.#.#.#..#.#.#.#
#L..#.#KK#.#..L#
#.#.###..###.#.#
#.#...L..L...#.#
#.##.#....#.##.#
#....D.##.D....#
####.#....#.####
#C.#.##.L##.#.C#
#.L..D...#...L.#
#.##.#.W.D.#.#.#
#M..L#.S##...#n#
################"""]
SOLID='#DKWEChsGg1234'
def grid(i): return [list(r) for r in M[i].split('\n')]
if __name__=='__main__':
    from collections import deque
    for i in range(5):
        g=grid(i); assert len(g)==16 and all(len(r)==16 for r in g),(i,[len(r) for r in g])
        P={c:(x,y) for y,r in enumerate(g) for x,c in enumerate(r)}; s=P['S']; goal='E' if i<4 else 'B'
        # state: x,y,key,onair,clocks/guards mask, boss
        q=deque([(s,0,1,0,0)]); seen={q[0]:0}; got=set(); first={}
        while q:
            st=q.popleft(); (x,y),k,a,m,b=st; nx=[]
            for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
                X,Y=x+dx,y+dy; c=g[Y][X]; first.setdefault(c,seen[st]); got.add((X,Y)) if c=='C' else 0
                if c in '#WE' : continue
                if c=='s': nx.append(((x,y),k,1-a,m,b)); continue
                if c in '1234':
                    n=int(c)-1; nx.append(((x,y),k,a,m+1 if m==n else m,b)); continue
                if c=='K' and not((i in(0,2,3) and k) or(i==1 and m==4) or(i==4 and bin(m).count('1')==3)): continue
                if c=='G' and a or c=='g' and not a: continue
                mm=m
                if c=='M': mm|=1<<[(3,3),(12,3),(1,14)].index((X,Y))
                nx.append(((X,Y),1 if c=='k' else k,a,mm,1 if c=='B' else b))
            for n in nx:
                if n not in seen: seen[n]=seen[st]+1; q.append(n)
        # exit only after the boss?
        early=[z for z in seen if z[4]==0 and any(g[z[0][1]+dy][z[0][0]+dx]=='E' for dx,dy in((1,0),(-1,0),(0,1),(0,-1)))]
        allc=sum(r.count('C') for r in g); print(i,'states',len(seen),'steps to',goal,first.get(goal),'boxes',len(got),'/',allc,'exit before boss:',bool(early),'open',sum(c not in SOLID for r in g for c in r))
