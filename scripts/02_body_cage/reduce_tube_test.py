# polygonal-anime-modeling / scripts/02_body_cage/reduce_tube_test.py
# Origin: 17 Dec (original file reduce/tube.py).
# What: Tube test of a reduction row near a bend.
# Paths to set (relative to the folder you run from): work/body2, work/reduce
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P reduce_tube_test.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

import sys; sys.path[:0]=['work/body2','work/reduce']
import numpy as np; from cage import catmull; from reduce_templates import T
def tube(tp,reps,r=1,h=.45,up=4,dn=4,hr=None,shift=0):
    """limb along x: rows of columns, one reduction row in the middle at x=shift"""
    t=T.get(tp); V=[];F=[];key={}; hr=hr or h
    def vid(a,x):
        k=(round(a*1e4)%10000,round(x*1e4)); 
        if k not in key: key[k]=len(V); V.append((x,r*np.cos(2*np.pi*a),r*np.sin(2*np.pi*a)))
        return key[k]
    if t is None: nt=nb=tp
    else: nt=reps*sum(abs(p[1]-1)<1e-9 for p in t['p'].values())-reps; nb=reps*sum(abs(p[1])<1e-9 for p in t['p'].values())-reps
    x0=shift+hr/2; x1=shift-hr/2
    for k in range(up):
        for c in range(nt): F.append([vid(c/nt,x0+h*(k+1)),vid(c/nt,x0+h*k),vid((c+1)/nt,x0+h*k),vid((c+1)/nt,x0+h*(k+1))])
    for k in range(dn):
        for c in range(nb): F.append([vid(c/nb,x1-h*k),vid(c/nb,x1-h*(k+1)),vid((c+1)/nb,x1-h*(k+1)),vid((c+1)/nb,x1-h*k)])
    if t is None:
        for c in range(nt): F.append([vid(c/nt,x0),vid(c/nt,x1),vid((c+1)/nt,x1),vid((c+1)/nt,x0)])
    else:
        for q in range(reps):
            m={n:vid((q+p[0])/reps,x1+p[1]*hr) for n,p in t['p'].items()}
            F+=[[m[i] for i in f.split()] for f in t['f']]
    return np.array(V),F
def bump(V,F,r=1):      # uneven radius of the smooth limb, per ring group
    S=catmull(len(V),F)[0]@V; inn=abs(S[:,0])<.7; R=np.hypot(S[inn,1],S[inn,2]); return S,R
def bend(S,deg,w=.5):      # two bones along x, joint at 0, linear blend; weight runs over +-w
    a=np.radians(deg); u=np.clip((S[:,0]+w)/(2*w),0,1); u=u*u*(3-2*u); R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); return S*(1-u[:,None])+(S@R.T)*u[:,None]
def stretch(S,P,G):
    E={(min(a,b),max(a,b)) for f in G for a,b in zip(f,f[1:]+f[:1])}; E=np.array([e for e in E if abs(S[e[0]][0])<1.2]); l0=np.linalg.norm(S[E[:,0]]-S[E[:,1]],axis=1); l1=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1); return l1/l0,l0
def crease(P,G,S):      # how sharply neighbouring faces meet on the outside of the bend, in degrees
    n={}; N=[]
    for i,f in enumerate(G):
        q=P[f]; v=np.cross(q[2]-q[0],q[3]-q[1]); N.append(v/(np.linalg.norm(v)+1e-9))
        for a,b in zip(f,f[1:]+f[:1]): n.setdefault((min(a,b),max(a,b)),[]).append(i)
    return np.array([np.degrees(np.arccos(np.clip(N[v[0]]@N[v[1]],-1,1))) for e,v in n.items() if len(v)==2 and abs(S[e[0]][0])<1.2])
if __name__=='__main__':
    for nm,reps in((24,1),(12,1),('2 to 1, triangle',12),('4 to 2',6),('3 to 1',8),('3 to 2, row leaves left',0)):
        if reps==0: continue
        for sh in((0,) if isinstance(nm,int) else(0,1.0)):
            V,F=tube(nm,reps,shift=sh); X,G=catmull(len(V),F); S=X@V; zone=abs(S[:,0]-sh)<.5; R=np.hypot(S[zone,1],S[zone,2]); P=bend(S,100); k,l=stretch(S,P,G); c0=crease(S,G,S-np.array([sh,0,0])); c=crease(P,G,S)
            print('%-18s at %.0f  faces %3d  radius %.3f-%.3f  rest crease p95 %.0f max %.0f | bent: crease p95 %.0f max %.0f  stretch max %.2f'%(nm,sh,len(F),R.min(),R.max(),np.percentile(c0,95),c0.max(),np.percentile(c,95),c.max(),k.max()))
