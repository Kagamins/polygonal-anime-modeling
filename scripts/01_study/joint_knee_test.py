# polygonal-anime-modeling / scripts/01_study/joint_knee_test.py
# Origin: body cage trial 17 Dec (original file joint/j.py).
# What: Knee test: the same limb with different joint loops bent by two bones; measures outline kept.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P joint_knee_test.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""knee test: the same limb with different loops at the joint, bent by the same two bones"""
import bpy
import numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
N=16; R=.062; T=np.arange(N)*2*math.pi/N          # col 0 = front (-y), bend folds the back
far=[-.22,-.15,-.09]; far2=[.09,.15,.22]
def ring(zf,zb): return [np.array((R*math.sin(t),-R*math.cos(t),zb+(zf-zb)*(.5+.5*math.cos(t)))) for t in T]
def build(kind):
    W=[]
    if kind=='one': L=[(0,0)]; W=[.5]
    if kind=='even': L=[(-.03,-.03),(0,0),(.03,.03)]; W=[.12,.5,.88]
    if kind=='tight back': L=[(-.045,-.012),(0,0),(.045,.012)]; W=[.12,.5,.88]
    if kind=='cap': L=[(-.052,-.012),(0,0),(.052,.012)]; W=[.12,.5,.88]
    rows=[(z,z) for z in far]+L+[(z,z) for z in far2]; w=[0]*3+W+[1]*3; V=[];K=[]
    for (a,b),q in zip(rows,w): V+=ring(a,b); K+=[q]*N
    F=[]; n=len(rows); m=3
    cap=set((m+r,c%N) for r in (0,1) for c in range(-3,3)) if kind=='cap' else set()
    for r in range(n-1):
        for c in range(N):
            if (r,c) in cap: continue
            F.append([r*N+c,r*N+(c+1)%N,(r+1)*N+(c+1)%N,(r+1)*N+c])
    if cap:      # ring of quads round a knee cap island: outer border 3 rows x 7 columns, inner one drawn in, cap pushed out 5 mm
        G={}
        for r in range(3):
            for c in range(7):
                o=V[(m+r)*N+(c-3)%N]; t=T[(c-3)%N]*1.; s=math.atan2(o[0],-o[1])*.66; z=o[2]*.60; p=np.array((math.sin(s)*(R+.006),-math.cos(s)*(R+.006),z)); G[r,c]=len(V); V.append(p); K.append(.5+(K[(m+r)*N]-.5)*.45)
        B=[(0,c) for c in range(7)]+[(1,6),(2,6)]+[(2,c) for c in range(5,-1,-1)]+[(1,0)]
        for i in range(len(B)):
            a,b=B[i],B[(i+1)%len(B)]; F.append([(m+a[0])*N+(a[1]-3)%N,(m+b[0])*N+(b[1]-3)%N,G[b],G[a]])
        for r in range(2):
            for c in range(6): F.append([G[r,c],G[r,c+1],G[r+1,c+1],G[r+1,c]])
    return np.array(V),F,np.array(K)
def bend(V,K,deg):      # below (w 0) stays, above (w 1) turns about x so the back closes
    a=math.radians(-deg); M=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]); return V*(1-K[:,None])+(V@M.T)*K[:,None]
def vol(V,F):
    F=F+[list(range(N))[::-1],[len_-N+i for i in range(N)]] if False else F; s=0
    for f in F:
        for i in range(1,len(f)-1): s+=np.dot(V[f[0]],np.cross(V[f[i]],V[f[i+1]]))/6
    return s
def closed(V,F,nr):
    e=(nr-1)*N; V2=np.vstack([V,V[:N].mean(0),V[e:e+N].mean(0)]); a,b=len(V),len(V)+1; return V2,F+[[a,(i+1)%N,i] for i in range(N)]+[[b,e+i,e+(i+1)%N] for i in range(N)]
if __name__=='__main__':
    for kind in ('one','even','tight back','cap'):
        V,F,K=build(kind); nr={'one':7}.get(kind,9); r0=None; out=[]
        for d in (0,60,90,120):
            P=bend(V,K,d); C,G=closed(P,F,nr); v=abs(vol(C,G)); r0=r0 or v
            # knee: how far the front stands from the joint, along the bisector
            h=math.radians(-d/2); b=np.array((0,-math.cos(h),-math.sin(h))); tr=BVHTree.FromPolygons([tuple(p) for p in P],F); hit=tr.ray_cast(Vector(b*.3),Vector(-b))[3]; front=.3-hit if hit else 0
            E=set(tuple(sorted((f[i],f[(i+1)%len(f)]))) for f in F for i in range(len(f))); L=np.array([[np.linalg.norm(V[a]-V[b_]),np.linalg.norm(P[a]-P[b_])] for a,b_ in E if abs(V[a][2])<.09 and abs(V[b_][2])<.09]); q=L[:,1]/L[:,0]
            # overlap: back of calf pushed into the thigh
            ov=len(tr.overlap(tr)); out.append((d,round(v/r0*100),round(front/R*100),round(q.max(),2),round(q.min(),2)))
        print(kind,len(F),'|',' '.join('%d: vol%d%% knee%d%% str%.2f/%.2f;'%o for o in out))
