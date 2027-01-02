"""Armpose suchen: Winkel (sx, ab, sz, el), mit denen die Hand an einer Stelle landet (Körper blickt nach −Y, rechte Hand)."""
import math, random, sys
def rx(a): c,s=math.cos(a),math.sin(a); return [[1,0,0],[0,c,-s],[0,s,c]]
def ry(a): c,s=math.cos(a),math.sin(a); return [[c,0,s],[0,1,0],[-s,0,c]]
def rz(a): c,s=math.cos(a),math.sin(a); return [[c,-s,0],[s,c,0],[0,0,1]]
def mm(a,b): return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def mv(a,v): return [sum(a[i][k]*v[k] for k in range(3)) for i in range(3)]
def fk(p, seite="r", O=0.27, U=0.25):
    sx=1 if seite=="l" else -1
    a,ab,sz,el=[math.radians(v) for v in p]
    R=mm(ry(-sx*ab),mm(rx(a),rz(sx*sz)))   # Schulter: Euler ZXY (erst um den Oberarm drehen, dann heben, dann abspreizen)
    S=[sx*0.225,0,1.35]
    E=[S[i]+mv(R,[0,0,-O])[i] for i in range(3)]
    R2=mm(R,rx(el)); H=[E[i]+mv(R2,[0,0,-U])[i] for i in range(3)]
    return E,H
def suche(ziel, seite="r", wunsch_z=None, n=60000, seed=1):
    rnd=random.Random(seed); best=None
    def kosten(p):
        E,H=fk(p,seite); d=math.dist(H,ziel)
        k=d*10
        sx=1 if seite=="l" else -1
        k+=max(0,(E[2]-1.34))*3                       # Ellbogen nicht über die Schulter
        k+=max(0,0.20-sx*E[0])*4                      # Ellbogen außen, nicht im Bauch
        k+=max(0,E[1]-0.02)*6                         # nicht hinter den Rücken
        k+=(abs(p[1])+abs(p[2]))*0.0015
        return k
    for i in range(n):
        if best is None or rnd.random()<0.3:
            p=(rnd.uniform(-110,0),rnd.uniform(-10,60),rnd.uniform(-90,20),rnd.uniform(-140,-2))
        else:
            s=12*(1-i/n)+0.5; p=tuple(best[1][k]+rnd.gauss(0,s) for k in range(4)); p=(p[0],p[1],p[2],min(-2,max(-142,p[3])))
        k=kosten(p)
        if best is None or k<best[0]: best=(k,p)
    return best
if __name__=="__main__":
    for nm,p in (("trinken",(-92,14,-48,-130)),("zeigzettel",(-62,26,-4,-66)),("moehre_nase",(-84,20,-30,-112)),("handy_schauen",(-28,8,-40,-105))):
        E,H=fk(p); print(f"{nm:14s} Ellbogen {[round(v,2) for v in E]} Hand {[round(v,2) for v in H]}")
    for nm,z in (("moehre_vor",(0.0,-0.40,1.52)),("abbeissen",(-0.165,-0.235,1.485))):
        k,p=suche(z); E,H=fk(p); print(f"{nm:14s} {[round(v) for v in p]} Ellbogen {[round(v,2) for v in E]} Hand {[round(v,3) for v in H]} Kosten {k:.3f}")
