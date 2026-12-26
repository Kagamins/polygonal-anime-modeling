"""face_uv.py: writes the face shadow data into a .glb. python face_uv.py in.glb out.glb
On '01 Skull' only: TEXCOORD_1 = place on the shadow map (facemap.py). Nose, eyes, mouth, brows and chin of every face lie on the same spots, so one map fits all.
The head's rotation comes from face_head.gd. Do not store it in TANGENT: Godot 4.7.2's Compatibility renderer hands a wrong tangent to skinned meshes."""
import sys,json,struct,re,numpy as np
from headlib import *;from facemap import U,V as VM
from scipy.interpolate import PchipInterpolator
def eye_corner(P,F,x0,eye,pup):
    k,i,inv=np.unique(np.round(P/1e-5).astype(np.int64),axis=0,return_index=True,return_inverse=True);f=inv.ravel()[F];e=np.sort(np.r_[f[:,:2],f[:,1:],f[:,[2,0]]],1);ue,c=np.unique(e,axis=0,return_counts=True);b=np.unique(ue[c==1]);p=P[i][b];x=np.abs(p[:,0]-x0)
    q=(np.abs(p[:,1]-eye)<.030)&(np.abs(x-pup)<.8*pup)&(p[:,2]>P[:,2].max()-.085);return np.percentile(x[q],97) if q.sum()>8 else 1.5*pup
def run(src,dst,skull='01 Skull'):
    G=Glb(src);j=G.j;names=[n.get('name','') for n in j['nodes'] if 'mesh' in n];nd=[n for n in j['nodes'] if n.get('name')==skull][0];pr=j['meshes'][nd['mesh']]['primitives'][0];at=pr['attributes']
    P=G.acc(at['POSITION']).astype(float);N=G.acc(at['NORMAL']).astype(float);N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);F=G.acc(pr['indices']).reshape(-1,3).astype(int)
    gaze=[n for n in names if 'gaze' in n.lower()][0];E,_=G.part(gaze);M,_=G.part('01 Mouth line');x0=(E[:,0].min()+E[:,0].max())/2;pup=(np.abs(E[:,0]-x0).min()+np.abs(E[:,0]-x0).max())/2;eye=(E[:,1].min()+E[:,1].max())/2;mouth=np.median(M[:,1])
    mid=np.abs(P[:,0]-x0)<.006;lo=mid&(P[:,2]>E[:,2].min()-.03);nz=lo&(P[:,1]>mouth+.006)&(P[:,1]<eye);tip=P[nz][np.argmax(P[nz][:,2])];chin=P[lo&(P[:,1]<mouth)][:,1].min();e=eye-chin
    brow=[n for n in names if 'brow' in n.lower()][0];B,_=G.part(brow);by=np.median(B[:,1]);L,_=G.part('01 Lashes');cor=eye_corner(P,F,x0,eye,pup)
    zc=tip[2]-.92*e;q=P-[x0,0,zc];ph=np.degrees(np.arctan2(q[:,0],q[:,2]))
    phi=lambda x,z:np.degrees(np.arctan2(x,z-zc))
    front=lambda x,y:np.median(P[(np.abs(np.abs(P[:,0]-x0)-x)<.008)&(np.abs(P[:,1]-y)<.018)&(N[:,2]>.1)][:,2]);pe=phi(pup,front(pup,eye-.012));pc=phi(cor,front(cor,eye-.008))
    f=PchipInterpolator([0,pe,pc,90,180],[0,U['pupil'],U['corner'],U['side'],1.]);u=np.sign(ph)*f(np.abs(ph))
    crown=chin+2.05*e;g=PchipInterpolator([chin-.6*e,chin,mouth,tip[1],eye,by,crown,crown+.5*e],[.0,VM['chin'],VM['mouth'],VM['nose'],VM['eye'],VM['brow'],VM['crown'],1.]);v=g(np.clip(P[:,1],chin-.6*e,crown+.5*e))
    # always dark: the underside of the jaw. Ears: 2AM keeps them in shade too
    h=(P[:,1]-chin)/e;r=np.hypot(q[:,0],q[:,2])/e;dark=np.zeros(len(P));dark[(N[:,1]<-.62)&(h<.42)&(r<.62)&(np.abs(ph)>14)|(h<-.04)]=1
    ear=np.zeros(len(P),bool)
    v=np.where(dark>0,0.,v)     # the bottom strip of the map is never lit
    add={'TEXCOORD_1':np.c_[u*.5+.5,1-v]}     # glTF v runs down
    buf=bytearray(G.b[:j['buffers'][0]['byteLength']])
    for k,d in add.items():
        while len(buf)%4:buf.append(0)
        d=d.astype(np.float32);j['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=d.nbytes));buf+=d.tobytes();j['accessors'].append(dict(bufferView=len(j['bufferViews'])-1,componentType=5126,count=len(d),type='VEC%d'%d.shape[1]));at[k]=len(j['accessors'])-1
    while len(buf)%4:buf.append(0)
    j['buffers'][0]['byteLength']=len(buf);js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
    open(dst,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(buf))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(buf),0x004E4942)+bytes(buf))
    print(dst,'E %.1f mm nose %.2f mouth %.2f brow %.2f pupil %.0f deg corner %.0f deg dark %d of %d'%(e*1000,(tip[1]-chin)/e,(mouth-chin)/e,(by-chin)/e,pe,pc,dark.sum(),len(P)))
if __name__=='__main__':run(*sys.argv[1:])
