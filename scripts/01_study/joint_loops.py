# polygonal-anime-modeling / scripts/01_study/joint_loops.py
# Origin: body cage trial (original file joint/k.py).
# What: Joint loop builder: loop heights front/back, weights, cap ring and island.
# Local imports: j (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P joint_loops.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

import bpy,numpy as np,math,itertools
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from joint_knee_test import N,R,T,ring,bend,vol,closed
def build(Lz,Lw,cap=None,inset=.6,capw=None,out=.005,half=3):
    """Lz: (front,back) height of each joint loop, Lw its weight; cap=r: the strip between loops r and r+1 gets a ring and an island of len(capw)-1 rows in front"""
    far=[-.22,-.15,-.095]; far2=[.095,.15,.22]; rows=[(z,z) for z in far]+Lz+[(z,z) for z in far2]; w=[0]*3+list(Lw)+[1]*3; V=[];K=[]
    for (a,b),q in zip(rows,w): V+=ring(a,b); K+=[q]*N
    F=[]; r0=3+cap if cap is not None else None
    for r in range(len(rows)-1):
        for c in range(N):
            if r==r0 and (c+half)%N<2*half: continue
            F.append([r*N+c,r*N+(c+1)%N,(r+1)*N+(c+1)%N,(r+1)*N+c])
    if cap is not None:
        z0,z1=Lz[cap][0],Lz[cap+1][0]; m=len(capw); G={}; nc=2*half-1      # island one column narrower each side: the ends of the ring close as kites
        for i in range(m):
            for c in range(nc):
                s=T[1]*(c-(nc-1)/2); z=(z0+z1)/2+(z1-z0)*inset*(i/(m-1)-.5) if m>1 else 0; rr=R+out*math.cos(s); G[i,c]=len(V); V.append(np.array((math.sin(s)*rr,-math.cos(s)*rr,z))); K.append(capw[i])
        col=lambda c:(c-half)%N; bot=[r0*N+col(c) for c in range(2*half+1)]; top=[(r0+1)*N+col(c) for c in range(2*half+1)]
        for i in range(m-1):
            for c in range(nc-1): F.append([G[i,c],G[i,c+1],G[i+1,c+1],G[i+1,c]])
        for c in range(nc-1): F.append([bot[c+1],bot[c+2],G[0,c+1],G[0,c]]); F.append([G[m-1,c],G[m-1,c+1],top[c+2],top[c+1]])
        for sgn,e,ic in ((1,0,0),(-1,2*half,nc-1)):      # ends
            n1=1 if sgn>0 else 2*half-1; side=[bot[n1]]+[G[i,ic] for i in range(m)]+[top[n1]]; pb,pt=bot[e],top[e]
            # odd count of side edges: middle edge to a quad with pb,pt; the rest fan as triangles-free kites where possible
            k=len(side)-1; mid=k//2
            for i in range(mid): F.append([pb,side[i],side[i+1]][::1 if sgn>0 else -1])
            if k%2: F.append([pb,side[mid],side[mid+1],pt][::1 if sgn>0 else -1])
            for i in range(mid+(k%2),k): F.append([pt,side[i],side[i+1]][::1 if sgn>0 else -1])
            if not k%2: F.append([pb,side[mid],pt][::1 if sgn>0 else -1])
    return np.array(V),F,np.array(K),len(rows)
def test(V,F,K,nr,degs=(60,90,120,135)):
    v0=abs(vol(*closed(V,F,nr))); o=[]
    for d in degs:
        P=bend(V,K,d); v=abs(vol(*closed(P,F,nr)))/v0; h=math.radians(-d/2); tr=BVHTree.FromPolygons([tuple(p) for p in P],F); m=[]
        for t in (-.35,0,.35): b=np.array((0,-math.cos(h+t),-math.sin(h+t))); q=tr.ray_cast(Vector(b*.3),Vector(-b))[3]; m.append((.3-q)/R if q else 0)
        E=set(tuple(sorted((f[i],f[(i+1)%len(f)]))) for f in F for i in range(len(f))); q=np.array([np.linalg.norm(P[a]-P[b])/np.linalg.norm(V[a]-V[b]) for a,b in E if abs(V[a][2])<.1 and abs(V[b][2])<.1])
        o.append((d,v,m[1],min(m),q.max()))
    return o
sh=lambda n,F,o:print('%-34s %3d faces %2d tris | '%(n,len(F),sum(len(f)==3 for f in F))+'  '.join('%d: vol %3d knee %3d str %.1f'%(d,v*100,m*100,s) for d,v,m,_,s in o))
if __name__=='__main__':
    e=lambda f,b:(f,b)
    sh('1 loop',[0],[]) if 0 else None
    for n,a in {'1 loop':([(0,0)],[.5]),'3 even loops .12/.5/.88':([(-.03,-.03),(0,0),(.03,.03)],[.12,.5,.88]),'3 loops fan .12/.5/.88':([(-.045,-.012),(0,0),(.045,.012)],[.12,.5,.88]),
                '2 loops fan 0/1':([(-.03,-.006),(.03,.006)],[0,1]),'2 loops fan .1/.9':([(-.03,-.006),(.03,.006)],[.1,.9])}.items():
        V,F,K,nr=build(*a); sh(n,F,test(V,F,K,nr))
    for nm,Lz,Lw,cw,ins in [('cap 1 row',[(-.05,-.007),(.05,.007)],[.05,.95],[.2,.8],.5),('cap 1 row b.3',[(-.05,-.007),(.05,.007)],[.05,.95],[.3,.7],.5),('cap 3 rows',[(-.05,-.007),(.05,.007)],[0,1],[.12,.35,.65,.88],.66),('cap 2 rows',[(-.05,-.007),(.05,.007)],[0,1],[.15,.5,.85],.6),('cap on shin',[(-.05,-.007),(.05,.007)],[0,1],[.0,.12,.25],.6),('cap mostly shin',[(-.05,-.007),(.05,.007)],[0,1],[.1,.25,.45],.6)]:
        V,F,K,nr=build(Lz,Lw,0,ins,cw); sh(nm,F,test(V,F,K,nr))
