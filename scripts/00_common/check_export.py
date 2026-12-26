"""Check Blender GLBs with the standard library. python check_export.py new.glb old.glb mesh_report.json"""
import sys,json,struct
from pathlib import Path
def read(file):
 d=Path(file).read_bytes()
 magic,ver,total,n,chunk=struct.unpack_from('<4sIII4s',d)
 if (magic,ver,total,chunk)!=(b'glTF',2,len(d),b'JSON'):raise ValueError('GLB header')
 a=json.loads(d[20:20+n]);buf=d[n+28:]
 for v in a['bufferViews']:
  if v.get('byteOffset',0)+v['byteLength']>len(buf):raise ValueError('Buffer overrun')
 counts={};shapes={};clips={}
 for m in a['meshes']:
  count=0
  for p in m['primitives']:
   if p.get('mode',4)!=4:raise ValueError('Expected triangles')
   inds=a['accessors'][p['indices']] if 'indices' in p else a['accessors'][p['attributes']['POSITION']]
   if inds['count']%3:raise ValueError('Bad triangle count')
   count+=inds['count']//3
  counts[m['name']]=count
  keys=m.get('extras',{}).get('targetNames',[])
  if keys:shapes[m['name']]=keys
 for a0 in a.get('animations',[]):
  clips[a0['name']]=round(max(a['accessors'][s['input']]['max'][0] for s in a0['samplers']),4)
 return dict(triangles=sum(counts.values()),meshes=counts,clips=clips,shapes=shapes,
             joints=sorted([a['nodes'][j]['name'] for j in a['skins'][0]['joints']]),
             textures=[i['name'] for i in a.get('images',[])])
if __name__=='__main__':
 new,old=map(read,sys.argv[1:3]);report=json.loads(Path(sys.argv[3]).read_text())
 print(new['triangles'],len(new['clips']),len(new['joints']),new['textures'])
 for k in ['clips','shapes','joints']:
  if old[k]!=new[k]:raise ValueError(k+' differ')
 if new['triangles']!=report['triangles'] or new['triangles']>2*report['limit']:raise ValueError('Triangle count')
 print('Passed clip names and durations, joint names, shape lists and budget')
 Path(sys.argv[3]).with_name('export_report.json').write_text(json.dumps(new,indent=2))
