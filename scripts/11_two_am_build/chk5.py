"""checks on the exported Silver V5 file"""
import sys;sys.path.insert(1,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from glb import *
a=G('work/gt/silver_F.glb');b=G('work/gt/silver_5.glb');J=b.j;print('triangles',*[sum(z.j['accessors'][p['indices']]['count']//3 for m in z.j['meshes'] for p in m['primitives']) for z in(a,b)])
nm=lambda z:[z.j['nodes'][i]['name'] for i in z.j['skins'][0]['joints']];print('bones same',nm(a)==nm(b),len(nm(b)),'binds same',np.array_equal(a.acc(a.j['skins'][0]['inverseBindMatrices']),b.acc(b.j['skins'][0]['inverseBindMatrices'])))
def curves(z):
    o={}
    for q in z.j['animations']:
        for c in q['channels']:
            t=c['target']
            if t['path']!='weights':s=q['samplers'][c['sampler']];o[q['name'],z.j['nodes'][t['node']]['name'],t['path']]=(z.acc(s['input']),z.acc(s['output']))
    return o
A,B_=curves(a),curves(b);print('clips',len(a.j['animations']),len(J['animations']),'curves',len(A),len(B_),'all same',A.keys()==B_.keys() and all(np.array_equal(A[k][0],B_[k][0]) and np.array_equal(A[k][1],B_[k][1]) for k in A))
bad=0;dz=0;ws=0;mb=0
for x in J['nodes']:
    if 'mesh' not in x or not(x['name'][:2].isdigit() and int(x['name'][:2])>=10 or x['name'].startswith('Panel')):continue
    for p in J['meshes'][x['mesh']]['primitives']:
        P=b.acc(p['attributes']['POSITION']).astype(float);I_=b.acc(p['indices']).reshape(-1,3);W=b.acc(p['attributes']['WEIGHTS_0']);N=b.acc(p['attributes']['NORMAL']);bad+=int((~np.isfinite(P)).sum()+(~np.isfinite(W)).sum()+(~np.isfinite(N)).sum());ar=np.linalg.norm(np.cross(P[I_[:,1]]-P[I_[:,0]],P[I_[:,2]]-P[I_[:,0]]),axis=1);dz+=int((ar<1e-9).sum());ws=max(ws,float(abs(W.sum(1)-1).max()));mb=max(mb,int((np.linalg.norm(N,axis=1)<.9).sum()))
print('bad numbers',bad,'flat triangles',dz,'weight error',ws,'points without normal',mb,'materials',[m['name'] for m in J['materials']][-3:])
