# polygonal-anime-modeling / scripts/08_outfits/quick_views.py
# Origin: Cyber Agent (original file ca/allv.py).
# What: Quick z-buffer views of all parts without Blender.
# Local imports: cyber, zr (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): /tmp/ca.jpg, /tmp/cah.jpg
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P quick_views.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

import numpy as np,cv2,pickle,sys
from zr import render
import outfit_coat_cyberagent as cyber, hair_bob as hs
cyber.build(); h=hs.build(); V,F,C=cyber.merged()
hd=np.load('head_pts.npy')

HC=dict(fringe=(238,232,240),bob=(226,220,234),lining=(170,160,185))
# old head as triangles from Face_Head
d=np.load('headtri.npz'); HV,HF=d['V'],[list(f) for f in d['F']]
Va=np.vstack([V,HV,h['V']]); Fa=F+[[i+len(V) for i in f] for f in HF]+[[i+len(V)+len(HV) for i in f] for f in h['F']]; Ca=C+[(190,205,240)]*len(HF)+[HC[r] for r in h['reg']]
mode=sys.argv[1] if len(sys.argv)>1 else 'all'
if mode=='all':
    a=[render(Va,Fa,Ca,v,k=.00135,size=(1240 if v in('front','back') else 600,1340),z0=1.78) for v in ('front','left','back','q34')]; cv2.imwrite('/tmp/ca.jpg',np.hstack(a),[1,88])
else:
    a=[render(Va,Fa,Ca,v,k=.0006,size=(760,900),z0=1.76) for v in ('front','left','back','q34')]; cv2.imwrite('/tmp/cah.jpg',np.hstack(a),[1,88])
