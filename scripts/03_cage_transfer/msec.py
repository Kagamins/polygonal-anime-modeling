# polygonal-anime-modeling / scripts/03_cage_transfer/msec.py
# Origin: Cyber Agent (original file ca/msec.py).
# What: Cross-sections of the old game model (widths and depths by height) as numbers.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P msec.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""cross-sections of her model in the game, as numbers only: widths and depths by height (torso, legs) and along the arm"""
import numpy as np,json
d=np.load('old.npz'); V,F,fp=d['V'],d['F'],d['fp']; J=json.load(open('bones.json'))
def cut(parts,axis,val):
    T=F[np.isin(fp,parts)]; P=V[T]; s=P[:,:,axis]-val; out=[]
    for i,j in((0,1),(1,2),(2,0)):
        m=(s[:,i]*s[:,j]<0); t=s[m,i]/(s[m,i]-s[m,j]); out.append(P[m,i]+(P[m,j]-P[m,i])*t[:,None])
    return np.concatenate(out) if out else np.zeros((0,3))
TOR=[2,3,11,21]; LEG=[24,25,6,7,2,21,22,23]; ARM=[33,34,12,13,17,18,3]
if __name__=='__main__':
    print('bones',{k:np.round(J[k],3).tolist() for k in('pelvis','thigh_l','calf_l','foot_l','ball_l','spine_03','neck_01','head','upperarm_l','lowerarm_l','hand_l')})
    print(' z     hw     yf_c   yb_c   yf_min(x)      yb_max(x)   | leg xi xo yf yb')
    for z in np.arange(.14,1.50,.02):
        q=cut(TOR,2,z); q=q[np.abs(q[:,0])<.22] if len(q) else q; s='%.2f '%z
        if len(q)>8:
            c=q[np.abs(q[:,0])<.014]; i=q[:,1].argmin(); j=q[:,1].argmax(); s+='%.3f  %+.3f %+.3f  %+.3f(%+.2f)  %+.3f(%+.2f)'%(np.abs(q[:,0]).max(),c[:,1].min() if len(c) else np.nan,c[:,1].max() if len(c) else np.nan,q[i,1],q[i,0],q[j,1],q[j,0])
        else: s+=' '*52
        l=cut(LEG,2,z); l=l[(l[:,0]>0)&(l[:,0]<.26)] if len(l) else l
        if len(l)>8 and z<1.06: s+='   | %.3f %.3f %+.3f %+.3f'%(l[:,0].min(),l[:,0].max(),l[:,1].min(),l[:,1].max())
        print(s)
    print(' x     ztop   zbot   yfront  yback   (left arm)')
    for x in np.arange(.12,.78,.03):
        q=cut(ARM,0,x); q=q[(q[:,2]>1.22)&(q[:,2]<1.50)] if len(q) else q
        if len(q)>6: print('%.2f  %.3f  %.3f  %+.3f  %+.3f'%(x,q[:,2].max(),q[:,2].min(),q[:,1].min(),q[:,1].max()))
