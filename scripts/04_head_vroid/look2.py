# polygonal-anime-modeling / scripts/04_head_vroid/look2.py
# Origin: cast (original file cast/look2.py).
# What: Model beside its reference at the same pupil distance.
# Local imports: land (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/cast
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P look2.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""model beside its reference, same pupil distance and eye line"""
import sys,subprocess,os
from PIL import Image
os.environ['CH']=sys.argv[1]; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from cfgs import *
from land import feat; f=feat(n,to_s,X0); H=4*f['ds']*K; ez=to_v((0,0,f['eye']))[2]; v=sys.argv[2] if len(sys.argv)>2 else 'front'
A=[f'{X0:.4f},{ez-.05*H:.4f},{H:.4f}','wide']
subprocess.run(['python3','cel.py',n+'_mix.blend','r_'+n,v,'600']+A,capture_output=True)
if v=='front' and not os.path.exists('k_'+n+'_front.png'): subprocess.run(['python3','cel.py',SRC,'k_'+n,v,'600']+A,capture_output=True)
