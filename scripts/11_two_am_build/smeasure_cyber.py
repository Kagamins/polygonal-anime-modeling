"""Cyber Agent: the outline tables of Silver's body, warped"""
import numpy as np,warp as w
def body(z):
    zs=float(w.zi(min(max(z,0),1.63)));xi,xo,yf,yb=w.ssm.body(zs);q=w.warp([(xi,yf,zs),(xo,yf,zs),(xo,yb,zs)] if zs<1.27 else [(xi,yf,zs),(min(xo,.087),yf,zs),(min(xo,.087),yb,zs)]);r=q[1,0] if zs<1.27 or xo<.087 else xo*float(w.SX(zs));return np.array((q[0,0],r,q[0,1],q[2,1]))
def arm(x):return np.array((0.,float(w.AZ(x)),.034,.034))
