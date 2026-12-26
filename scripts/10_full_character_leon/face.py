# polygonal-anime-modeling / scripts/10_full_character_leon/face.py
# Origin: Leon C-E, 22-23 Dec 2026. Face of version E: eye corners, slimmer lashes, relaxed jaw corner in all expressions, then shading directions with a nose wedge, lip shade and jaw edge. The tables YJ/ZJ, EYE and the wedge numbers are Leon's: measure them again for another head.
# Paths under work/leon are from the build machine: change them.
"""Leon E face: same mesh, same 27 expressions. 1 eyes a little wider, lashes slimmer; 2 jaw corner and neck relaxed; 3 shading normals from a simple form with a front, a side and an underside.
Nothing is painted on the skin: the wedge beside the nose and the shade under the lip are directions of the surface, so they follow the light."""
import bpy,math,numpy as np
from scipy.spatial import cKDTree
ss=lambda a,b,v:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(v,float)-a)/(b-a),0,1))
def co(o):v=np.zeros(len(o.data.vertices)*3);o.data.vertices.foreach_get('co',v);return v.reshape(-1,3)
def move(o,d):                                              # the same shift in the rest shape and in every expression
    K=o.data.shape_keys
    for k in (K.key_blocks if K else []):
        q=np.zeros(d.size);k.data.foreach_get('co',q);k.data.foreach_set('co',(q.reshape(-1,3)+d).ravel())
    o.data.vertices.foreach_set('co',(co(o)+d).ravel());o.data.update()
def ears(old,new):                                          # which points of the head belong to the ear made for version C
    n0=len(bpy.data.actions)
    with bpy.data.libraries.load(old,link=False) as (a,b):b.meshes=[m for m in a.meshes if m.lower().startswith('head')]      # the mesh alone, so no second skeleton or clips come along
    P=[]
    for m in b.meshes:v=np.zeros(len(m.vertices)*3);m.vertices.foreach_get('co',v);P.append(v.reshape(-1,3));k=m.shape_keys;bpy.data.meshes.remove(m)
    assert len(bpy.data.actions)==n0;d,_=cKDTree(np.concatenate(P)).query(co(new));return d>1e-5
EYE=(.0452,1.6630)                                          # middle of the iris
def widen(V):                                               # eye corners 1.5 mm further apart, iris left alone
    s=np.sign(V[:,0]);x=np.abs(V[:,0])-EYE[0];z=V[:,2]-EYE[1];w=np.exp(-(z/.0125)**4)*(V[:,1]<-.085)
    out=ss(.0105,.0195,x)*(1-ss(.024,.040,x));inn=ss(.0105,.0195,-x)*(1-ss(.021,.031,-x));d=np.zeros_like(V);dx=(.0021*out-.0009*inn)*w
    d[:,0]=s*dx;d[:,1]=np.where(out>0,dx*1.05,0);return d
def slim(L,off):                                            # lashes: three rows of twenty along the lid, then the piece at the outer corner
    V=L-off;d=np.zeros_like(V);T=cKDTree(V);used=set()
    for sg in (1,-1):
        side=[i for i in range(len(V)) if V[i,0]*sg>0];b=side[0];o,m,n=[np.arange(b+20*r,b+20*r+20) for r in range(3)]
        assert np.all(V[np.r_[o,m,n],0]*sg>0) and abs(V[o[10],2]-V[n[10],2])>.003
        t=np.linspace(0,1,20);k=np.interp(t,[0,.12,.45,.75,.90,1],[.50,.44,.27,.13,.04,0]);d[o]=(V[n]-V[o])*k[:,None];d[m]=(V[n]-V[m])*(k*.9)[:,None]
        for r,q in ((o,1.),(m,1.),(n,1.)):d[r[-1]]+=[sg*.0020,.0016,.0030];d[r[-2]]+=[sg*.0010,.0008,.0016]
        a=np.arange(b+60,b+66);c=np.arange(b+66,b+72);k=np.array([.25,.46,.56,.56,.5,0.]);d[c]=(V[a]-V[c])*k[:,None]
    return d
YJ=[-.150,-.130,-.110,-.100,-.090,-.080,-.070,-.060,-.050,-.042,-.036,-.030];ZJ=[1.5425,1.5450,1.5490,1.5540,1.5615,1.5670,1.5740,1.5815,1.5920,1.6040,1.6160,1.6280]
jaw=lambda y:np.interp(y,YJ,ZJ)
def relax(o,off,ear,its=28,most=.007):
    V=co(o)-off;me=o.data;fm=[i for i,m in enumerate(me.materials) if 'face' in m.name][0];skin=np.zeros(len(V),bool)
    for p in me.polygons:
        if p.material_index==fm:skin[list(p.vertices)]=True
    E=np.array([e.vertices[:] for e in me.edges]);cnt={}
    x=np.abs(V[:,0]);w=ss(-.098,-.070,V[:,1])*(1-ss(1.606,1.622,V[:,2]))*ss(1.500,1.516,V[:,2])*ss(.012,.030,x)*skin*(~ear)
    near=np.abs(V[:,2]-jaw(V[:,1]))<.004;w=np.where(near&(V[:,1]<-.055),w*.35,w);P=V.copy();n=np.bincount(E.ravel(),minlength=len(V)).astype(float)
    for _ in range(its):
        S=np.zeros_like(P);np.add.at(S,E[:,0],P[E[:,1]]);np.add.at(S,E[:,1],P[E[:,0]]);P+=(S/np.maximum(n,1)[:,None]-P)*(.5*w)[:,None]
    d=P-V;m=np.linalg.norm(d,axis=1,keepdims=True);d*=np.minimum(1,most/np.maximum(m,1e-9))      # no point goes further than 7 mm
    return d,skin
