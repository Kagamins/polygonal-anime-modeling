# polygonal-anime-modeling / scripts/05_head_handbuilt/cast_pack.py
# Origin: cast (original file hb/pack.py).
# What: Packs the glb as the game wants it (body first, jpeg texture, small face pictures).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P cast_pack.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""glb as the game wants it: body first, its picture a jpeg under the old name, flat colours as colours (no pictures), small face pictures for the crowd. python pack.py NAME"""
import sys,json,struct,io,numpy as np; from PIL import Image
n=sys.argv[1]; src,dst=f'glb/{n}.glb',f'game/{n}.glb'; b=open(src,'rb').read(); l=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+l]); B=b[28+l:]
BV=J['bufferViews']; data=[B[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']] for v in BV]; hero=n.startswith('tripo_'); lin=lambda c:[round(float(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4),6) for x in c]
mats={m['name']:m for m in J['materials']}; tex=lambda m:m['pbrMetallicRoughness'].get('baseColorTexture'); im_of=lambda m:J['textures'][tex(m)['index']]['source']; kind={}
for k,m in mats.items():
    if not tex(m): continue
    i=im_of(m); im=Image.open(io.BytesIO(data[J['images'][i]['bufferView']]))
    if k in ('mat_brow','mat_lash','mat_lidline','mat_mouthline'): c=np.array(im.convert('RGB'))[8,8]/255.; del m['pbrMetallicRoughness']['baseColorTexture']; m['pbrMetallicRoughness']['baseColorFactor']=lin(c)+[1.]; continue
    nm,fmt={'mat_face':('face','PNG'),'mat_eyes':('eyes','PNG'),'mat_details':('details','PNG'),'mat_marks':('details','PNG'),'mat_lens':('lens','PNG')}.get(k,('body_basecolor','JPEG')); kind[i]=nm; o=io.BytesIO()
    if nm=='face' and not hero: im=im.resize((1024,1024),Image.LANCZOS)
    if nm=='eyes' and not hero: im=im.resize((512,512),Image.LANCZOS)
    (im.convert('RGB').save(o,'JPEG',quality=93,subsampling=0) if fmt=='JPEG' else (im if nm=='lens' else im.convert('RGB')).save(o,'PNG')); v=J['images'][i]['bufferView']; data[v]=o.getvalue(); J['images'][i].update(name=nm,mimeType='image/jpeg' if fmt=='JPEG' else 'image/png')
mats.get('mat_lens',{}).update(alphaMode='BLEND')
# drop pictures nobody uses
used=sorted({im_of(m) for m in mats.values() if tex(m)}); ti={}; T=[]
for m in mats.values():
    if tex(m): t=tex(m)['index']; ti.setdefault(t,len(ti)); 
for t in ti: q=dict(J['textures'][t]); q['source']=used.index(q['source']); T.append(q)
for m in mats.values():
    if tex(m): tex(m)['index']=ti[tex(m)['index']]
dropped={im['bufferView'] for i,im in enumerate(J['images']) if i not in used}; J['images']=[J['images'][i] for i in used]; J['textures']=T
# body first: meshes and nodes
def perm(order): return {o:i for i,o in enumerate(order)}
first=['part_body','Face_Head','Eyebrows','Eyelashes','Mouth_Line','Face_Marks','Face_Details','Lens']; mo=sorted(range(len(J['meshes'])),key=lambda i:first.index(J['nodes'][next(k for k,x in enumerate(J['nodes']) if x.get('mesh')==i)]['name'])); P=perm(mo); J['meshes']=[J['meshes'][i] for i in mo]
idx=[i for i,x in enumerate(J['nodes']) if 'mesh' in x]
for x in J['nodes']:
    if 'mesh' in x: x['mesh']=P[x['mesh']]
no=list(range(len(J['nodes']))); srt=sorted(idx,key=lambda i:J['nodes'][i]['mesh'])
for a,c in zip(idx,srt): no[a]=c
P=perm(no); J['nodes']=[J['nodes'][i] for i in no]
for x in J['nodes']:
    if 'children' in x: x['children']=sorted((P[c] for c in x['children']),key=lambda c:(J['nodes'][c].get('mesh',-1) if 'mesh' in J['nodes'][c] else 99,c))
for s in J['scenes']: s['nodes']=[P[c] for c in s['nodes']]
for s in J['skins']: s['joints']=[P[c] for c in s['joints']]; 'skeleton' in s and s.update(skeleton=P[s['skeleton']])
for a in J['animations']:
    for c in a['channels']: c['target']['node']=P[c['target']['node']]
for m,x in ((m,x) for x in J['nodes'] if 'mesh' in x for m in [J['meshes'][x['mesh']]]): m['name']=x['name']
# write
keep=[i for i in range(len(BV)) if i not in dropped]; R=perm(keep); out=bytearray(); NV=[]
for i in keep:
    while len(out)%4: out.append(0)
    v=dict(BV[i]); v['byteOffset']=len(out); v['byteLength']=len(data[i]); NV.append(v); out+=data[i]
while len(out)%4: out.append(0)
J['bufferViews']=NV
for a in J['accessors']:
    if 'bufferView' in a: a['bufferView']=R[a['bufferView']]
    if 'sparse' in a:
        for k in ('indices','values'): a['sparse'][k]['bufferView']=R[a['sparse'][k]['bufferView']]
for i in J['images']: i['bufferView']=R[i['bufferView']]
J['buffers']=[{'byteLength':len(out)}]; j=json.dumps(J,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
open(dst,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(out))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(out),b'BIN\0')+bytes(out)); print(n,'%.1f -> %.1f MB'%(len(b)/1e6,(28+len(j)+len(out))/1e6),[m['name'] for m in J['meshes']],[i['name'] for i in J['images']])
