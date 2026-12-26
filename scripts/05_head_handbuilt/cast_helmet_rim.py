# polygonal-anime-modeling / scripts/05_head_handbuilt/cast_helmet_rim.py
# Origin: cast (original file hb/rim.py).
# What: Cuts a one-piece helmet along a smoothed painted edge and adds a real rim.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P cast_helmet_rim.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""the edge of a one-piece helmet, cut clean: find where the painted skin stops on the old head, smooth that line, cut the mesh along it, throw the inside away, and finish with a rounded band and a skin skirt that tucks under the new face"""
import numpy as np,bmesh,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def cut(me,X0,YC,ZE,U,chin,VF,skin,FB,SK,PATCH):
    im=[q.image for m in me.materials for q in m.node_tree.nodes if q.type=='TEX_IMAGE'][0]; a=np.empty(len(im.pixels),np.float32); im.pixels.foreach_get(a); a=a.reshape(im.size[1],im.size[0],-1)[...,:3]; w,h=im.size
    sk=lambda c:c[0]>.40 and .42<c[2]/c[0]<.88 and c[0]>c[1]*1.08
    bm=bmesh.new(); bm.from_mesh(me); uv=bm.loops.layers.uv[0]; C=np.array((X0,YC+60*U,ZE-10*U)); bm.faces.ensure_lookup_table()
    near=[f.index for f in bm.faces if (np.array(f.calc_center_median())-C)[2]>(chin-90)*U and np.linalg.norm(np.array(f.calc_center_median())-C)<520*U]
    vs=[v.co[:] for v in bm.verts]; T=BVHTree.FromPolygons(vs,[[v.index for v in bm.faces[i].verts] for i in near])
    dr=lambda ph,al:np.array((math.sin(al)*math.sin(ph),-math.cos(al),math.sin(al)*math.cos(ph)))       # ph: clock angle (0 up), al: angle away from straight ahead
    def hit(ph,al):
        d=dr(ph,al); loc,n,i,_=T.ray_cast(Vector(C+d*600*U),Vector(-d)); return (np.array(loc),np.array(n),near[i]) if loc is not None else None
    def col(q):
        f=bm.faces[q[2]]; P=[np.array(v.co[:]) for v in f.verts]; W=[l[uv].uv[:] for l in f.loops]; A=np.array([P[0]-P[2],P[1]-P[2]]).T if len(P)>2 else None; s,*_=np.linalg.lstsq(A,q[0]-P[2],rcond=None); u=np.array(W[0])*s[0]+np.array(W[1])*s[1]+np.array(W[2])*(1-s.sum()); return a[int((u[1]%1)*h)%h,int((u[0]%1)*w)%w]
    K_=np.array([(14,50.5),(28,51.5),(40,57.5),(52,63.5),(60,65.5),(68,64.5),(76,61.5),(84,58.5),(92,56.5),(100,52.5),(106,47.5),(111,41.5),(116,38),(122,37),(128,39),(134,42.5),(142,47),(152,50),(170,50)])      # read off the painted edge (clock angle from the crown, angle from straight ahead), both sides averaged
    ph=np.radians(np.arange(14,171,2.)); e=np.interp(ph,np.radians(K_[:,0]),K_[:,1]); g=np.exp(-.5*(np.arange(-4,5)/1.6)**2); g/=g.sum(); e=np.convolve(np.pad(e,4,mode='edge'),g,'valid')
    def F(p):      # >0 outside the rim (helmet), <0 inside (skin)
        d=np.array(p)-C; r=np.linalg.norm(d)+1e-9; al=math.degrees(math.acos(np.clip(-d[1]/r,-1,1))); q=abs(math.atan2(d[0],d[2])); return al-float(np.interp(q,ph,e))-1.6,q,r
    reg=lambda p:(lambda s,q,r:ph[0]-.05<q and r<330*U and (p[2]-ZE)/U>chin-60)(*F(p))
    faces=[f for f in bm.faces if all(reg(v.co) for v in f.verts) and f.calc_center_median().y<YC+120*U]; ed={x for f in faces for x in f.edges}; pct={}
    for x in ed:
        p0,p1=x.verts; s0,s1=F(p0.co)[0],F(p1.co)[0]
        if s0*s1<0 and min(abs(s0),abs(s1))>.35: pct[x]=abs(s0)/(abs(s0)+abs(s1))
    r=bmesh.ops.bisect_edges(bm,edges=list(pct),cuts=1,edge_percents=pct); nv={x for x in r['geom_split'] if isinstance(x,bmesh.types.BMVert)}
    nv|={v for x in ed if x.is_valid for v in x.verts if abs(F(v.co)[0])<=.6}
    for f in list({f for v in nv for f in v.link_faces}):
        q=[v for v in f.verts if v in nv]
        if len(q)==2 and bm.edges.get(q) is None: bmesh.utils.face_split(f,q[0],q[1])
    for px_ in (1,-1):      # and straight down both sides of the crest
        G=[f for f in bm.faces if f.calc_center_median().y<YC+20*U and 45*U<f.calc_center_median().z-ZE<190*U and abs(f.calc_center_median().x-X0)<130*U]
        bmesh.ops.bisect_plane(bm,geom=G+list({e_ for f in G for e_ in f.edges})+list({v for f in G for v in f.verts}),plane_co=(X0+px_*52*U,0,ZE+73*U),plane_no=Vector((px_,0,-.235)).normalized())
    K=[]; ch=chin
    for f in bm.faces:
        c=f.calc_center_median(); x,z=(c.x-X0)/U,(c.z-ZE)/U
        if not (chin-60<z<200 and abs(x)<230 and c.y<YC+120*U): continue
        s,q,r=F(c)
        if abs(x)<86 and z<chin+42 and c.y<YC+30*U: K.append(f)
        elif q>ph[0]-.02 and s<0 and (abs(x)>52+.235*(z-73) or z<50): K.append(f)
    print('inside the rim',len(K),'cut edges',len(pct)); 
    # the band and the skirt, from the old surface before anything is thrown away
    P=[]; col_=(.54,.54,.545)
    for sd in (1,-1):
        rows=[]
        R0=np.median([np.linalg.norm(hit(sd*math.radians(q),math.radians(52 if q<32 else 55)+.02)[0]-C) for q in (26,28,30,32)])
        for pd in list(range(0,24,4))+list(range(24,143,4)):
            p=math.radians(pd); al=float(np.interp(p,ph,e)); r=hit(sd*p,math.radians(al+1.2))
            if pd<24: d=dr(sd*p,math.radians(al)); r=(C+d*R0,d,0)      # under the crest: carried on from the open part
            if r is None: continue
            n=r[0]-C; n/=np.linalg.norm(n); n=r[1]*.5+n*.5 if r[1].dot(n)>0 else n; n/=np.linalg.norm(n); t=(dr(sd*p,math.radians(al-3))-dr(sd*p,math.radians(al+3))); t-=n*t.dot(n); t/=np.linalg.norm(t); rows.append([r[0],n,t])
        Q=np.array([x[0] for x in rows]); 
        for _ in range(3): Q[1:-1]=Q[1:-1]*.5+(Q[:-2]+Q[2:])*.25
        S=[]
        for q,(_,n,t) in zip(Q,rows):
            l,fn,_,dd=FB.find_nearest(Vector(q-(X0,0,0)+t*6*U)); l=np.array(l)-np.array(fn)*.004
            q=q-np.array((X0,0,0)); S.append([q-t*10*U-n*1.5*U,q-t*8*U+n*5*U,q+t*2*U+n*5.5*U,q+t*4.5*U+n*1*U,q+t*4*U-n*4*U,l])
        for i in range(len(S)-1):
            for j in range(5):
                if j==4 and i*4>126: continue
                f=[S[i][j],S[i+1][j],S[i+1][j+1],S[i][j+1]]; f=f if sd>0 else f[::-1]; PATCH.append((f,SK if j==4 else col_) )
    W=[]; fy=lambda x,z:min((q.y for dx in (.9,-.7,2.3) for q in [T.ray_cast(Vector((X0+(x+dx)*U,-3,ZE+(z+dx*.3)*U)),Vector((0,1,0)))[0]] if q is not None),default=9.)      # the crest's own sides, down to the forehead
    bot=next(z for z in np.arange(60,110,1.) if fy(0,z)<fy(0,120)+14*U); Z=list(np.arange(bot+1,214,9.)); hw=[next((x for x in np.arange(95,20,-1.) if fy(x,z)<fy(0,z)+26*U),40.) for z in Z]; print(np.round(hw),[round(fy(0,z)/U) for z in Z]); hw=np.polyval(np.polyfit(Z,hw,1),Z); print('crest from',bot,'half width',np.round(hw[[0,-1]]))
    L=[(-x+1.5,z) for x,z in zip(hw,Z)][::-1]+[(x,bot+.8) for x in np.linspace(-hw[0]+1.5,hw[0]-1.5,9)[1:-1]]+[(x-1.5,z) for x,z in zip(hw,Z)]
    for x,z in L: y=min(fy(x*.93,z+1.5),fy(0,z+2)+26*U); W.append([np.array((x*U,y+2.5*U,ZE+z*U)),np.array((x*U,y+115*U,ZE+z*U))])
    for i in range(len(W)-1): PATCH.append(([W[i][0],W[i][1],W[i+1][1],W[i+1][0]],(.47,.47,.475)))
    bmesh.ops.delete(bm,geom=K,context='FACES'); bm.to_mesh(me); bm.free(); me.update()