def shade(o,off,ear,skin):
    me=o.data;V=co(o)-off;x,y,z=V.T;s=np.where(x>=0,1.,-1.);ax=np.abs(x)
    old=np.zeros(len(me.loops)*3,np.float32);me.corner_normals.foreach_get('vector',old);old=old.reshape(-1,3).astype(float);lv=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',lv)
    # front and side planes that meet at a definite edge
    az=np.degrees(np.arctan2(ax,-(y+.028)));psi=np.radians(np.interp(az,[0,25,40,50,58,66,80,95,180],[0,6,14,25,42,60,80,95,180]))
    nz_=np.interp(z,[1.545,1.565,1.60,1.66,1.70,1.76],[-.10,-.08,-.02,.04,.16,.55]);c=np.sqrt(1-nz_**2);F=np.stack([s*np.sin(psi)*c,-np.cos(psi)*c,nz_],1)
    # everything below turns the direction by an angle that grows evenly with the distance from a drawn line, so the shade's edge runs straight along that line and not along the mesh
    down=lambda be:F*np.array([1,1,0])/np.sqrt(1-nz_**2)[:,None]*np.cos(be)[:,None]+np.stack([0*z,0*z,-np.sin(be)],1)
    base=np.arcsin(-nz_);T=F.copy()
    # underside of the jaw and the neck: turned down, one clean edge on the jaw line
    sd=(z-jaw(y))*np.interp(y,[-.12,-.06,-.036],[1,.85,.62]);sd=np.where(y>-.034,-.02,sd);sd=np.where((y>-.034)&(z>1.632),.02,sd)
    be=np.radians(np.clip(53.5-sd/.0075*46,-90,80));be=np.maximum(be,base);T=down(be)
    # wedge beside the nose: ridge line, slanted outer line, level bottom line
    zt,zb=1.6400,1.6065;p0,p1=np.array([.0006,zt]),np.array([.0112,zb]);e=(p1-p0)/np.linalg.norm(p1-p0);dl=(ax-p0[0])*e[1]-(z-p0[1])*e[0]
    dn=np.minimum(dl,z-zb);on=(y<-.128)&(ax>.0009)&(dn>-.0045)&(z<zt+.004)
    al=np.radians(np.clip(66+dn/.0040*44,0,108));T[on]=np.stack([s*np.sin(al),-np.cos(al),np.full(len(z),-.10)],1)[on]
    # small shade under the lower lip: level on top, round below
    zl=1.5795;el=.0100*(1-np.sqrt((ax/.0100)**2+(np.minimum(z-zl,0)/.0066)**2))*.8;dn2=np.minimum(el,zl-z);on2=(y<-.112)&(dn2>-.0035)
    bl=np.radians(np.clip(53.5+dn2/.0030*36,4,92));T[on2]=down(np.maximum(bl,base))[on2];nose,lip=on&(dn>0),on2&(dn2>0)
    T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-12
    N=old.copy();g=skin[lv]&~ear[lv]
    # keep the lips' own inside and the lid edges (eye material keeps its normals)
    fm=[i for i,m in enumerate(me.materials) if 'face' in m.name][0];mi=np.zeros(len(me.polygons),int);me.polygons.foreach_get('material_index',mi);lt=np.zeros(len(me.polygons),int);me.polygons.foreach_get('loop_total',lt);g&=np.repeat(mi==fm,lt)
    N[g]=T[lv[g]]
    # the ear's front edge takes the cheek's direction, fading over 6 mm
    te=np.where(skin&~ear&(ax>.05))[0];d,i=cKDTree(V[te]).query(V);q=skin[lv]&ear[lv];a=(1-ss(.0005,.006,d[lv]))[:,None];N=np.where(q[:,None],N*(1-a)+T[te[i[lv]]]*a,N);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
    me.normals_split_custom_set([tuple(v) for v in N]);print('nose points',int(nose.sum()),'lip points',int(lip.sum()))
def run(head,lash,brow,off,ear):
    move(head,widen(co(head)-off));move(lash,widen(co(lash)-off));move(lash,slim(co(lash),off))
    d,skin=relax(head,off,ear);move(head,d);m=np.linalg.norm(d,axis=1);i=int(m.argmax());print('jaw relax: largest shift mm %.1f'%(1000*m[i]),'at',(co(head)[i]-d[i]).round(3),'over 4 mm:',int((m>.004).sum()),'in front of y -.05:',int(((m>.004)&(co(head)[:,1]<-.05)).sum()));shade(head,off,ear,skin)
