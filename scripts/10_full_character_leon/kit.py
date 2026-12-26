# polygonal-anime-modeling / scripts/10_full_character_leon/kit.py
# Origin: Leon C-E, 22-23 Dec 2026. Strips, slabs, turned parts and lines laid on a surface. Needs polykit.py from 00_common.
# Paths under work/leon are from the build machine: change them.
"""Leon kit: polykit + strips, slabs, discs. Blender frame, metres, front = -Y, his left = +X, middle at x = 0."""
import numpy as np, math
import polykit as pk
from polykit import Loft, Arm, Fn, Mesh, plate, ring, loft, catmull, normal, Table, lerp, sstep
pi=math.pi
A=lambda *a:np.array(a,float)
nz=lambda v:v/(np.linalg.norm(v)+1e-12)
def dens(P,step,closed=False):
    """resample a polyline, keeping its corners"""
    P=[np.asarray(p,float) for p in P]
    if closed: P=P+[P[0]]
    o=[]
    for a,b in zip(P,P[1:]):
        n=max(1,round(np.linalg.norm(b-a)/step)); o+= [a+(b-a)*k/n for k in range(n)]
    if not closed:o.append(P[-1])
    return o
def strip(M,P,N,width,h,mat,weight,base=.003,bev=.35,closed=False,side=0.0,hb=None):
    """raised band along points P with normals N. side shifts the band sideways (in widths). 4 points across, mitred corners, closed ends"""
    P=[np.asarray(p,float) for p in P];n=len(P);R=[]
    for i in range(n):
        a=P[i]-P[i-1] if (i or closed) else P[1]-P[0]; b=P[(i+1)%n]-P[i] if (i<n-1 or closed) else P[i]-P[i-1]
        a,b=nz(a),nz(b); nn=nz(np.asarray(N[i],float)); sa,sb=nz(np.cross(nn,a)),nz(np.cross(nn,b)); s=nz(sa+sb); k=1/max(.45,float(s@sa)); s=s*k
        w=width(i/(n-1)) if callable(width) else width
        c=P[i]+s*side*w; e=min(bev*w,.004)
        R.append([c-s*w/2-nn*base,c-s*(w/2-e*.3)+nn*h*.75,c-s*(w/2-e)+nn*h,c+s*(w/2-e)+nn*h,c+s*(w/2-e*.3)+nn*h*.75,c+s*w/2-nn*base])
    V=[p for r in R for p in r];F=[];m=6;UV=[]
    L=np.r_[0,np.cumsum([np.linalg.norm(P[i+1]-P[i]) for i in range(n-1)])]
    for i in range(n):
        for j,x in enumerate((-.6,-.5,-.4,.4,.5,.6)): UV.append((x*(width if not callable(width) else .01),L[i]))
    for i in range(n if closed else n-1):
        k=(i+1)%n
        for j in range(m-1): F.append((i*m+j,i*m+j+1,k*m+j+1,k*m+j))
    if not closed:
        for i in (0,n-1): F+= [(i*m,i*m+1,i*m+4,i*m+5),(i*m+1,i*m+2,i*m+3,i*m+4)] if i==0 else [(i*m+5,i*m+4,i*m+1,i*m),(i*m+4,i*m+3,i*m+2,i*m+1)]
    # orient
    f=F[2+ (m-1)*(min(n-2,n//2))]; q=[V[i] for i in f]
    if np.dot(np.cross(q[2]-q[0],q[3]-q[1]),N[min(n-2,n//2)])<0: F=[tuple(reversed(f)) for f in F]
    return M.add(V,F,mat,weight,UV)
def on(S,path,step=.02,off=0,closed=False,ref=None):
    """(u,v) path on a surface -> points, normals"""
    K=[np.array(p,float) for p in path]
    if closed:K=K+[K[0]]
    o=[]
    for a,b in zip(K,K[1:]):
        n=max(1,round(np.linalg.norm(S(*b)-S(*a))/step)); o+=[a+(b-a)*k/n for k in range(n)]
    if not closed:o.append(K[-1])
    N=[]
    P=[]
    for uv in o:
        n=normal(S,*uv,ref); P.append(S(*uv)+n*off); N.append(n)
    return P,N
def sline(M,S,path,width,h,mat,weight,step=.02,closed=False,off=0,**k):
    P,N=on(S,path,step,off,closed); return strip(M,P,N,width,h,mat,weight,closed=closed,**k)
def slab(M,poly,h,mat,weight,c=None,n=None,bev=.004,base=.004,rows=2,wall=None,dome=0):
    """flat-ish convex panel from a closed outline of 3D points: outer wall, bevel, rings to a small core. poly even count -> closes in quads"""
    P=[np.asarray(p,float) for p in poly];m=len(P);cen=np.mean(P,0) if c is None else np.asarray(c,float)
    if n is None:
        n=np.zeros(3)
        for i in range(m): n+=np.cross(P[i]-cen,P[(i+1)%m]-cen)
        n=nz(n)
    n=np.asarray(n,float); r=np.mean([np.linalg.norm(p-cen) for p in P]); R=[[p-n*base for p in P],[p+n*h*.72 for p in P],[p+(cen-p)*min(.5,bev/r)+n*h for p in P]]
    for k in range(1,rows): t=min(.5,bev/r)+(1-min(.5,bev/r))*k/rows*.75; R.append([p+(cen-p)*t+n*(h+dome*(1-(1-t)**2)) for p in P])
    V=[p for r_ in R for p in r_];F=[]
    for j in range(len(R)-1):
        for i in range(m): F.append((j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i))
    b=(len(R)-1)*m
    for i in range(m//2-1): F.append((b+i,b+i+1,b+m-2-i,b+m-1-i))
    e1=nz(P[1]-P[0]);e2=np.cross(n,e1);UV=[((p-cen)@e1,(p-cen)@e2) for p in V]
    for i in range(m): UV[i]=(UV[i][0]*1.25,UV[i][1]*1.25)
    q=[V[i] for i in F[b-m]]
    if np.dot(np.cross(q[2]-q[0],q[3]-q[1]),n)<0:F=[tuple(reversed(f)) for f in F]
    return M.add(V,F,mat,weight,UV)
def frame(n,up=(0,0,1)):
    n=nz(np.asarray(n,float));u=nz(np.cross(up,n));return u,np.cross(n,u),n
def turned(M,c,axis,prof,mat,weight,n=16,sq=1.0,up=(0,0,1),ph=0,pw=2.0):
    """turned piece: prof = [(height along the axis, radius)], closed at the far end if its radius is small. mat may be a list per step"""
    u,v,w=frame(axis,up);R=[]
    for h,r in prof:
        L=[]
        for i in range(n):
            a=2*pi*(i+ph)/n;ca,sa=math.cos(a),math.sin(a);e=2/pw
            L.append(np.asarray(c,float)+w*h+u*r*math.copysign(abs(ca)**e,ca)+v*r*sq*math.copysign(abs(sa)**e,sa))
        R.append(L)
    m=(lambda j,i:mat[min(j,len(mat)-1)]) if isinstance(mat,list) else mat
    ax=w;cc=np.asarray(c,float)
    return loft(M,R,m,weight,cap0=False,cap1=True,out=lambda q:(q-cc)-ax*((q-cc)@ax)+ax*1e-3*0+ (ax*.02))
def fix_out(M,f0,cen):
    pass
