# polygonal-anime-modeling / scripts/10_full_character_leon/hairnorm.py
# Origin: Leon C-E, 22-23 Dec 2026. Puts the wanted shading directions (hair.NRM) on the hair after the weighted normals.
# Paths under work/leon are from the build machine: change them.
"""shading normals of the hair sheets: put on after the weighted normals"""
import numpy as np
from scipy.spatial import cKDTree
def apply(o,NRM,off):
    me=o.data;P=np.array([p for p,_ in NRM])+off;N=np.array([n for _,n in NRM]);V=np.array([v.co[:] for v in me.vertices]);VN=np.array([v.vector[:] for v in me.vertex_normals])
    T=cKDTree(P);O=VN.copy();bad=0
    for i,p in enumerate(V):
        c=T.query_ball_point(p,3e-5)
        if not c:bad+=1;continue
        n=np.sum([N[k] for k in c],0);l=np.linalg.norm(n)
        if l>1e-3:O[i]=n/l
    me.normals_split_custom_set_from_vertices([tuple(n) for n in O]);return bad
