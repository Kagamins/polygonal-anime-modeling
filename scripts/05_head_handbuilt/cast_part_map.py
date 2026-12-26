# polygonal-anime-modeling / scripts/05_head_handbuilt/cast_part_map.py
# Origin: cast (original file hb/ids.py).
# What: Part map of a game head by part id and texture.
# Paths to set (relative to the folder you run from): project/game/assets/characters/
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P cast_part_map.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""part map of a game head: front and side, coloured by part number and by texture, with a metre grid"""
import bpy,numpy as np,cv2,sys,colorsys
SRC='project/game/assets/characters/'
def load(n):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=SRC+n+'.glb'); o=max([o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('Icos')],key=lambda o:len(o.data.vertices)); me=o.data
    V=np.array([(o.matrix_world@v.co)[:] for v in me.vertices]); F=[tuple(p.vertices) for p in me.polygons]; pid=np.array([round(me.uv_layers[1].data[p.loop_start].uv.x) for p in me.polygons]) if len(me.uv_layers)>1 else np.zeros(len(F),int); UV=np.array([np.mean([me.uv_layers[0].data[l].uv[:] for l in p.loop_indices],0) for p in me.polygons])
    im=[q.image for m in me.materials for q in m.node_tree.nodes if q.type=='TEX_IMAGE'][0]; a=np.empty(len(im.pixels),np.float32); im.pixels.foreach_get(a); a=a.reshape(im.size[1],im.size[0],-1)[...,:3]
    C=a[np.clip((UV[:,1]%1*im.size[1]).astype(int),0,im.size[1]-1),np.clip((UV[:,0]%1*im.size[0]).astype(int),0,im.size[0]-1)]; b=[q for q in bpy.data.objects if q.type=='ARMATURE'][0]; hz=(b.matrix_world@b.data.bones['head'].head_local)[2] if 'head' in b.data.bones else 1.5
    return o,V,F,pid,UV,C,hz
def pic(V,F,col,ax,c,half,Z=560,lab=None):
    im=np.full((Z,Z,3),245,np.uint8); s=Z/2/half; h=ax=='f'; X=np.stack([(V[:,0]-c[0]) if h else -(V[:,1]-c[1])*-1,V[:,2]-c[2]],1) if h else np.stack([V[:,1]-c[1],V[:,2]-c[2]],1); d=-V[:,1] if h else V[:,0]; P=np.stack([Z/2+X[:,0]*s,Z/2-X[:,1]*s],1)
    ids=[i for i,f in enumerate(F) if abs(V[list(f),2].mean()-c[2])<half*1.2]; own=np.full((Z,Z),-1,np.int32)
    for i in sorted(ids,key=lambda i:d[list(F[i])].mean()):
        q=P[list(F[i])].round().astype(np.int32); p=V[list(F[i])]; n=np.cross(p[1]-p[0],p[2]-p[0]); n/=np.linalg.norm(n)+1e-12; k=(-n[1] if h else n[0]); 
        if k<0: continue
        cv2.fillConvexPoly(im,q,(np.clip(col[i]*(.55+.45*k),0,1)*255).tolist()); cv2.fillConvexPoly(own,q,int(lab[i]) if lab is not None else 0)
    if lab is not None:
        for k in np.unique(own):
            if k<0 or (own==k).sum()<60: continue
            m=(own==k).astype(np.uint8); D=cv2.distanceTransform(m,cv2.DIST_L2,3); y,x=np.unravel_index(D.argmax(),D.shape); cv2.putText(im,str(k),(x-8,y+4),0,.42,(0,0,0),2); cv2.putText(im,str(k),(x-8,y+4),0,.42,(255,255,255),1)
    for g in np.arange(-.3,.31,.05):
        a=int(Z/2+g*s); z0=np.round(c[2]/.05)*.05; b=int(Z/2-(z0+g-c[2])*s)
        if 0<a<Z: cv2.line(im,(a,0),(a,6),(0,0,255),1); cv2.putText(im,f'{(g+(c[0] if h else c[1]))*1000:.0f}',(a-12,18),0,.33,(0,0,200),1)
        if 0<b<Z: cv2.line(im,(0,b),(Z,b),(200,160,160),1); cv2.putText(im,f'{z0+g:.2f}',(1,b-2),0,.35,(200,0,0),1)
    return im
if __name__=='__main__':
    R=[]
    for n in sys.argv[2].split(','):
        o,V,F,pid,UV,C,hz=load(n); c=(.0037,0,hz+.11); pal=np.array([colorsys.hsv_to_rgb((i*.381)%1,.55,.95) for i in range(200)])[:,::-1]; C=C[:,::-1]
        m=V[(V[:,2]>hz+.03)&(abs(V[:,0])<.12)]; c=(0,np.median(m[:,1]),hz+.10); R.append(np.hstack([pic(V,F,C,'f',c,.17),pic(V,F,pal[pid%200],'f',c,.17,lab=pid),pic(V,F,pal[pid%200],'s',c,.17,lab=pid)])); cv2.putText(R[-1],f'{n} hz {hz:.3f}',(40,550),0,.6,(0,0,0),2)
    cv2.imwrite(sys.argv[1],np.vstack(R) if len(R)<3 else np.vstack([np.hstack(R[i:i+2]) if i+1<len(R) else np.hstack([R[i],np.full_like(R[i],255)]) for i in range(0,len(R),2)]))
