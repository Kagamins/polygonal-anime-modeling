# polygonal-anime-modeling / scripts/00_common/glbio.py
# Origin: Solia face repaint (original file ig/glbio.py).
# What: Read and write a .glb directly (swap an embedded image) without Blender.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P glbio.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

import json,struct
import numpy as np
CT={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class Glb:
    def __init__(s,path):
        b=open(path,'rb').read(); L=struct.unpack('<I',b[12:16])[0]
        s.j=json.loads(b[20:20+L]); s.bin=bytearray(b[20+L+8:]); s.binlen=struct.unpack('<I',b[20+L:24+L])[0]
        s.bin=s.bin[:s.binlen]
    def acc(s,i):
        a=s.j['accessors'][i]; bv=s.j['bufferViews'][a['bufferView']]
        o=bv.get('byteOffset',0)+a.get('byteOffset',0); n=a['count']*NC[a['type']]
        assert bv.get('byteStride',0) in (0, np.dtype(CT[a['componentType']]).itemsize*NC[a['type']])
        return np.frombuffer(bytes(s.bin[o:o+n*np.dtype(CT[a['componentType']]).itemsize]),CT[a['componentType']]).reshape(a['count'],-1).copy()
    def set_acc(s,i,arr):
        a=s.j['accessors'][i]; bv=s.j['bufferViews'][a['bufferView']]
        o=bv.get('byteOffset',0)+a.get('byteOffset',0); d=arr.astype(CT[a['componentType']]).tobytes()
        s.bin[o:o+len(d)]=d
        if 'min' in a: a['min']=[float(x) for x in arr.min(0)]; a['max']=[float(x) for x in arr.max(0)]
    def image(s,k=0):
        bv=s.j['bufferViews'][s.j['images'][k]['bufferView']]; o=bv.get('byteOffset',0); return bytes(s.bin[o:o+bv['byteLength']])
    def set_image(s,data,k=0):
        # put the new image at the end of the buffer
        bvi=s.j['images'][k]['bufferView']; bv=s.j['bufferViews'][bvi]
        while len(s.bin)%4: s.bin.append(0)
        bv['byteOffset']=len(s.bin); bv['byteLength']=len(data); s.bin+=data
    def save(s,path):
        # drop unreferenced bytes: rebuild the buffer from the views in order
        views=s.j['bufferViews']; nb=bytearray()
        for v in views:
            o=v.get('byteOffset',0); d=s.bin[o:o+v['byteLength']]
            while len(nb)%4: nb.append(0)
            v['byteOffset']=len(nb); nb+=d
        while len(nb)%4: nb.append(0)
        s.j['buffers'][0]['byteLength']=len(nb)
        js=json.dumps(s.j,separators=(',',':')).encode()
        while len(js)%4: js+=b' '
        tot=12+8+len(js)+8+len(nb)
        out=struct.pack('<III',0x46546C67,2,tot)+struct.pack('<I',len(js))+b'JSON'+js+struct.pack('<I',len(nb))+b'BIN\x00'+bytes(nb)
        open(path,'wb').write(out)

def _replace_acc(self, i, arr, target=None):
    """put new data (any count) in accessor i: a new buffer view at the end"""
    a = self.j['accessors'][i]
    arr = np.ascontiguousarray(arr.astype(CT[a['componentType']]))
    old = self.j['bufferViews'][a['bufferView']]
    while len(self.bin) % 4:
        self.bin.append(0)
    bv = {'buffer': 0, 'byteOffset': len(self.bin), 'byteLength': arr.nbytes}
    t = target if target is not None else old.get('target')
    if t is not None:
        bv['target'] = t
    self.bin += arr.tobytes()
    self.j['bufferViews'].append(bv)
    a['bufferView'] = len(self.j['bufferViews']) - 1
    a.pop('byteOffset', None)
    a['count'] = int(arr.shape[0])
    if 'min' in a:
        r = arr.reshape(arr.shape[0], -1)
        a['min'] = [float(x) for x in r.min(0)]
        a['max'] = [float(x) for x in r.max(0)]
    return a

def _add_acc(self, arr, ctype, typ, target=None, minmax=False, sparse_of=None):
    arr = np.ascontiguousarray(arr.astype(CT[ctype]))
    while len(self.bin) % 4:
        self.bin.append(0)
    bv = {'buffer': 0, 'byteOffset': len(self.bin), 'byteLength': arr.nbytes}
    if target is not None:
        bv['target'] = target
    self.bin += arr.tobytes()
    self.j['bufferViews'].append(bv)
    a = {'bufferView': len(self.j['bufferViews']) - 1, 'componentType': ctype, 'count': int(arr.shape[0]), 'type': typ}
    if minmax:
        r = arr.reshape(arr.shape[0], -1)
        a['min'] = [float(x) for x in r.min(0)]
        a['max'] = [float(x) for x in r.max(0)]
    self.j['accessors'].append(a)
    return len(self.j['accessors']) - 1

def _add_view(self, data_bytes):
    while len(self.bin) % 4:
        self.bin.append(0)
    bv = {'buffer': 0, 'byteOffset': len(self.bin), 'byteLength': len(data_bytes)}
    self.bin += data_bytes
    self.j['bufferViews'].append(bv)
    return len(self.j['bufferViews']) - 1

def _prune(self):
    """drop buffer views nothing points at"""
    used = set()
    for a in self.j['accessors']:
        if 'bufferView' in a:
            used.add(a['bufferView'])
        sp = a.get('sparse')
        if sp:
            used.add(sp['indices']['bufferView'])
            used.add(sp['values']['bufferView'])
    for im in self.j.get('images', []):
        if 'bufferView' in im:
            used.add(im['bufferView'])
    keep = sorted(used)
    remap = {o: n for n, o in enumerate(keep)}
    self.j['bufferViews'] = [self.j['bufferViews'][o] for o in keep]
    for a in self.j['accessors']:
        if 'bufferView' in a:
            a['bufferView'] = remap[a['bufferView']]
        sp = a.get('sparse')
        if sp:
            sp['indices']['bufferView'] = remap[sp['indices']['bufferView']]
            sp['values']['bufferView'] = remap[sp['values']['bufferView']]
    for im in self.j.get('images', []):
        if 'bufferView' in im:
            im['bufferView'] = remap[im['bufferView']]

Glb.replace_acc = _replace_acc
Glb.add_acc = _add_acc
Glb.add_view = _add_view
Glb.prune = _prune
_save0 = Glb.save
def _save(self, path):
    self.prune()
    _save0(self, path)
Glb.save = _save
