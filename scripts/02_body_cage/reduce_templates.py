# polygonal-anime-modeling / scripts/02_body_cage/reduce_templates.py
# Origin: 17 Dec (original file reduce/red.py).
# What: Loop reduction templates (4-2, 3-1, 5-3, 3-2, 2-1) built, checked and smoothed.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P reduce_templates.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Loop reductions as templates. Columns of a band m wide at the top, n at the bottom. Faces are checked, smoothed once, and the band is bent round a limb to see bumps."""
import numpy as np,sys,collections
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
def catmull(n,F):      # one Catmull-Clark step as a matrix, open borders kept
    import collections; E={}; 
    for fi,f in enumerate(F):
        for a,b in zip(f,f[1:]+f[:1]): E.setdefault((min(a,b),max(a,b)),[]).append(fi)
    el=list(E); ei={e:i for i,e in enumerate(el)}; N_=n+len(el)+len(F); M_=np.zeros((N_,n)); fp=np.zeros((len(F),n))
    for i,f in enumerate(F): fp[i,f]=1/len(f)
    M_[n+len(el):]=fp; vf=collections.defaultdict(list); ve=collections.defaultdict(list)
    for i,f in enumerate(F): [vf[v].append(i) for v in f]
    for e in el: ve[e[0]].append(e); ve[e[1]].append(e)
    for i,e in enumerate(el):
        r=M_[n+i]
        if len(E[e])==2: r[list(e)]+=.25; r+=.25*(fp[E[e][0]]+fp[E[e][1]])
        else: r[list(e)]+=.5
    for v in range(n):
        be=[e for e in ve[v] if len(E[e])==1]; r=M_[v]
        if be:
            r[v]+=.75
            for e in be: r[e[0] if e[1]==v else e[1]]+=.125
            continue
        k=len(vf[v]); r+=fp[vf[v]].sum(0)/k/k
        for e in ve[v]: r[list(e)]+=.5*2/k/k
        r[v]+=(k-3)/k
    G_=[]
    for i,f in enumerate(F):
        for a,b,c in zip(f,f[1:]+f[:1],f[-1:]+f[:-1]): G_.append([a,n+ei[min(a,b),max(a,b)],n+len(el)+i,n+ei[min(a,c),max(a,c)]])
    return M_,G_
# each template: points (x 0..1, y 1 top .. 0 bottom), faces; borders: top columns, bottom columns, left/right rows
T={}
T['3 to 1']=dict(p=dict(a0=(0,1),a1=(1/3,1),a2=(2/3,1),a3=(1,1),c1=(1/3,.5),c2=(2/3,.5),b0=(0,0),b1=(1,0)),f=['a0 b0 c1 a1','a1 c1 c2 a2','a2 c2 b1 a3','c1 b0 b1 c2'])
T['4 to 2']=dict(p=dict(a0=(0,1),a1=(.25,1),a2=(.5,1),a3=(.75,1),a4=(1,1),c1=(.25,.5),c2=(.5,.5),c3=(.75,.5),b0=(0,0),b1=(.5,0),b2=(1,0)),f=['a0 b0 c1 a1','a1 c1 c2 a2','a2 c2 c3 a3','a3 c3 b2 a4','c1 b0 b1 c2','c2 b1 b2 c3'])
T['5 to 3']=dict(p=dict(a0=(0,1),a1=(.2,1),a2=(.4,1),a3=(.6,1),a4=(.8,1),a5=(1,1),c1=(.2,.5),c2=(.4,.5),c3=(.6,.5),c4=(.8,.5),b0=(0,0),b1=(1/3,0),b2=(2/3,0),b3=(1,0)),f=['a0 b0 c1 a1','a1 c1 c2 a2','a2 c2 c3 a3','a3 c3 c4 a4','a4 c4 b3 a5','c1 b0 b1 c2','c2 b1 b2 c3','c3 b2 b3 c4'])
T['2 to 1, triangle']=dict(p=dict(a0=(0,1),a1=(.5,1),a2=(1,1),b0=(0,0),b1=(1,0)),f=['a0 b0 a1','a1 b0 b1','a2 a1 b1'])
T['3 to 2, row leaves left']=dict(p=dict(a0=(0,1),a1=(1/3,1),a2=(2/3,1),a3=(1,1),l=(0,.5),c=(.36,.5),b0=(0,0),b1=(.5,0),b2=(1,0)),f=['a0 l c a1','a1 c b1 a2','a2 b1 b2 a3','l b0 b1 c'])
if __name__=='__main__':
    for k,t in T.items():
        n=list(t['p']); F=[f.split() for f in t['f']]; P=np.array([t['p'][i] for i in n]); s=[]
        for f in F: q=P[[n.index(i) for i in f]]; s.append(sum(q[i][0]*q[(i+1)%len(f)][1]-q[(i+1)%len(f)][0]*q[i][1] for i in range(len(f)))/2)
        an=[]
        for f in F:
            q=P[[n.index(i) for i in f]]
            for i in range(len(f)): u,v=q[i-1]-q[i],q[(i+1)%len(f)]-q[i]; an.append(np.degrees(np.arccos(u@v/np.linalg.norm(u)/np.linalg.norm(v))))
        print(k,'| quads',sum(len(f)==4 for f in F),'tris',sum(len(f)==3 for f in F),'| area',round(sum(s),3),'min',round(min(s),3),'| corner angles %d-%d'%(min(an),max(an)))
