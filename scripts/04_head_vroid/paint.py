# polygonal-anime-modeling / scripts/04_head_vroid/paint.py
# Origin: cast (original file cast/paint.py).
# What: Face and eye textures for the VRoid face recoloured per character (no nose/mouth/hair shadow).
# Local imports: cfgs, refs (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/cast, work/vs/tex/, /tmp/cov.png
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P paint.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Vicky's paint for the VRoid face: vicky_face.png (skin) and vicky_eyes.png (eyes, brows, lashes, mouth; with alpha). head.blend + hair.npz -> head_painted.blend"""
import bpy, os, math, numpy as np, cv2, cairocffi as cairo, collections
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__))); from cfgs import c as cf,pal
from cfgs import D as DD
cf_n=cf_n_=os.environ['CH']; from refs import X as RX_0; MALE=cf['male']; BL=.15 if MALE else .45; LP=.25 if MALE else RX_0.get(cf_n_,{}).get('lips',.8)
N = 2048; pi = math.pi; TX = 'work/vs/tex/'; ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(v, float) - a) / (b - a), 0, 1))
bpy.ops.wm.open_mainfile(filepath=DD+'head.blend'); o = bpy.data.objects['SM_Vicky_Head']; me = o.data; uv = me.uv_layers[0].data; mat = [me.materials[p.material_index].name for p in me.polygons]
V = np.array([v.co[:] for v in me.vertices]); NR = np.array([v.normal[:] for v in me.vertices]); polys = [tuple(p.vertices) for p in me.polygons]
# every texel's place on the face
VS = np.load(DD + 'shape.npz')['K'][0]; P = np.zeros((N, N, 8), np.float32); W = np.zeros((N, N), np.uint8); sk = [p for p, m in zip(me.polygons, mat) if m == 'mat_skin']
EARF = lambda q: np.abs(V[q, 0]).min() > .058 and V[q, 1].min() > .004 and V[q, 1].max() > .012
T_ = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(p.vertices) for p in sk]); rs = np.random.RandomState(3); D_ = rs.normal(size=(120, 3)); D_ /= np.linalg.norm(D_, axis=1, keepdims=True); AO = np.ones(len(V))
for i in {v for p in sk if EARF(list(p.vertices)) for v in p.vertices}: d = D_[D_ @ NR[i] > .12]; AO[i] = np.mean([T_.ray_cast(Vector(V[i] + NR[i] * 4e-4), Vector(q), .016)[0] is None for q in d])
for p in sk:
    pl = list(p.vertices); q_ = np.array([(uv[l].uv[0] * N, (1 - uv[l].uv[1]) * N) for l in p.loop_indices]); ear = EARF(pl)
    for tr in ([0, 1, 2], [0, 2, 3])[:len(pl) - 2]:
        q = q_[tr]; A = np.array([[*V[pl[i]], NR[pl[i], 2], AO[pl[i]], *VS[pl[i]]] for i in tr]); x0, y0 = np.maximum(np.floor(q.min(0) - 1).astype(int), 0); x1, y1 = np.minimum(np.ceil(q.max(0) + 1).astype(int), N - 1); X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); d = (q[1, 1] - q[2, 1]) * (q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0]) * (q[0, 1] - q[2, 1])
        if abs(d) < 1e-9: continue
        a = ((q[1, 1] - q[2, 1]) * (X - q[2, 0]) + (q[2, 0] - q[1, 0]) * (Y - q[2, 1])) / d; b = ((q[2, 1] - q[0, 1]) * (X - q[2, 0]) + (q[0, 0] - q[2, 0]) * (Y - q[2, 1])) / d; c = 1 - a - b; k = (a > -1e-4) & (b > -1e-4) & (c > -1e-4)
        P[y0:y1 + 1, x0:x1 + 1][k] = (a[..., None] * A[0] + b[..., None] * A[1] + c[..., None] * A[2])[k]; W[y0:y1 + 1, x0:x1 + 1][k] = 2 if ear else 1
x, y, z, nz, EA = [P[..., i] for i in range(5)]; F = W == 1; E_ = W == 2; ax = np.abs(x)
from refs import X as RX_
ref = RX_[cf_n]; PW = P[..., 5:8].copy()
# landmarks read off the mesh
ec = collections.Counter(frozenset(e) for p in sk for e in p.edge_keys); adj = collections.defaultdict(list)
for e, c in ec.items():
    if c == 1: a, b = e; adj[a].append(b); adj[b].append(a)
