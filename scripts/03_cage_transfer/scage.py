# polygonal-anime-modeling / scripts/03_cage_transfer/scage.py
# Origin: Solia/Silver/Cyber Agent (original file ca/scage.py).
# What: Places the Frame cage on the new character: same names and loops, her surfaces and heights -> cage.npz.
# Local imports: bcage, forms, smeasure (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P scage.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""the body cage of the Frame, set on Silver: same named points and loops, her surfaces, her heights"""
import numpy as np,math,pickle,sys,os
import smeasure as sm, bcage as bc
from bcage import *
I=np.interp
import forms; SEATZ=forms.SEATZ; SEATB=forms.SEATB
bc.tab={k:np.array([sm.body(z)[i] for z in bc.Z]) for i,k in enumerate(('xi','xo','yf','yb'))}; bc.tab['yb']-=SEATB*np.exp(-.5*((bc.Z-SEATZ)/.06)**2)
bc.HW=[sm.body(z)[1] for z in bc.TZ0]; bc.YF=[sm.body(z)[2] for z in bc.TZ0]; bc.YB=[sm.body(z)[3]-SEATB*math.exp(-.5*((z-SEATZ)/.06)**2) for z in bc.TZ0]
bc.top=lambda x:sm.arm(x)[1]+sm.arm(x)[3]; bc.bot=lambda x:sm.arm(x)[1]-sm.arm(x)[3]; bc.ym_=lambda x:sm.arm(x)[0]; bc.dep=lambda x:sm.arm(x)[2]
bc.TR=[(lambda c,f=f:float(sm.ZMAP(f(c)))) for f in bc.TR]; bc.LR=[(lambda i,f=f:float(sm.ZMAP(f(i)))) for f in bc.LR]; bc.AR=[(lambda j,f=f:float(sm.XMAP(f(j)))) for f in bc.AR]
bc.BUST=forms.BUST; bc.SEAT=forms.SEAT
if __name__=='__main__':
    B,S,G_,H,X,N,mp=bc.fitted(steps=0,log=False); np.savez('cage.npz',W=B,S=S,G=np.array(G_),H=np.array(H),X=X); pickle.dump((N,mp),open('names.pkl','wb'))
    import collections
    E=collections.Counter(tuple(sorted((a,b))) for f in G_ for a,b in zip(f,f[1:]+f[:1])); print('cage',len(B),'points',len(G_),'quads, open edges',sum(v==1 for v in E.values()),'over 2',sum(v>2 for v in E.values()),'| smooth',len(S),len(H))
    n=len(B); print('fit of the smooth surface to the named points, mm: %.2f'%(1000*np.abs(S[:n]-(X@B)[:n]).max()))
