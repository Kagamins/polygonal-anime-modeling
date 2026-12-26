# measures the forehead at the temples
"""forehead_check.py: does the forehead hang over the outer eye?
Bare skin of the face only (hair off), front = +z, up = +y (glTF). E = chin to the middle of the iris; heights are in E above the chin.
  round = how far the skin has fallen back from the centre line at 0.6 E to the side, at height 1.35 E.   healthy .15-.30, flat slab under .10
  step  = largest forward jump of the skin within 0.15 E of height, 0.45-0.65 E to the side, heights 1.05-1.55 E.   healthy under .05
usage: python forehead_check.py body.glb "01 Skull" "01 Gaze" """
import sys,numpy as np
from headlib import raster,Glb
MM=.0005
def frame(S,F,E):
    x0=(E[:,0].min()+E[:,0].max())/2;ey=(E[:,1].min()+E[:,1].max())/2;f=S[:,2]>E[:,2].max()-.05;lo=np.array([x0-.12,S[:,1].min()-.005]);D,_=raster(S,F,[[1,0,0],[0,1,0],[0,0,1]],lo,lo+[.24,.29],MM)
    c=D[:,240];ys=lo[1]+np.arange(len(D))*MM;chin=ys[np.where(np.isfinite(c)&(c>E[:,2].max()-.05))[0][0]];return dict(x0=x0,chin=chin,e=ey-chin,D=D,ylo=lo[1])
def depth(fr,x,h):
    """mean of both sides, x and h in E"""
    i=np.clip(np.round((fr['chin']+np.asarray(h)*fr['e']-fr['ylo'])/MM).astype(int),0,len(fr['D'])-1);return np.nanmean([fr['D'][i,int(round((s*x*fr['e']+.12)/MM))] for s in(-1,1)],axis=0)
def measure(S,F,E):
    fr=frame(S,F,E);e=fr['e'];h=np.arange(1.05,1.56,.01);best=(-9,0,0)
    for x in np.arange(.45,.66,.05):
        d=depth(fr,x,h);d=np.where(d<depth(fr,0,h)-.7*e,np.nan,d);  # (rays through an eye hole do not count)
        j=(d[15:]-d[:-15])/e
        if np.isfinite(j).any():
            k=np.nanargmax(j);best=max(best,(j[k],x,h[k]))
    return dict(E_mm=e*1000,round=float((depth(fr,0,1.35)-depth(fr,.6,1.35))/e),step=float(best[0]),at=(round(best[1],2),round(best[2],2))),fr
if __name__=='__main__':
    G=Glb(sys.argv[1]);S,F=G.part(sys.argv[2]);E,_=G.part(sys.argv[3]);r,_=measure(S,F,E);print(r,'-> forehead slab' if r['round']<.10 or r['step']>.08 else '-> look at it' if r['round']<.15 or r['step']>.05 else '-> ok')
