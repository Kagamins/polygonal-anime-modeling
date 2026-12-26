# polygonal-anime-modeling / scripts/05_head_handbuilt/cast_details_build.py
# Origin: cast (original file hb/details.py).
# What: Builds details and see-through lenses; every point hangs on a face triangle so it follows all expressions.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P cast_details_build.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""builds marks.py and gear.py on the finished head; every point hangs on a face of the mesh, so it follows all expressions"""
import bpy,numpy as np,cv2,math
from mathutils import Vector; from cast_details_spec import D,MONO; from cast_lens_spec import G as GEAR
from scipy.interpolate import PchipInterpolator as I
def add(g):
    CH,V,FA,BV,HB,U,ZE,X0,nk,es,sh,NM,piece0,H,EXTRA,arm,YC=[g[k] for k in 'CH V FA BV HB U ZE X0 nk es sh NM piece H EXTRA arm YC'.split()]; skin=g['skin']; pal=[]
    d=D.get(CH,{}); lens=GEAR.get(CH,{}).get('lens'); gl=dict(GEAR.get(CH,{})); mono=CH in ('cast_astral','npc_oracle')
    def cell(c):
        c=tuple(np.clip(c,0,1)); 
        if c not in pal: pal.append(c)
        return pal.index(c)
    def hang(x,z,lift,face=True,pad=None):      # point on the face (or on the helmet in front of it) -> its place in every expression
        dn=Vector((0,1,0))
        for _t in range(40):      # past the edge of the face: slide in until it lies on it
            o=Vector((x*U,-3,ZE+z*U)); h,n,i,_=BV[0].ray_cast(o,dn)
            if not face or (h is not None and h.y<YC-.012*es and abs(n[1])>.12): break
            x*=.98
        hb=HB.ray_cast(o+Vector(sh),dn) if HB else (None,)*4
        if h is None and hb[0] is None:
            q=BV[0].find_nearest(Vector((x*U,V[0][:,1].min()+.04,ZE+z*U))); h,n,i=q[0],q[1],q[2]
        if hb[0] is not None and (h is None or (not face and hb[0].y<h.y)): p=np.array(hb[0])-sh; m=np.array(hb[1]); m=m if m[1]<0 else -m; m=m*.5+np.array((0,-.5,0)); return np.repeat((p+m/np.linalg.norm(m)*lift*U)[None],nk,0)
        f=skin[i]; P=V[0][f]; best=None
        for t in ((0,1,2),(0,2,3)) if len(f)==4 else ((0,1,2),):
            a,b,c=P[list(t)]; A=np.stack([a,b,c],1); A2=np.vstack([A,np.ones(3)*1.]); w=np.linalg.lstsq(A2,np.r_[np.array(h),1.],rcond=None)[0]; s=-min(w.min(),0)
            if best is None or s<best[0]: best=(s,t,w)
        _,t,w=best; ix=[f[j] for j in t]; n=np.array(n); n=n if n[1]<0 else -n; n=n*.6+np.array((0,-.4,0)); n/=np.linalg.norm(n); return (V[:,ix]*w[None,:,None]).sum(1)+n*lift*U
    class Part:
        def __init__(s): s.P=[];s.F=[];s.C=[]
        def pt(s,x): s.P.append(x); return len(s.P)-1
        def fc(s,f,c): s.F.append(list(f)); s.C.append(c)
        def make(s,nm,mt):
            if not s.F: return
            K=np.array(s.P).transpose(1,0,2); o=piece0(nm,K,s.F,[mt]); uu=o.data.uv_layers[0].data; n=8
            for p,c in zip(o.data.polygons,s.C):
                for l in p.loop_indices: uu[l].uv=((c%n+.5)/n,1-(c//n+.5)/n)
            if g['U2']: pass
            EXTRA.append(nm); return o
    M_,R_=Part(),Part()
    if g.get('PATCH'):
        ks=cell(g['SK']); seen={}
        for f in g['PATCH']:
            ks=cell(g['SK']); ix=[]
            if len(f)==2: ks=cell(f[1]); f=f[0]
            for p in f:
                k=tuple(np.round(p,5)); 
                if k not in seen: seen[k]=M_.pt(np.repeat(np.array(p)[None],nk,0))
                ix.append(seen[k])
            M_.fc(ix,ks)
    crv=lambda L,n:(lambda a:(lambda t:np.stack([I(t,a[:,i])(np.linspace(0,t[-1],n)) for i in range(a.shape[1])],1))(np.r_[0,np.cumsum(np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1))]+np.arange(len(a))*1e-6))(np.array(L,float))
    def turn(P,f,c,part):      # face the viewer / outward
        part.fc(f,c)
    for L,w in d.get('line',[]):
        n=max(4,int(sum(math.dist(a,b) for a,b in zip(L,L[1:]))/7)+2); q=crv(L,n); t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); m=np.stack([-t[:,1],t[:,0]],1); wd=w/2*np.clip(np.sin(np.linspace(.12,math.pi-.12,n))**.7,.1,1)*1.15; c=cell((.46,.25,.21) if CH!='npc_warden' or w>1.75 else (.50,.36,.30)); ix=[]
        for s,l in ((1,.35),(0,1.5),(-1,.35)): ix.append([M_.pt(hang(*(q[i]+m[i]*wd[i]*s),l)) for i in range(n)])
        for r in range(2):
            for i in range(n-1): M_.fc([ix[r+1][i],ix[r+1][i+1],ix[r][i+1],ix[r][i]],c)
    def outline(P,k=6.):      # even points, corners kept
        o=[]; P=[np.array(p,float) for p in P]
        for a,b in zip(P,P[1:]+P[:1]): n=max(1,round(np.linalg.norm(b-a)/(k*2))); o+=[a+(b-a)*i/n for i in range(n)]
        o=np.array(o); ar=(o[:,0]*np.roll(o[:,1],-1)-np.roll(o[:,0],-1)*o[:,1]).sum(); o=o if ar>0 else o[::-1]; return o if len(o)%2==0 else np.vstack([o,(o[-1]+o[0])/2])
    def inset(o,e): t=np.roll(o,-1,0)-np.roll(o,1,0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; return o+np.stack([-t[:,1],t[:,0]],1)*e
    def rings(o,spec,cols,face):      # spec: (inset, lift) rings from the rim inwards; the middle is closed with rows of quads that follow the surface
        n=len(o); put=lambda q,l:hang(*q,l,True)
        if not face:      # on the helmet or hair: one clean plane laid over the spot
            S=[]
            for k in (.98,.7,.4,.1):
                for q in o.mean(0)+(o-o.mean(0))*k:
                    h=HB.ray_cast(Vector((q[0]*U+sh[0],-3,ZE+q[1]*U)),Vector((0,1,0)))[0]
                    if h is not None: S.append((q[0],q[1],h.y))
            S=np.array(S); S=S[S[:,2]<np.median(S[:,2])+25*U]; A=np.c_[np.ones(len(S)),S[:,:2]/100]; cf=np.linalg.lstsq(A,S[:,2],rcond=None)[0]; r_=S[:,2]-A@cf; off=float(np.percentile(r_,12)); nn=np.array((cf[1]/(100*U),-1.,cf[2]/(100*U))); nn/=np.linalg.norm(nn)
            put=lambda q,l:np.repeat((np.array((q[0]*U,cf[0]+cf[1]*q[0]/100+cf[2]*q[1]/100+off,ZE+q[1]*U))+nn*(l if l>0 else -14)*U)[None],nk,0)
        I_=[inset(o,e) if e>=0 else o for e,l in spec]; ix=[[R_.pt(put(q,l)) for q in Q] for Q,(e,l) in zip(I_,spec)]
        for r in range(len(ix)-1):
            for i in range(n): j=(i+1)%n; R_.fc([ix[r][i],ix[r][j],ix[r+1][j],ix[r+1][i]],cols(r,i/n,o[i]))
        a,Q,l=ix[-1],I_[-1],spec[-1][1]; k=int(np.argmin(o[:,0]*.3+o[:,1])); a=a[k:]+a[:k]; Q=np.vstack([Q[k:],Q[:k]]); h=n//2; pm=None; c=cols(len(ix)-1,.5,None)
        for i in range(h+1):
            u,v=i,(n-i)%n; m_=[a[u]] if u==v else [a[u]]+[R_.pt(put(Q[u]+(Q[v]-Q[u])*t,l)) for t in (1/3,2/3)]+[a[v]]
            if pm:
                if len(pm)==1 or len(m_)==1:
                    s_=pm if len(pm)==1 else m_; w=m_ if len(pm)==1 else pm
                    for x in range(3): R_.fc([s_[0],w[x],w[x+1]] if len(pm)==1 else [w[x],s_[0],w[x+1]],c)
                else:
                    for x in range(3): R_.fc([pm[x],m_[x],m_[x+1],pm[x+1]],c)
            pm=m_
    for P,c,hgt in d.get('plate',[]): o=outline(P); c0,c1=cell(c),cell(np.array(c)*.72); rings(o,[(0,-1.),(0,hgt*.7),(1.6,hgt)],lambda r,t,q:c1 if r==0 else c0,CH not in ('npc_tailor',))
    for P,c,c2,hgt,fr in d.get('gem',[]):
        o=outline(P,5.); ct=o.mean(0); hi,mid,lo=cell(c2),cell(np.array(c)*.55+np.array(c2)*.45),cell(c); dk=cell(np.array(c)*.62); fc=cell(fr) if fr else None
        if fr: oo=inset(o,-5.5); rings(oo,[(0,-2),(0,hgt*.75),(3,hgt*1.0),(6,hgt*.72)],lambda r,t,q:fc,False)
        rings(o,[(0,hgt*.2),(1,hgt*.8),(9,hgt*1.5)],lambda r,t,q:lo if r<1 else mid if q is None else (hi if q[1]>ct[1]+12 and q[0]<ct[0]+4 else dk if q[1]<ct[1]-10 and q[0]>ct[0] else mid),False)
    for L,c,lift in d.get('tuft',[]):      # hair lock: five-sided, tapering, lying on the lip
        q=crv(L,12); t=np.gradient(q[:,:2],axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); m=np.stack([-t[:,1],t[:,0]],1); c0,c1=cell(c),cell(np.array(c)*.70); ix=[]
        for s,l in ((1,-.5),(.72,lift*.75),(0,lift*1.15),(-.72,lift*.75),(-1,-.5)): ix.append([R_.pt(hang(*(q[i,:2]+m[i]*q[i,2]*s),l*min(1,q[i,2]/8) if l>0 else l)) for i in range(12)])
        for r in range(4):
            for i in range(11): f=[ix[r+1][i],ix[r+1][i+1],ix[r][i+1],ix[r][i]]; Q_=np.array([R_.P[v][0] for v in f]); co=np.mean([R_.P[ix[b][i_]][0] for b in range(5) for i_ in (i,i+1)],0); n_=np.cross(Q_[2]-Q_[0],Q_[3]-Q_[1]); R_.fc(f if n_@(Q_.mean(0)-co)>0 else f[::-1],c1 if Q_[:,2].mean()<co[2]-1.5*U else c0)
    def tube(C,rad,c,closed=True,ns=6):      # C: points in 3D (head space)
        n=len(C); T=(np.roll(C,-1,0)-np.roll(C,1,0)) if closed else np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); b=np.array((0,-1.,0)); ix=[]
        for p,t in zip(C,T): a=np.cross(b,t); a/=np.linalg.norm(a)+1e-9; e=np.cross(t,a); ix.append([R_.pt(np.repeat((p+rad*(a*math.cos(x)+e*math.sin(x)))[None],nk,0)) for x in np.linspace(0,2*math.pi,ns+1)[:-1]])
        for i in range(n if closed else n-1):
            for j in range(ns):
                k=(j+1)%ns; f=[ix[i][j],ix[i][k],ix[(i+1)%n][k],ix[(i+1)%n][j]]; q=np.array([R_.P[v][0] for v in f]); nn=np.cross(q[2]-q[0],q[3]-q[1]); R_.fc(f if nn@(q.mean(0)-(C[i]+C[(i+1)%n])/2)>0 else f[::-1],c)
    if lens is not None or mono:
        if mono: a=np.linspace(0,2*math.pi,41)[:-1]; L=np.stack([MONO['c'][0]+MONO['r']*np.cos(a),MONO['c'][1]+MONO['r']*np.sin(a)],1); tint,al=MONO['tint'],MONO['alpha']; frame=(MONO['rim'],MONO['k'])
        else: P=[(x,z) for x,z in lens]+[(-x,z) for x,z in lens[::-1] if x>0]; L=outline(P,6.); tint,al,frame=gl['tint'],gl['alpha'],gl['frame']
        c0=L.mean(0); fr=lambda x,z:(lambda h:h.y if h else np.nan)(BV[0].ray_cast(Vector((x*U,-3,ZE+z*U)),Vector((0,1,0)))[0])
        if mono:      # flat disc leaning with the cheek, clear of the lashes
            S=np.array([(x,z,fr(x,z)) for x,z in np.vstack([c0+(L-c0)*k for k in (.3,.6,.9)])]); S=S[np.isfinite(S[:,2])]; A=np.c_[np.ones(len(S)),S[:,0],S[:,1]]; cf=np.linalg.lstsq(A,S[:,2],rcond=None)[0]; cf[1]*=.55; cf[2]*=.6; Y=lambda x,z:cf[0]+cf[1]*x+cf[2]*z; 
        else:      # centre from the old glass, the ends run back to the helmet, so it wraps round the face
            cf=np.load(H+f'm_{CH}.npz')['lens']; xe=np.abs(L[:,0]).max(); yb=float(np.nanmedian([fr(x,0) for x in (-3,3)])); y0=float(np.clip(cf[0],yb-.030*es,yb-.012*es)); e_=[]
            for s_ in (1,-1):
                for k in (1.02,1.06,1.10,1.15):
                    for z in (-25,-5,15,35): h=HB.ray_cast(Vector((s_*xe*k*U+sh[0],-3,ZE+z*U)),Vector((0,1,0)))[0]; (h is not None and y0+.005<h.y<y0+.16*es) and e_.append(h.y)
            ye=float(np.percentile(e_,30)) if len(e_)>3 else y0+.055*es; ye=float(np.clip(ye,y0+.022*es,y0+.085*es)); sl=float(np.clip(cf[3],-.006,.006)); print('lens centre %.0f edge %.0f mm behind it, shell samples %d'%(y0*1e3,(ye-y0)*1e3,len(e_))); Y=lambda x,z:y0+(ye-y0)*(np.abs(x)/xe)**2.3+sl*z/100
        S=np.array([(x,z) for k in (.15,.35,.55,.75,.93) for x,z in c0+(L-c0)*k]); gap=np.array([fr(x,z)-Y(x,z) for x,z in S]); gap=gap[np.isfinite(gap)]; need=(.0095 if mono else .0065)*es; push=max(0,need-gap.min()); print('lens gap mm %.1f'%(gap.min()*1e3),'pushed out %.1f'%(push*1e3)); Y0=Y; Y=lambda x,z:Y0(x,z)-push
        LP=Part(); n=len(L); ks=(1,.8,.6,.4,.2); rr=[[LP.pt(np.repeat(np.array((x*U,Y(x,z),ZE+z*U))[None],nk,0)) for x,z in c0+(L-c0)*k] for k in ks]; cc=LP.pt(np.repeat(np.array((c0[0]*U,Y(*c0),ZE+c0[1]*U))[None],nk,0))
        for a,b in zip(rr,rr[1:]):
            for i in range(n): j=(i+1)%n; LP.fc([a[i],a[j],b[j],b[i]],0)
        for i in range(0,n-1,2): LP.fc([rr[-1][i],rr[-1][i+1],rr[-1][(i+2)%n],cc],0)
        # glass picture: tint, darker to the rim, two glare bars; the alpha channel is what makes it see-through
        N=256; lo,hi=L.min(0),L.max(0); yy,xx=np.mgrid[0:N,0:N]/(N-1.); X=lo[0]+xx*(hi[0]-lo[0]); Z=hi[1]-yy*(hi[1]-lo[1]); W_=hi[0]-lo[0]; im=np.ones((N,N,4),np.float32); im[...,:3]=np.array(tint)*(1.06-.16*yy[...,None]); im[...,3]=al*(1.12-.30*yy)
        s_=X+ (Z-c0[1])*-.45; g0=lo[0]+W_*(.20 if mono else .13)
        for a,w in ((g0,W_*(.11 if mono else .060)),(g0+W_*(.17 if mono else .090),W_*(.045 if mono else .022))): m=np.clip((w/2-np.abs(s_-a))/(W_/N*1.2)+.5,0,1); im[...,:3]=im[...,:3]*(1-m[...,None]*.85)+m[...,None]*.85; im[...,3]=np.maximum(im[...,3],m*(al*.5+.38))
        p=H+f't_{CH}_lens.png'; cv2.imwrite(p,(np.clip(im[...,[2,1,0,3]],0,1)*255).round().astype(np.uint8)); i_=bpy.data.images.load(p); i_.name=CH+'_lens'; i_.alpha_mode='STRAIGHT'; i_.pack()
        mt=bpy.data.materials.new('mat_lens'); mt.use_nodes=True; nt=mt.node_tree; bs=nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=.12; t=nt.nodes.new('ShaderNodeTexImage'); t.image=i_; nt.links.new(t.outputs[0],bs.inputs['Base Color']); nt.links.new(t.outputs[1],bs.inputs['Alpha']); mt.surface_render_method='BLENDED'; mt.use_backface_culling=False
        K=np.array(LP.P).transpose(1,0,2); o=piece0('Lens',K,LP.F,[mt]); EXTRA.append('Lens')
        for p_ in o.data.polygons:
            if p_.normal.y>0: p_.flip()
        uu=o.data.uv_layers[0].data
        for l in o.data.loops: q=K[0][l.vertex_index]; uu[l.index].uv=((q[0]/U-lo[0])/(hi[0]-lo[0]),((q[2]-ZE)/U-lo[1])/(hi[1]-lo[1]))
        C=np.array([(x*U,Y(x,z),ZE+z*U) for x,z in L]); tube(C,frame[1]*U*1.0,cell(frame[0]))
        if mono:
            q=crv([(x,z) for x,z in MONO['chain']],16); C=[]
            for x,z in q: y=fr(x,z); hb=HB.ray_cast(Vector((x*U+sh[0],-3,ZE+z*U)),Vector((0,1,0)))[0]; C.append((x*U,min([v for v in (y,hb.y if hb else np.nan) if np.isfinite(v)] or [YC])-.004*es,ZE+z*U))
            C=np.array(C); y=C[:,1]; C[:,1]=np.convolve(np.pad(y,2,'edge'),np.ones(5)/5,'valid'); C[0]=(L[:,0].min()*U,Y(L[:,0].min(),c0[1]),ZE+c0[1]*U); tube(C,1.7*U,cell(frame[0]),False,5)
    if lens is not None and not mono:      # dark lining inside the helmet, so nothing shows through beside the face
        yl=YC+.004; n=36; c=np.array((sh[0],yl,ZE-20*U)); rim=[]; dk=cell((.15,.16,.23) if CH=='police_f_riot' else (.055,.055,.07))
        for a in np.linspace(0,2*math.pi,n+1)[:-1]:
            d_=Vector((math.cos(a),0,math.sin(a))); h=HB.ray_cast(Vector(c),d_)[0]; r=(h-Vector(c)).length*.97 if h is not None else 0; rim.append(r if 70*U<r<235*U else np.nan)
        rim=np.array(rim); good=np.isfinite(rim); print('lining points',int(good.sum())); rim=np.where(good,rim,60*U); C=c-sh; ix=[R_.pt(np.repeat((C+np.array((math.cos(a),0,math.sin(a)))*r)[None],nk,0)) for a,r in zip(np.linspace(0,2*math.pi,n+1)[:-1],rim)]; h=n//2
        for i in range(h-1): R_.fc([v for j,v in enumerate([ix[i],ix[i+1],ix[n-2-i],ix[n-1-i]]) if v not in [ix[i],ix[i+1],ix[n-2-i],ix[n-1-i]][:j]],dk)
    if pal:
        n=8; im=np.full((64,64,3),255,np.uint8)
        for i,c in enumerate(pal): im[i//n*8:i//n*8+8,i%n*8:i%n*8+8]=(np.array(c)[::-1]*255).round()
        p=H+f't_{CH}_details.png'; cv2.imwrite(p,im); img=g['load'](p,CH+'_details'); M_.make('Face_Marks',g['mat']('mat_marks',img)); o=R_.make('Face_Details',g['mat']('mat_details',img))
        m=bpy.data.objects.get('Face_Marks')
        for q in [m,o]:
            if q:
                for p_ in q.data.polygons:
                    if q is m and p_.normal.y>0 and not g.get('PATCH'): p_.flip()
    print('details',EXTRA,'colours',len(pal))