s0 = min((v for v in adj if V[v, 0] > 0), key=lambda v: abs(V[v, 0] - .040) + abs(V[v, 2] - 1.556) + abs(V[v, 1] + .06)); lp = [s0]; nx = adj[s0][0]
while nx != s0: pr = lp[-1]; lp.append(nx); nx = [v for v in adj[nx] if v != pr][0]
E3 = V[lp]; i0, i1 = E3[:, 0].argmin(), E3[:, 0].argmax(); r = lambda a, b: E3[[(a + k) % len(E3) for k in range((b - a) % len(E3) + 1)]]; h1, h2 = r(i0, i1), r(i1, i0)[::-1]; U_, L_ = (h1, h2) if h1[:, 2].mean() > h2[:, 2].mean() else (h2, h1)
from scipy.interpolate import PchipInterpolator as I
res = lambda Q: np.stack([I(np.linspace(0, 1, len(Q)), Q[:, k])(np.linspace(0, 1, 41)) for k in (0, 2)], 1); lu, ll = [tuple(p) for p in res(U_)], [tuple(p) for p in res(L_)]
nb = [v for p in sk for v in p.vertices if abs(V[v, 0]) < 1e-3 and 1.505 < V[v, 2] < 1.54]; NT = V[min(nb, key=lambda v: V[v, 1]), 2]; mo = [v for v in adj if abs(V[v, 0]) < .02 and 1.49 < V[v, 2] < 1.505]; MZ = V[mo, 2].mean(); MW = V[mo, 0].max(); print('eye', np.array(lu)[[0, 20, 40]].round(4).tolist(), 'nose tip', NT.round(4), 'mouth', MZ.round(4), MW.round(4))
# shadow the fringe really throws
hz = np.load(DD+'hair.npz'); HT = BVHTree.FromPolygons([tuple(v) for v in hz['vs']], [tuple(int(i) for i in t) for t in hz['f']]); q4 = 4; sh = np.zeros((N // q4, N // q4), np.float32); L = Vector((-.20, -.56, .80)).normalized()
ok4 = W[2::q4, 2::q4] == 1; w4 = cv2.GaussianBlur(ok4.astype(np.float32), (0, 0), 1.6) + 1e-4; shb = cv2.resize(cv2.GaussianBlur(sh, (0, 0), 1.6) / w4, (N, N), interpolation=cv2.INTER_CUBIC)
SC = 16000; X0, X1, Z0, Z1 = -.088, .088, 1.455, 1.690; CW, CH = int((X1 - X0) * SC), int((Z1 - Z0) * SC); front = F & (y < .004) & (nz > -.75)
def canvas(draw, blur=0):
    s = cairo.ImageSurface(cairo.FORMAT_A8, CW, CH); c = cairo.Context(s); c.scale(SC, -SC); c.translate(-X0, -Z1); draw(c); s.flush(); a = np.frombuffer(s.get_data(), np.uint8).reshape(CH, s.get_stride())[:, :CW].astype(np.float32) / 255
    if blur: k = 4; a = cv2.resize(cv2.GaussianBlur(cv2.resize(a, (CW // k, CH // k), interpolation=cv2.INTER_AREA), (0, 0), blur * SC / k), (CW, CH))
    return cv2.remap(a, ((x - X0) * SC).astype(np.float32), ((Z1 - z) * SC).astype(np.float32), cv2.INTER_LINEAR) * front
def poly(c, pts, smooth=True):
    n = len(pts); c.move_to(*pts[0])
    if not smooth: [c.line_to(*p) for p in pts[1:]]
    else:
        for i in range(n): p0, p1, p2, p3 = [np.array(pts[(i + k) % n]) for k in (-1, 0, 1, 2)]; a, b = p1 + (p2 - p0) / 6, p2 - (p3 - p1) / 6; c.curve_to(*a, *b, *p2)
    c.close_path(); c.fill()
def taper(c, pts, w): pts = np.array(pts, float); t = np.gradient(pts, axis=0); n_ = np.stack([-t[:, 1], t[:, 0]], 1); n_ /= np.linalg.norm(n_, axis=1, keepdims=True); w = np.array(w)[:, None]; poly(c, [tuple(p) for p in np.vstack([pts + n_ * w, (pts - n_ * w)[::-1]])], False)
both = lambda f: lambda c: [f(c, 1), f(c, -1)]
def ellipse(c, cx, cz, rx, rz): c.save(); c.translate(cx, cz); c.scale(rx, rz); c.arc(0, 0, 1, 0, 2 * pi); c.restore(); c.fill()
SKIN = np.array([.988, .800, .690]); C = np.zeros((N, N, 3), np.float32); C[:] = SKIN
def mix(k, col): k = np.clip(k, 0, 1)[..., None]; C[:] = C * (1 - k) + np.array(col, np.float32) * k
def mul(k, col): k = np.clip(k, 0, 1)[..., None]; C[:] = C * (1 - k) + C * np.array(col, np.float32) * k
SHADE, EDGE = (.852, .628, .596), (.972, .668, .570)
mul(.35 * F * np.maximum(ss(.056, .090, ax), ss(1.600, 1.660, z)), (.988, .955, .945))
rim = canvas(both(lambda c, s: (c.set_line_width(.0020), c.move_to(s * lu[0][0], lu[0][1]), [c.line_to(s * p[0], p[1]) for p in lu + ll[::-1]], c.close_path(), c.stroke())), .0003); mix(.50 * rim, (.860, .480, .440))
E0 = lu[0]; mix(.40 * canvas(both(lambda c, s: ellipse(c, s * (E0[0] - .0008), E0[1] - .0006, .0032, .0022)), .0011), (.935, .560, .510)); mix(.80 * canvas(both(lambda c, s: taper(c, [(s * (E0[0] + a), E0[1] + b) for a, b in ((.0010, .0003), (-.0005, -.0004), (-.0019, -.0013), (-.0031, -.0025))], (.00042, .00040, .00026, .00004))), .00012), (.560, .235, .225))
n_ = lambda pts, g=0: [(a * .80, NT + (b - 1.5310) * .80) for a, b in pts]
# lines and marks of the reference drawing, on the fitted face
class A_:
    def cv(draw, blur=0):
        s = cairo.ImageSurface(cairo.FORMAT_A8, CW, CH2); c = cairo.Context(s); c.scale(SC, -SC); c.translate(-X0, -Z1); draw(c); s.flush(); a = np.frombuffer(s.get_data(), np.uint8).reshape(CH2, s.get_stride())[:, :CW].astype(np.float32) / 255
        if blur: a = cv2.GaussianBlur(a, (0, 0), blur * SC)
        return cv2.remap(a, ((PW[..., 0] - X0) * SC).astype(np.float32), ((Z1 - PW[..., 2]) * SC).astype(np.float32), cv2.INTER_LINEAR) * front
    def mouth(pts, col, k=1., blur=.00012): mix(k * canvas(lambda c: poly(c, [(a * MW, MZ + b * 1e-3) for a, b in pts], False), blur), np.array(col) / TONE * SKIN)
    def lip(pts, w, col, k=1.): mix(k * canvas(lambda c: taper(c, [(a * MW, MZ + b * 1e-3) for a, b in pts], np.array([.15, 1, 1, 1, .15]) * w * 1e-3 if len(pts) == 5 else np.full(len(pts), w * 1e-3))), np.array(col) / TONE * SKIN)
    xz = lambda pts: [((a - 300) / 150 * FT['ds'], FT['eye'] - (b - 270) / 150 * FT['ds']) for a, b in pts]
    def stroke(pts, w, col, k=1.):
        if k <= 0: return
        from scipy.interpolate import PchipInterpolator as I_
        q = np.array(A_.xz(pts)); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; u = np.linspace(0, t[-1], 24); q = np.stack([I_(t, q[:, i])(u) for i in (0, 1)], 1); ww = w * .00054 * np.minimum(1, np.minimum(np.linspace(0, 1, 24) * 5 + .25, np.linspace(1, 0, 24) * 4 + .12)); mix(k * A_.cv(lambda c: taper(c, q, ww), .00006), np.array(col) / TONE * SKIN)
    def fill(pts, col, k=1., blur=0): mix(k * A_.cv(lambda c: poly(c, A_.xz(pts), False), blur * .00054 + .00012), np.array(col) / TONE * SKIN)
CH2 = int((Z1 - 1.405) * SC); TONE = np.array(cf.get('tone', hz['tone']), np.float32); from land import feat; from cfgs import to_s as ts_, X0 as x0_; FT = feat(cf_n, ts_, x0_); import marks; marks.draw(cf_n, A_)
if 'temple' in cf:      # side hair the old model had painted on: colour behind a line seen from the side
    zl,yl=np.array(cf['temple'][0]).T; py_,pz_=PW[...,1],PW[...,2]-FT['eye']; e_=np.interp(pz_,zl,yl); mix(F*ss(-.0005,.0005,py_-e_)*ss(zl[0]-.0004,zl[0]+.0004,pz_),np.array(cf['temple'][1])/TONE*SKIN)
ear = np.where(E_, EA, 1); lo_, hi_ = np.percentile(EA[E_], [4, 70]) if E_.any() else (0, 1); print('ear openness', lo_, hi_); ear = np.where(E_, np.clip(.30 + .70 * (ear - lo_) / (hi_ - lo_), 0, 1), 1); mul(E_ * (1 - ss(.45, .95, ear)) * .45, (.985, .860, .830)); mul(E_ * (1 - ss(.30, .75, ear)) * .32, (.960, .850, .825))
TONE = np.array(cf.get('tone', hz['tone']), np.float32); print('tone', TONE); C *= TONE / SKIN.astype(np.float32)
_, lab = cv2.distanceTransformWithLabels((W == 0).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); yy, xx = np.nonzero(W); lut = np.zeros((lab.max() + 1, 2), int); lut[lab[yy, xx]] = np.stack([yy, xx], 1); near = lut[lab]; C = C[near[..., 0], near[..., 1]]
assert not W[4:52, 546:602].any(); sk_ = TONE * np.array((.955, .915, .905)); su_ = np.array(cf['suit'])
for i_, k_ in enumerate(cf['cols']): C[4:52, 546 + i_ * 9:(555 + i_ * 9 if i_ < 5 else 602)] = {'skin': sk_, 'suit': su_, 'rim': su_ * .45}[k_]
      # the neck lies in the shade of chin and scarf
os.makedirs('out', exist_ok=True); cv2.imwrite('out/'+cf_n+'_face.png', (np.clip(C, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8))
# ---------------- eyes, brows, lashes, mouth: the VRoid shapes, her colours
A = np.zeros((N, N, 4), np.uint8); cells = dict(mat_lash=(0, 0, 2048, 512), mat_iris=(0, 512, 1024, 1024), mat_highlight=(1024, 512, 2048, 1024), mat_eyes=(0, 1024, 1024, 1536), mat_brow=(1024, 1024, 2048, 1280), mat_mouth=(1024, 1280, 1536, 1792))
def src(n, w, h): a = cv2.imread(TX + n, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; a = cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC); a = a[..., [2, 1, 0, 3]]; return np.clip(a, 0, 1)
def put(n, rgb, al): x0, y0, x1, y1 = cells[n]; A[y0:y1, x0:x1] = (np.clip(np.dstack([rgb, al]), 0, 1) * 255 + .5).astype(np.uint8)
crisp = lambda a, t=.5, w=.16: ss(t - w, t + w, cv2.GaussianBlur(a, (0, 0), 1.6))
a = src('src_leon_vlash.png', 2048, 512); gy = np.linspace(0, 1, 512)[:, None] * np.ones((1, 2048)); crease = gy < .30; rgb = np.where(crease[..., None], (.660, .420, .420), (.062, .040, .052)); put('mat_lash', rgb, crisp(a[..., 3]))
bs = cairo.ImageSurface(cairo.FORMAT_A8, 1024, 256); bc = cairo.Context(bs); bc.scale(2 / 3, 2 / 3); bt_ = ref['brow'][3] * .95; BM = lambda X: np.interp(X, (182, 326, 640), (292, 225, 267)); bq = lambda X, Y: BM(X) + (Y - BM(X)) * bt_      # her sheet's brows: low at the nose, straight up to a high corner, then a short tail; inside the VRoid brow strip
for f in (lambda q: q, lambda q: 1536 - q):
    Q = [(652, 250), (560, 226), (450, 202), (318, 196), (268, 212), (224, 248), (182, 292), (236, 268), (276, 252), (326, 244), (440, 254), (540, 277), (630, 285), (650, 283), (658, 268), (652, 250)]; Q = [(f(a_), float(bq(a_, b_))) for a_, b_ in Q]; bc.move_to(*Q[0]); [bc.curve_to(*Q[i], *Q[i + 1], *Q[i + 2]) for i in range(1, 16, 3)]; bc.fill()
bs.flush(); al_ = np.frombuffer(bs.get_data(), np.uint8).reshape(256, bs.get_stride())[:, :1024].astype(float) / 255; g = np.abs(np.linspace(-1, 1, 1024))[None, :]; rgb = np.array(cf['brow']) * (1 - .25 * ss(.3, .9, g))[..., None] * np.ones((256, 1, 1)); put('mat_brow', rgb, al_)
a = src('src__06.png', 1024, 512); lm = a[..., :3].mean(-1, keepdims=True); rgb = lm * np.array((1.0, .985, .99)) + (1 - lm) * np.array((.46, .40, .50)); put('mat_eyes', rgb, np.ones((512, 1024)))
a = src('src__03.png', 1024, 512)
cov = np.zeros((512, 1024), np.uint8)
for p, m in zip(me.polygons, mat):
    if m == 'mat_highlight': cv2.fillPoly(cov, [np.array([(uv[l].uv[0] * 1024, (1 - uv[l].uv[1]) * 512) for l in p.loop_indices]).round().astype(np.int32)], 255)
cv2.imwrite('/tmp/cov.png', cv2.addWeighted(cov, .5, (a[..., 3] * 255).astype(np.uint8), .5, 0)); put('mat_highlight', np.where((gy[:, ::2] < .5)[..., None], (1., 1, 1), np.array(pal(ref['iris'][0])[9])), crisp(a[..., 3]) * (1. if ref['iris'][2] == 'tall' else (gy[:, ::2] < .5)))
a = src('src__01.png', 512, 512); gr = a[..., :3].mean(-1, keepdims=True); Y, X = np.mgrid[0:512, 0:512] / 512.; t_ = (X > .505) & (Y < .497); cv_ = Y >= .497
put('mat_mouth', np.where(cv_[..., None], np.array((.40, .105, .125)) * gr / .46 * (.75 + .5 * (Y[..., None] - .5)), np.where(t_[..., None], np.array((.900, .470, .450)) * (gr / .56) ** .6, gr * np.array((1., .99, .985)))), np.ones((512, 512)))
def ell(c, X, Y, rx, ry, col, rot=0): c.save(); c.translate(X, Y); c.rotate(rot); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * pi); c.restore(); c.set_source_rgba(*col); c.fill()
def grad(p0, p1, stops): g = cairo.LinearGradient(*p0, *p1); [g.add_color_stop_rgba(s[0], *s[1:], *((1,) if len(s) == 4 else ())) for s in stops]; return g
al = src('src__02.png', 1024, 512)[..., 3]; s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1024, 512); c = cairo.Context(s)
for k in (0, 1):
    Y, X = np.nonzero(al[:, 512 * k:512 * k + 512] > .5); x0, x1, y0, y1 = X.min() + 512 * k, X.max() + 1 + 512 * k, Y.min(), Y.max() + 1; print('iris', x0, x1, y0, y1); c.save(); c.translate((x0 + x1) / 2, (y0 + y1) / 2); c.scale((x1 - x0) / .96, (y1 - y0) / .96); c.translate(-.5, -.5)
    D1, D2, M1, M2, B1, B2, RG, PU, PI, GL, RM = pal(ref.get('iris2', [ref['iris'][0]] * 2)[k])
    ir0 = ref['iris'][1]; st_ = ref['iris'][2]; c.translate(.5, .5 + (.02 if ir0 < .9 else 0)); c.scale(ir0, ir0); c.translate(-.5, -.5)
    ell(c, .5, .5, .48, .48, (*RM, 1)); c.arc(.5, .5, .425, 0, 2 * pi); c.clip(); c.set_source(grad((0, .08), (0, .62), ((0, *D1), (.55, *D2), (1, *M1)))); c.paint()
    c.move_to(.05, .53); c.curve_to(.16, .47, .20, .585, .30, .555); c.curve_to(.40, .530, .60, .530, .70, .555); c.curve_to(.80, .585, .84, .47, .95, .53); c.line_to(1, 1); c.line_to(0, 1); c.close_path(); c.set_source(grad((0, .50), (0, .92), ((0, *M2), (1, *B1)))); c.fill()
    st_ = ref['iris'][2]; ir_ = ref['iris'][1]
    for i in range(44): t = 2 * pi * (i + .5) / 44 + .05 * math.sin(i * 2.3); l0, l1 = .255, .33 + .055 * math.sin(i * 1.7); c.set_source_rgba(*((*GL, .38) if math.sin(t) > .12 else (*D1, .40))); c.move_to(.5 + l0 * math.cos(t - .02), .5 + l0 * math.sin(t - .02)); c.line_to(.5 + l1 * math.cos(t), .5 + l1 * math.sin(t)); c.line_to(.5 + l0 * math.cos(t + .02), .5 + l0 * math.sin(t + .02)); c.fill()
    MID = np.array(ref['iris'][0])
    if st_ == 'tall': ell(c, .5, .820, .205, .088, (*B2, 1)); ell(c, .5, .480, .150, .205, (*RG, 1)); ell(c, .5, .470, .118, .170, (*PU, 1)); ell(c, .315, .330, .125, .105, (1, 1, 1, 1), -.45); ell(c, .690, .690, .055, .036, (*GL, 1), -.75)
    elif st_ == 'ring': ell(c, .5, .820, .190, .075, (*B2, 1)); ell(c, .5, .505, .235, .250, (*D2, 1)); ell(c, .5, .505, .190, .205, (*M1, 1)); ell(c, .5, .505, .140, .165, (*PU, 1)); ell(c, .335, .335, .115, .095, (1, 1, 1, 1), -.45); ell(c, .670, .690, .050, .034, (*GL, 1), -.75)
    elif st_ == 'dot': ell(c, .5, .5, .47, .47, (.20, .20, .22, 1)); ell(c, .5, .5, .300, .300, (.055, .05, .06, 1)); ell(c, .35, .33, .130, .110, (1, 1, 1, 1), -.45)
    elif st_ == 'glow': ell(c, .5, .5, .48, .48, (.02, .42, .50, 1)); ell(c, .5, .5, .435, .435, (.06, .74, .80, 1)); ell(c, .5, .5, .330, .330, (.25, .93, .96, 1)); ell(c, .5, .5, .235, .250, (.05, .64, .72, 1)); ell(c, .5, .5, .195, .210, (.36, .97, .98, 1)); ell(c, .5, .5, .090, .095, (.92, 1, 1, 1)); ell(c, .315, .310, .085, .070, (1, 1, 1, 1), -.45)
    c.restore()
s.flush(); q = np.frombuffer(s.get_data(), np.uint8).reshape(512, 1024, 4).astype(np.float32) / 255; al = q[..., 3]; rgb = q[..., [2, 1, 0]] / np.maximum(al, 1e-3)[..., None]; rgb[al < .02] = (.070, .035, .090); put('mat_iris', rgb, al)
cv2.imwrite('out/'+cf_n+'_eyes.png', A[..., [2, 1, 0, 3]])
# ---------------- materials: face (opaque), eyes (cut-out), neck
def mk(n, img=None, col=None, cut=False):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
    if img:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.abspath(img), check_existing=False); t.image.name = os.path.basename(img)[:-4]; t.image.pack(); nt.links.new(t.outputs[0], b.inputs['Base Color'])
        if cut: g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .5; nt.links.new(t.outputs[1], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs['Alpha'])
    else: b.inputs['Base Color'].default_value = col
    return m
for p, m in zip(me.polygons, mat):
    if m in cells:
        x0, y0, x1, y1 = cells[m]
        for l in p.loop_indices: u, v = uv[l].uv; uv[l].uv = ((x0 + u * (x1 - x0)) / N, 1 - (y0 + (1 - v) * (y1 - y0)) / N)
[setattr(uv[l], 'uv', ((549.5 + 9 * int(uv[p.loop_start].uv[0]) + 1.5 * (i % 2)) / N, 1 - (26 + 4 * (i // 2)) / N)) for p, m in zip(me.polygons, mat) if m == 'mat_suit' for i, l in reversed(list(enumerate(p.loop_indices)))]
new = [0 if m in ('mat_skin', 'mat_suit') else 1 for m in mat]; me.materials.clear()
for m in list(bpy.data.materials): bpy.data.materials.remove(m)
for i in list(bpy.data.images): bpy.data.images.remove(i)
me.materials.append(mk('mat_face', 'out/'+cf_n+'_face.png')); me.materials.append(mk('mat_eyes', 'out/'+cf_n+'_eyes.png', cut=True)); me.polygons.foreach_set('material_index', new); me.update()
a2 = me.attributes.new('lb', 'BOOLEAN', 'FACE'); a2.data.foreach_set('value', [m in ('mat_lash', 'mat_brow') for m in mat]); at = me.attributes.new('suit', 'BOOLEAN', 'FACE'); at.data.foreach_set('value', [m == 'mat_suit' for m in mat]); bpy.ops.wm.save_as_mainfile(filepath=DD+'painted.blend'); print('PAINTED')
