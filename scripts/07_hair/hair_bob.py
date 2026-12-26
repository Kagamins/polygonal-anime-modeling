# polygonal-anime-modeling / scripts/07_hair/hair_bob.py
# Origin: Cyber Agent 19 Dec (original file ca/hair_ca.py).
# What: Short bob: side parting, 4-point fringe, welded bob of 9 points, 5 short chains.
# Local imports: parts (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P hair_bob.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Cyber Agent's silver bob, from one list: a pole (whorl) at the back of the crown, rings round it, 48 columns.
A side parting on her right; a fringe of four points swept across the forehead to her left cheek; the rest one welded bell
down to the bob line (a little longer at the front sides, shorter at the nape) that parts into nine points over its last rows.
Lined, walled. Five short chains swing the bob; the fringe stays on the head. Head gear (ear pods) is in cyber.py."""
import numpy as np, math, pickle
from parts import ss, g, D, BN, bi, J, S, wone, orient, vnorm
CX = .004; C = np.array((CX, -.030, 1.572)); RX, RYF, RYB, RZ = .105, .120, .108, .146
HEADP = np.load('head_pts.npy')
PP = -25.0                                   # the parting, degrees from the front (negative: her right)
NC = 48; PHI = [PP + 360. * j / NC for j in range(NC)]
wrap = lambda a: (a + 180) % 360 - 180
phi = lambda j: wrap(PHI[j % NC])
def dome(d): d = np.asarray(d, float); d = d / np.linalg.norm(d); return C + d * (RX, RYF if d[1] < 0 else RYB, RZ)
def ddir(p, z): dz = np.clip((z - C[2]) / RZ, -1, 1); hr = math.sqrt(max(0, 1 - dz * dz)); return np.array((hr * math.sin(D(p)), -hr * math.cos(D(p)), dz))
POLE = np.array((0, math.cos(D(64)), math.sin(D(64))))
rimz = lambda p: 1.640 - .040 * ss(35, 85, abs(p)) - .028 * ss(95, 160, abs(p))
TR = [0, .15, .31, .49, .67, .84, 1.0]
def slerp(a, b, t): w = math.acos(np.clip(a @ b, -1, 1)); return a if w < 1e-6 else (math.sin((1 - t) * w) * a + math.sin(t * w) * b) / math.sin(w)
def dpt(j, r):
    p = phi(j); rel = wrap(p - PP); d1 = ddir(p, rimz(p)); via = ddir(PP + rel * .55, C[2] + RZ * .92)
    t = TR[r]; d = slerp(slerp(POLE, via, t), slerp(via, d1, t), t); P = dome(d)
    if j % NC == 0: P = P - (P - C) / np.linalg.norm(P - C) * .004 * ss(.2, .7, t)          # the parting: the deepest pleat
    return P
# ---- the bob below the rim: a ring round the head at each height
BZ = [1.62, 1.58, 1.54, 1.50, 1.47]; BRX = [.110, .116, .118, .114, .106]; BRB = [.110, .112, .110, .102, .092]; BRF = [.118, .122, .124, .120, .112]
bt = lambda T, z: float(np.interp(-z, [-q for q in BZ], T))
YC = -.034
def ring(p, z, k=1.0):
    s_, c_ = math.sin(D(p)), math.cos(D(p)); ry = bt(BRF, z) if c_ > 0 else bt(BRB, z); return np.array((CX + k * bt(BRX, z) * s_, YC - k * ry * c_, z))
zb = lambda p: 1.468 + .036 * ss(95, 170, abs(p)) - .006 * ss(40, 75, abs(p))       # the bob line: longest at the front sides, shortest at the nape
def face_y(x, z, r=.009): m = (np.abs(HEADP[:, 0] - x) < r) & (np.abs(HEADP[:, 2] - z) < r); return HEADP[m, 1].min() if m.any() else -.10
def line(ctrl, s):
    ctrl = np.asarray(ctrl, float); n = len(ctrl) - 1; x = s * n; i = min(int(x), n - 1); t = x - i; p0, p1, p2, p3 = ctrl[max(i - 1, 0)], ctrl[i], ctrl[i + 1], ctrl[min(i + 2, n)]
    return .5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
FRINGE = 12                                   # columns 0..12 from the parting towards her left are the fringe
BOBROWS = [.10, .26, .44, .62, .80, 1.0]      # along the bob, 0 at the rim; it parts into points after .62
PARTAT = 3
FEEL = 'k60d80g10'
def build():
    V = []; K = {}; F = []; REG = []; META = {}
    def vid(key, P, jc, v, kind, s=0.):
        if key not in K: K[key] = len(V); V.append(np.asarray(P, float)); META[K[key]] = (jc, v, kind, s)
        return K[key]
    def face(ids, reg):
        ids = [i for n, i in enumerate(ids) if i != ids[n - 1]]
        if len(ids) >= 3: F.append(ids); REG.append(reg)
    vd = lambda r: .985 - .26 * TR[r]; vh = lambda s: .725 - .675 * s
    def dv(j, r):
        if r == 0: return vid(('p',), dome(POLE), None, .985, 'dome')
        if r <= 2: j = j - j % 2
        return vid(('d', r, j % NC), dpt(j, r), j, vd(r), 'dome')
    regd = lambda j: 'fringe' if 0 <= (j % NC) < FRINGE else 'bob'
    for jc in range(0, NC, 2):
        face([dv(jc, 0), dv(jc + 2, 1), dv(jc, 1)], regd(jc)); face([dv(jc, 1), dv(jc + 2, 1), dv(jc + 2, 2), dv(jc, 2)], regd(jc))
        face([dv(jc, 2), dv(jc + 2, 2), dv(jc + 2, 3), dv(jc + 1, 3)], regd(jc)); face([dv(jc, 2), dv(jc + 1, 3), dv(jc, 3)], regd(jc))
    for j in range(NC):
        for r in (3, 4, 5): face([dv(j, r), dv(j + 1, r), dv(j + 1, r + 1), dv(j, r + 1)], regd(j))
    # ---- the bob: from the rim down, welded, then points of 4 columns with level tips
    def bp(j, s):
        p = phi(j); z0 = rimz(p); z1 = zb(p); z = z0 + (z1 - z0) * s; w = ss(0, .30, s)
        P = dpt(j, 6) * (1 - w) + ring(p, z, 1 + .03 * math.sin(math.pi * min(1, s * 1.3)) - .05 * ss(.75, 1, s)) * w
        if j % 4 == 0 and FRINGE < (j % NC) or j % NC == 0: P = P - (P - np.array((CX, YC, P[2]))) * .03 * ss(.1, .6, s) * ss(1.0, .7, s) * (j % NC != 0)   # pleats where points part
        return P
    bobcols = list(range(FRINGE, NC + 1))                  # 12 .. 48 (48 is the parting again, on her right)
    def bv(j, r, grp=None):
        s = BOBROWS[r]; key = ('b', j % NC, r) if r <= PARTAT else ('b', j % NC, r, grp); return vid(key, bp(j, s), j, vh(.15 + .85 * s), 'bob', s)
    for j in bobcols[:-1]:
        face([dv(j, 6), dv(j + 1, 6), bv(j + 1, 0), bv(j, 0)], 'bob')
        for r in range(PARTAT): face([bv(j, r), bv(j + 1, r), bv(j + 1, r + 1), bv(j, r + 1)], 'bob')
    groups = [bobcols[i:i + 5] for i in range(0, len(bobcols) - 1, 4)]
    for gi, cols in enumerate(groups):
        jm = cols[len(cols) // 2]; tipz = zb(phi(jm)); 
        for r in range(PARTAT, len(BOBROWS) - 1):
            for a, b in zip(cols[:-1], cols[1:]):
                q = []
                for (j, rr) in ((a, r), (b, r), (b, r + 1), (a, r + 1)):
                    if rr == len(BOBROWS) - 1:
                        q.append(vid(('bt', gi), bp(jm, 1.0) + (0, 0, -.004), jm, vh(1.), 'bob', 1.))
                    else:
                        P = bp(j, BOBROWS[rr]); 
                        if rr > PARTAT: m_ = bp(jm, BOBROWS[rr]); P = m_ + (P - m_) * (1 - ss(PARTAT, len(BOBROWS) - 1, rr) ** 1.6)
                        key = ('b', j % NC, rr) if rr <= PARTAT else ('b', j % NC, rr, gi); q.append(vid(key, P, j, vh(.15 + .85 * BOBROWS[rr]), 'bob', BOBROWS[rr]))
                face(q, 'bob')
    # ---- the fringe: four points swept from the parting across the forehead to her left cheek
    FG = [[0, 1, 2, 3], [3, 4, 5, 6], [6, 7, 8, 9], [9, 10, 11, 12]]
    TIPS = [(-.012, 1.588), (.026, 1.566), (.058, 1.536), (.084, 1.502)]
    for gi, (cols, (tx, tz)) in enumerate(zip(FG, TIPS)):
        rc = np.mean([dpt(j, 6) for j in (cols[0], cols[-1])], 0); tip = np.array((CX + tx, face_y(CX + tx, tz) - .014, tz))
        mid = (rc + tip) / 2 + np.array((.0, -.010, .006)); R = 5
        for r in range(R):
            for a, b in zip(cols[:-1], cols[1:]):
                q = []
                for (j, rr) in ((a, r), (b, r), (b, r + 1), (a, r + 1)):
                    s = rr / R
                    if rr == 0: q.append(dv(j, 6))
                    elif rr == R: q.append(vid(('ft', gi), tip, cols[1], vh(1.), 'fringe', 1.))
                    else:
                        c = line([rc, mid, tip], s); o = dpt(j, 6) - rc; P = c + o * (1 - s ** 3.4) * (1 + .15 * s)
                        fy = face_y(P[0], P[2]); P[1] = min(P[1], fy - .012) if P[2] < 1.62 else P[1]
                        q.append(vid(('f', gi, j, rr), P, j, vh(s), 'fringe', s))
                face(q, 'fringe')
    V = np.array(V); F = orient(V, F, lambda c: c - (CX, YC, min(c[2], 1.575)))
    # ---- lining and walls
    N = vnorm(V, [f if len(f) > 3 else f + f[-1:] for f in F]); n0 = len(V); s_ = np.array([META[i][3] for i in range(n0)]); kd = np.array([META[i][2] == 'dome' for i in range(n0)])
    th = np.where(kd, .011, .007 * (1 - s_) + .0015); V2 = V - N * th[:, None]; cnt = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]): cnt[(min(a, b), max(a, b))] = cnt.get((min(a, b), max(a, b)), 0) + 1
    FL = [[i + n0 for i in f[::-1]] for f in F]; FW = [[b, a, a + n0, b + n0] for f in F for a, b in zip(f, f[1:] + f[:1]) if cnt[(min(a, b), max(a, b))] == 1]
    print('open edges of the outer sheet (all get a wall):', len(FW), '| edges with 3+ faces:', sum(c > 2 for c in cnt.values()))
    # ---- UVs: columns as upright strips
    UV = []
    for f in F:
        js = [META[i][0] for i in f]; jr = [j for j in js if j is not None]; o = []
        jr2 = [(j % NC) for j in jr]; spread = max(jr2) - min(jr2) > 24
        for i, j in zip(f, js):
            jj = np.mean(jr2) if j is None else j % NC
            if spread and jj < 24: jj += NC
            o.append(((jj + .5) / (NC + 3.), META[i][1]))
        UV.append(o)
    UV += [[(.992, .5)] * len(f) for f in FL + FW]; REGS = REG + ['lining'] * (len(FL) + len(FW)); FA = F + FL + FW; VA = np.vstack([V, V2])
    # ---- five short chains: back, back-left, back-right, left, right; two bones each
    CP = [180, 130, -130, 80, -80]; chains = {}
    for n, p in enumerate(CP): chains['Acc_Hair_%d_%s' % (n + 1, FEEL)] = [ring(p, z, .80) for z in (1.600, 1.535, 1.470)]
    keys = list(chains); W = {}
    def addw(i, b, w):
        if w > 1e-3: W.setdefault(b, {}); W[b][i] = W[b].get(i, 0) + w
    for i, P in enumerate(VA):
        jc, v, kind, s = META[i % n0]
        if kind != 'bob': addw(i, 'head', 1.); continue
        p = math.degrees(math.atan2(P[0] - CX, -(P[1] - YC))); ds = [abs(wrap(p - c)) for c in CP]; o = np.argsort(ds)[:2]; a, b = ds[o[0]], ds[o[1]]; q = a / (a + b + 1e-9); q = q * q * (3 - 2 * q)
        mix = {keys[o[0]]: 1 - q, keys[o[1]]: q}; z = P[2]
        h = float(ss(1.575, 1.615, z)); t = float(np.interp(-z, [-1.60, -1.535, -1.47], [0, 1, 2]))
        addw(i, 'head', h)
        for base, m in mix.items():
            w1 = float(ss(.55, 1.35, t)); addw(i, base + '_0', m * (1 - h) * (1 - w1)); addw(i, base + '_tip', m * (1 - h) * w1)
    nt = np.zeros_like(VA); nk = np.zeros(len(VA))
    for i, P in enumerate(VA[:n0]):
        jc, v, kind, s = META[i]; a = P - C if kind in ('dome', 'fringe') else P - (CX, YC, P[2] + .05); nt[i] = a / np.linalg.norm(a); nk[i] = .85 - .5 * ss(.3, 1., (.985 - v) / .26) if kind == 'dome' else .45
    nt[n0:] = -nt[:n0]
    h = dict(V=VA, F=FA, UV=UV, W=W, chains=chains, reg=REGS, nt=nt, nk=nk, n0=n0, meta=META); pickle.dump(h, open('hair.pkl', 'wb'))
    q = sum(len(f) == 4 for f in FA); t = sum(len(f) == 3 for f in FA)
    print('hair: points %d, quads %d, triangles %d -> %d triangles | outer sheet %d quads %d tris | points: fringe 4, bob %d' % (len(VA), q, t, 2 * q + t, sum(len(f) == 4 for f in F), sum(len(f) == 3 for f in F), len(groups)))
    return h
LINES = {0: (1.0, 1.0), 3: (.8, .80), 6: (.8, .78), 9: (.8, .76), 12: (.9, .80), 16: (.6, .66), 20: (.6, .66), 24: (.6, .66), 28: (.6, .66), 32: (.6, .66), 36: (.6, .66), 40: (.6, .66), 44: (.6, .66)}
def texture(path='ca_hair.png', Wd=2048, Ht=1024):
    import cv2
    u = (np.arange(Wd) + .5) / Wd; v = 1 - (np.arange(Ht) + .5) / Ht; U, Vv = np.meshgrid(u, v); col = U * (NC + 3.) - .5; col = np.where(col > NC, col - NC, col)
    base = np.array((.77, .77, .82)); deep = np.array((.58, .58, .70)); lite = np.array((.92, .92, .96)); ink = np.array((.40, .40, .55))
    k = ss(.55, .05, Vv) * .45 + .12 * g(Vv, .70, .03); Cc = base * (1 - k[..., None]) + deep * k[..., None]; b = .75 * g(Vv, .86, .022) * (.6 + .4 * np.cos(col * 2.1)); Cc = Cc * (1 - b[..., None]) + lite * b[..., None]
    rng = np.random.RandomState(7)
    for x0 in rng.uniform(0, NC, 90): a = .2 * g(col, x0, .07) * ss(.93, .72, Vv); Cc = Cc * (1 - a[..., None]) + deep * a[..., None]
    for x0, (st, top) in LINES.items(): a = st * g(col, x0, .085 + .05 * (1 - Vv)) * ss(top, top - .14, Vv); Cc = Cc * (1 - a[..., None]) + ink * a[..., None]
    Cc[:, int(.984 * Wd):] = deep * .93; cv2.imwrite(path, (np.clip(Cc[..., ::-1], 0, 1) * 255).astype(np.uint8)); return path
if __name__ == '__main__':
    h = build(); texture(); print('chains', {k: len(v) for k, v in h['chains'].items()})
