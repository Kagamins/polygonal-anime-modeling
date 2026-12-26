"""Silver's finished body cage carried to Cyber Agent: heights by landmarks, widths and depths by her drawing (3.26 mm a pixel) and joints. Blender axes"""
import numpy as np,sys,importlib.util
sp=importlib.util.spec_from_file_location('ssm','work/s5/smeasure.py');ssm=importlib.util.module_from_spec(sp);sp.loader.exec_module(ssm)
from scipy.interpolate import PchipInterpolator as Pc
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
ZS=[0,.175,.601,.80,.95,1.0,1.05,1.12,1.19,1.262,1.33,1.391,1.425,1.468,1.56];ZC=[0,.172,.600,.812,.972,1.032,1.082,1.150,1.222,1.318,1.386,1.470,1.508,1.548,1.640]
zf=Pc(ZS,ZC);zi=Pc(ZC,ZS)
SX=Pc([0,.90,1.0,1.10,1.19,1.26,1.33,1.40,1.45,1.6],[.93,.93,.95,1.0,1.10,1.0,.96,1.08,1.05,1.0])            # width of the trunk
DY=Pc([0,.10,.16,.60,.80,1.0,1.2,1.30,1.391,1.44,1.5,1.6],[.012,.011,.011,.038,.046,.048,.058,.058,.040,.020,.016,.016])
LX0=Pc([0,.17,.60,.85,.95],[.096,.096,.096,.098,.0975]);LX1=Pc([0,.17,.60,.85,.95],[.116,.112,.104,.094,.0915]);LS=Pc([0,.2,.6,.8,.95],[1.,.96,.94,.92,.93])
XS=[.08,.123,.362,.592,.68];XC=[.105,.164,.376,.617,.705];AZ=lambda x:np.interp(x,[.10,.164,.376,.617,.70],[1.486,1.476,1.453,1.438,1.438])
def warp(P):
    P=np.asarray(P,float);sg=np.where(P[:,0]<0,-1.,1.);x,y,z=np.abs(P[:,0]),P[:,1],P[:,2]
    zc=zf(np.clip(z,0,1.6));yt=y+DY(np.clip(z,0,1.6));xt=x*SX(np.clip(z,0,1.6));zl=np.clip(z,0,.95);k=1-ss(.90,.985,z)
    xl=np.maximum(LX1(zl)+(x-LX0(zl))*LS(zl),0);xl=np.where(x<.02,xl*ss(0,.012,x)+x*(1-ss(0,.012,x)),xl);xt=xt*(1-k)+xl*k
    T=np.c_[xt,yt,zc];xa=np.interp(x,XS,XC);xa=np.where(x>XS[-1],x+XC[-1]-XS[-1],xa);am=np.array([ssm.arm(v) for v in x]);A=np.c_[xa,(y-am[:,0])*1.04,AZ(xa)+(z-am[:,1])*1.04]
    t=(ss(.088,.150,x)*(z>1.27))[:,None];q=T*(1-t)+A*t;q[:,0]*=sg;return q
if __name__=='__main__':
    d=np.load('work/s5/cage.npz');S=warp(d['S']);F=warp(np.load('work/s5/flat.npz')['S']);np.savez('cage.npz',S=S,H=d['H']);np.savez('flat.npz',S=F)
    import shutil;[shutil.copy('work/s5/'+f,f) for f in('skin.npz','clips.npz')]
    print('height',S[:,2].min(),S[:,2].max(),'x',S[:,0].max());
    for z in(.4,.6,.85,1.0,1.1,1.22,1.32,1.386,1.45):
        m=np.abs(F[:,2]-z)<.012;m&=np.abs(F[:,0])<.21;print(z,'x',np.abs(F[m,0]).max().round(3),'y',F[m,1].min().round(3),F[m,1].max().round(3),'with forms',S[m,1].min().round(3),S[m,1].max().round(3))
