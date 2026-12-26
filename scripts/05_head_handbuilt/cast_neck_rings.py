# polygonal-anime-modeling / scripts/05_head_handbuilt/cast_neck_rings.py
# Origin: cast (original file hb/cfgsneck.py).
# What: Neck ring of each body.
# Paths to set (relative to the folder you run from): work/cast/cfgs.py, work/hb/m_
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P cast_neck_rings.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""neck ring of each body: half width, centre y, half depth, height of its lower end (metres)"""
import re
src=open('work/cast/cfgs.py').read(); T={m.group(1):eval(m.group(2)) for m in re.finditer(r"'(\w+)':dict\(.*?neck=(\([^)]*\))",src)}
T.update(crowd_scientist=(.034,-.030,.036,1.395))
def neck(n):
    import numpy as np,os; p=f'work/hb/m_{n}.npz'; m=np.load(p) if os.path.exists(p) else {}
    if n in T or 'nb' not in m: return T.get(n,(.045,0,.045,1.4))
    b=m['nb']; return (.050,float(b[1]),.050,float(b[2])-.02)

E_={m.group(1):m.group(2)=='True' for m in re.finditer(r"'(\w+)':dict\(.*?ears=(True|False)",src)}
def ears(n,new): return E_.get(n,False)
COL={m.group(1):m.group(2) for m in re.finditer(r"'(\w+)':dict\(.*?cols=\[('\w+'(?:,'\w+')*)\]",src)}
SUIT={m.group(1):eval(m.group(2)) for m in re.finditer(r"'(\w+)':dict\(.*?suit=(\([^)]*\))",src)}
BROW={m.group(1):eval(m.group(2)) for m in re.finditer(r"'(\w+)':dict\(.*?brow=(\([^)]*\))",src)}
FID={m.group(1):int(m.group(2)) for m in re.finditer(r"'(\w+)':dict\(.*?fid=(\d+)",src)}
