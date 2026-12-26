# spacing and skew of quads
"""cage_quality.py: spacing and skew of the quads of a cage, before smoothing (idea and limits after GrinningStudios/blender-character-workflow, MIT; written anew).
report(points, quads) -> dict. Stop and reroute rows on `stop`; look at everything in `look`. Triangles are skipped.
  stop: a corner under 30 or over 150 degrees, sides 6:1 or worse, a neighbour more than 4 times as large, or three flagged quads in a row
  look: 40 / 140 degrees, sides 4:1, neighbour 3 times as large"""
import numpy as np
from collections import defaultdict
def report(P,Q):
    P=np.asarray(P,float);Q=np.array([q for q in Q if len(set(q))==4]);q=P[Q];u=np.roll(q,-1,1)-q;w=np.roll(q,1,1)-q;l=np.linalg.norm(u,axis=2);cr=np.linalg.norm(np.cross(u,w),axis=2)
    ang=np.degrees(np.arctan2(cr,(u*w).sum(2)));ratio=l.max(1)/np.maximum(l.min(1),1e-12);area=cr.sum(1)/4;own=defaultdict(list)
    for i,f in enumerate(Q):
        for a,b in zip(f,np.roll(f,-1)):own[tuple(sorted((int(a),int(b))))].append(i)
    jump=np.ones(len(Q))
    for v in own.values():
        if len(v)==2:
            a,b=v;r=max(area[a],area[b])/max(min(area[a],area[b]),1e-15);jump[a]=max(jump[a],r);jump[b]=max(jump[b],r)
    look=(ang.min(1)<40)|(ang.max(1)>140)|(ratio>=4)|(jump>3);stop=(ang.min(1)<30)|(ang.max(1)>150)|(ratio>=6)|(jump>4)
    seen=set();runs=[]
    nb=defaultdict(set)
    for v in own.values():
        if len(v)==2 and look[v[0]] and look[v[1]]:nb[v[0]].add(v[1]);nb[v[1]].add(v[0])
    for s in np.where(look)[0]:
        if s in seen:continue
        st=[s];c=[]
        while st:
            x=st.pop()
            if x in seen:continue
            seen.add(x);c.append(int(x));st+=nb[x]
        if len(c)>=3:runs.append(c)
    return dict(quads=len(Q),angles=(round(float(ang.min()),1),round(float(ang.max()),1)),worst_sides=round(float(ratio.max()),2),worst_neighbour=round(float(jump.max()),2),look=np.where(look)[0].tolist(),stop=np.where(stop)[0].tolist(),runs=runs)
if __name__=='__main__':
    g=np.array([(x,y,0) for y in range(5) for x in range(5)],float);f=[(5*y+x,5*y+x+1,5*y+x+6,5*y+x+5) for y in range(4) for x in range(4)];r=report(g,f);assert not r['look'] and not r['stop']
    g[12]=(2.9,2.9,0);r=report(g,f);assert r['stop'];print('clean grid passes, a pushed point is caught:',r['stop'],r['angles'])
