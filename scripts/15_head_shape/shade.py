# clay picture of a bare head from any angle
def shade(V,F,yaw,mm=.0005,c=(0,0),half=.15,part=None):
    a=np.radians(yaw);ax=[[np.cos(a),0,-np.sin(a)],[0,1,0],[np.sin(a),0,np.cos(a)]]
    ce=np.array([ (np.array(ax)@c)[0],c[1]]);D,I=raster(V,F,ax,ce-half,ce+half,mm)
    Z=cv2.bilateralFilter(np.nan_to_num(D,nan=-1).astype(np.float32),5,.004,2);gy,gx=np.gradient(Z,mm);N=np.dstack([-gx,-gy,np.ones_like(gx)]);N/=np.linalg.norm(N,axis=2,keepdims=True)
    L=np.array([-.45,.65,.6]);L/=np.linalg.norm(L);s=np.clip(N@L,0,1);im=np.dstack([120+110*s,135+110*s,150+105*s]).clip(0,255);im[np.isnan(D)]=(250,247,245);return im[::-1].astype(np.uint8),D,I
