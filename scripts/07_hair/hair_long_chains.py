# polygonal-anime-modeling / scripts/07_hair/hair_long_chains.py
# Origin: Silver 19 Dec (original file sv/hair_s.py).
# What: Long hair: welded sheet, fringe, locks, back sheet, lining and walls; chains and weights.
# Local imports: parts (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P hair_long_chains.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Silver's hair, from one list: a pole (whorl) at the back of the crown, rings round it, 48 columns. One welded sheet that parts into a fringe of five points,
two long locks in front of the ears and a curtain down the back that ends in eleven points. Lined all over. The curtain and the locks hang on her eight Acc_Hair chains.
Also the head gear: ear pieces, band round the back, two straps over the top, forehead crest."""
import numpy as np, math, pickle, json, sys
from parts import ss, g, D, BN, bi, J, S, wone, orient, vnorm, PARTS, part, tube, orb, frame
CX = .004; C = np.array((CX, -.022, 1.560)); RX, RYF, RYB, RZ = .107, .117, .105, .143
HEADP = np.load('head_pts.npy')
def dome(d): d = np.asarray(d, float); d = d / np.linalg.norm(d); return C + d * (RX, RYF if d[1] < 0 else RYB, RZ)
def ddir(phi, z): dz = (z - C[2]) / RZ; hr = math.sqrt(max(0, 1 - dz * dz)); return np.array((hr * math.sin(D(phi)), -hr * math.cos(D(phi)), dz))
POLE = np.array((0, math.cos(D(66)), math.sin(D(66))))
PH = [0, 9.5, 19, 29, 39, 49, 58, 65, 72, 79, 86] + [86 + 94 * k / 14 for k in range(1, 15)]            # column angles from the front, her left half (0..24)
phi = lambda j: PH[j] if j <= 24 else -PH[48 - j]
rimz = lambda p: 1.632 - .047 * ss(50, 95, abs(p)) - .012 * ss(100, 150, abs(p))
TR = [0, .15, .31, .49, .67, .84, 1.0]                                                                   # rings: 0 is the pole, 6 the rim where the hair leaves the head
def slerp(a, b, t): w = math.acos(np.clip(a @ b, -1, 1)); return (math.sin((1 - t) * w) * a + math.sin(t * w) * b) / math.sin(w)
def dpt(j, r):
    p = phi(j % 48); d1 = ddir(p, rimz(p)); via = ddir(p * .55, 1.56 + RZ * .93)                          # bent through a point further forward, high on the dome
    t = TR[r]; d = slerp(slerp(POLE, via, t), slerp(via, d1, t), t); P = dome(d)
    if j % 48 == 0: P = P + (P - C) / np.linalg.norm(P - C) * (-.004 * ss(.2, .7, t))                   # the parting: the deepest pleat
    return P
# ---- the curtain down the back: a half ellipse behind the line y = y0(z)
TZ = [1.585, 1.54, 1.49, 1.44, 1.38, 1.30, 1.227, 1.15, 1.08, 1.02, .96, .90]
TY0 = [-.022, -.016, .008, .030, .042, .045, .045, .045, .045, .045, .045, .045]; TRX = [.106, .108, .114, .124, .142, .165, .185, .198, .202, .198, .188, .175]; TRY = [.104, .100, .082, .074, .080, .092, .100, .105, .106, .104, .10, .095]; TA = [94, 94, 92, 90, 88, 88, 88, 88, 88, 88, 88, 88]
tb = lambda T, z: float(np.interp(-z, [-q for q in TZ], T))
def surf(u, z, k=1.0): a = D(u * tb(TA, z)); return np.array((CX + k * tb(TRX, z) * math.sin(a), tb(TY0, z) + k * tb(TRY, z) * math.cos(a), z))
uc = lambda j: (180 - PH[j]) / 94 if j <= 24 else -(180 - PH[48 - j]) / 94                              # across the curtain: +1 her left edge, 0 the middle
CZ = [1.545, 1.50, 1.455, 1.405, 1.35, 1.295, 1.24]                                                      # welded rows of the curtain (rows 1..7); below them it parts into points
CPTS = [((10, 12), 1.150), ((12, 14), 1.085), ((14, 17), 1.025), ((17, 20), .975), ((20, 22), 1.005)]    # (columns, height of the tip), her left; mirrored; then the middle one
CPTS = [(list(range(a, b + 1)), z) for (a, b), z in CPTS] + [([22, 23, 24, 25, 26], .945)] + [(list(range(48 - b, 48 - a + 1)), z + .012 * (i % 2)) for i, ((a, b), z) in enumerate([((10, 12), 1.150), ((12, 14), 1.085), ((14, 17), 1.025), ((17, 20), .975), ((20, 22), 1.005)])]
EDGES = sorted({c[0] for c, _ in CPTS} | {c[-1] for c, _ in CPTS})
def cpt(j, r):
    z = CZ[r - 1]; P = surf(uc(j), z)
    if j in EDGES and 10 < j < 38: n = P - (CX, tb(TY0, z), z); P = P - n / np.linalg.norm(n) * .0035 * ss(1.52, 1.30, z)      # pleats: the lines where it will part are pushed in
    return P
def face_y(x, z, r=.009): m = (np.abs(HEADP[:, 0] - x) < r) & (np.abs(HEADP[:, 2] - z) < r); return HEADP[m, 1].min() if m.any() else -.10
def body_y(x, z, r=.016): m = (np.abs(S[:, 0] - x) < r) & (np.abs(S[:, 2] - z) < r); return S[m, 1].min() if m.any() else -.10
LOCKY = -.118; FEEL = 'k30d80g35'; FEELL = 'k30d75g20'; LOCKS = {}
def line(ctrl, s):
    ctrl = np.asarray(ctrl, float); n = len(ctrl) - 1; x = s * n; i = min(int(x), n - 1); t = x - i; p0, p1, p2, p3 = ctrl[max(i - 1, 0)], ctrl[i], ctrl[i + 1], ctrl[min(i + 2, n)]
    return .5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
def build():
    V = []; K = {}; F = []; REG = []; META = {}                                                           # META: per point (column coordinate, v, kind, s along the hang)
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
        return vid(('d', r, j % 48), dpt(j, r), j, vd(r), 'dome')
    regd = lambda j: 'fringe' if (j % 48) < 6 or (j % 48) >= 42 else 'lock' if (j % 48) < 10 or (j % 48) >= 38 else 'back'
    for jc in range(0, 48, 2):
        face([dv(jc, 0), dv(jc + 2, 1), dv(jc, 1)], regd(jc)); face([dv(jc, 1), dv(jc + 2, 1), dv(jc + 2, 2), dv(jc, 2)], regd(jc))
        face([dv(jc, 2), dv(jc + 2, 2), dv(jc + 2, 3), dv(jc + 1, 3)], regd(jc)); face([dv(jc, 2), dv(jc + 1, 3), dv(jc, 3)], regd(jc))          # columns double here: one quad and one triangle a pair
    for j in range(48):
        for r in (3, 4, 5): face([dv(j, r), dv(j + 1, r), dv(j + 1, r + 1), dv(j, r + 1)], regd(j))
    def point(name, cols, top, pos, R, reg, r0=0):
        """a group of columns that runs on from row r0 (ids from top(j)) and closes in one tip at row R"""
        for r in range(r0, R):
            for a, b in zip(cols[:-1], cols[1:]):
                q = []
                for (j, rr) in ((a, r), (b, r), (b, r + 1), (a, r + 1)):
                    s = (rr - r0) / (R - r0)
                    q.append(top(j) if rr == r0 else vid(('t', name), pos(cols[len(cols) // 2], 1.), None, vh(1.) if r0 == 0 else vh(1.), reg, 1.) if rr == R else vid(('h', name, j % 48, rr), pos(j, s), j, vh(s) if r0 == 0 else vh(.6 + .4 * s), reg, s if r0 == 0 else .6 + .4 * s))
                face(q, reg)
    # ---- fringe: a short middle point under the crest, then two a side that frame the face
    def fr(cols, tip, bulge, R=4, sweep=0.):
        jm = cols[len(cols) // 2]; r_c = np.mean([dpt(j, 6) for j in (cols[0], cols[-1])], 0); tip = np.array(tip); mid = (r_c + tip) / 2 + (0, -bulge, 0)
        def pos(j, s):
            c = line([r_c, mid, tip], s); w = (1 - s ** 3.6); o = dpt(j, 6) - r_c; return c + o * w * (1 - .10 * s)
        return pos
    def ftip(x, z, off=.013): return (CX + x, face_y(CX + x, z) - off, z)
    point('fr_mid', [46, 47, 0, 1, 2], lambda j: dv(j, 6), fr([46, 47, 0, 1, 2], ftip(.004, 1.566, .017), .006), 4, 'fringe')
    for sg, nm in ((1, 'l'), (-1, 'r')):
        m = (lambda c, sg=sg: c if sg > 0 else [(48 - j) % 48 for j in c][::-1])
        point('fr2_' + nm, m([2, 3, 4]), lambda j: dv(j, 6), fr(m([2, 3, 4]), ftip(sg * .062, 1.572, .014), .008), 5, 'fringe')
        point('fr3_' + nm, m([4, 5, 6]), lambda j: dv(j, 6), fr(m([4, 5, 6]), ftip(sg * .083, 1.520, .011), .004), 6, 'fringe')
        # ---- the long lock in front of the ear, down to the top of the chest
        cols = m([6, 7, 8, 9, 10]); r_c = np.mean([dpt(j, 6) for j in (cols[0], cols[-1])], 0)
        ctrl = [r_c, (CX + sg * .096, -.060, 1.555), (CX + sg * .093, -.068, 1.505), (CX + sg * .095, -.078, 1.455), (CX + sg * .100, -.094, 1.412), (CX + sg * .105, LOCKY, 1.372)]
        def lpos(j, s, cols=cols, ctrl=ctrl, r_c=r_c): c = line(ctrl, s); o = dpt(j, 6) - r_c; return c + o * (1 - s ** 3.0) * (1 - .22 * ss(.1, .6, s))
        point('lock_' + nm, cols, lambda j: dv(j, 6), lpos, 9, 'lock'); LOCKS[nm] = (lambda s_, ctrl=ctrl: line(ctrl, s_))
    # ---- curtain: welded rows, then the points
    def cv(j, r): return dv(j, 6) if r == 0 else vid(('c', j, r), cpt(j, r), j, vh(.6 * r / 7), 'back', .6 * r / 7)
    for j in range(10, 38):
        for r in range(7): face([cv(j, r), cv(j + 1, r), cv(j + 1, r + 1), cv(j, r + 1)], 'back')
    for n, (cols, zt) in enumerate(CPTS):
        um = (uc(cols[0]) + uc(cols[-1])) / 2
        def pos(j, s, um=um, zt=zt, cols=cols):
            z = CZ[-1] + (zt - CZ[-1]) * s; w = 1 - s ** 2.2; return surf(um * (1 - .03 * s) + (uc(j) - um) * w, z, 1 - .05 * s * s)
        point('back_%d' % n, cols, lambda j: cv(j, 7), pos, 11, 'back', r0=7)
    V = np.array(V); F = orient(V, F, lambda c: c - (CX, -.02, min(c[2], 1.565)))
    # ---- lining: the same sheet a little inside, turned round, with walls on every open edge
    N = vnorm(V, [f if len(f) > 3 else f + f[-1:] for f in F]); n0 = len(V); s_ = np.array([META[i][3] for i in range(n0)]); kd = np.array([META[i][2] == 'dome' for i in range(n0)])
    th = np.where(kd, .012, .0075 * (1 - s_) + .0012); V2 = V - N * th[:, None]; cnt = {}
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]): cnt[(min(a, b), max(a, b))] = cnt.get((min(a, b), max(a, b)), 0) + 1
    FL = [[i + n0 for i in f[::-1]] for f in F]; FW = []
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]):
            if cnt[(min(a, b), max(a, b))] == 1: FW.append([b, a, a + n0, b + n0])
    print('open edges of the outer sheet (all get a wall):', len(FW), '| edges with 3+ faces:', sum(c > 2 for c in cnt.values()))
    # ---- UVs: every column a straight upright strip; the lining one flat colour
    UV = []
    for f in F:
        js = [META[i][0] for i in f]; jr = [j for j in js if j is not None]; base = min(jr); o = []
        for i, j in zip(f, js):
            if j is None: j = np.mean(jr) if max(jr) - min(jr) < 24 else np.mean([q + 48 if q < 24 else q for q in jr])
            jj = j % 48 if max(jr) - min(jr) < 24 else (j % 48 + 48 if j % 48 < 24 else j % 48)
            if max(jr) - min(jr) < 24 and max(jr) >= 48: jj = j
            o.append(((jj + .5) / 51., META[i][1]))
        UV.append(o)
    UV += [[(.992, .5)] * len(f) for f in FL + FW]; REGS = REG + ['lining'] * (len(FL) + len(FW)); FA = F + FL + FW; VA = np.vstack([V, V2])
    # ---- her own chains, made for this hair: seven down the back sheet, one in each lock. The game swings every chain named Acc_Hair_<n>_<feel>_0 .. _tip
    CU = [-.92, -.62, -.31, 0., .31, .62, .92]; ZJ = [1.545, 1.36, 1.18, 1.0, .93]; SJ = [.12, .48, .84, 1.0]; chains = {}
    for n, u in enumerate(CU): chains['Acc_Hair_%d_%s' % (n + 1, FEEL)] = [surf(u, z, .975) for z in ZJ]
    for n, nm in ((8, 'l'), (9, 'r')): chains['Acc_Hair_%d_%s' % (n, FEELL)] = [LOCKS[nm](sj) for sj in SJ]
    names = lambda base, k: ['%s_%s' % (base, 'tip' if i == k - 2 else i) for i in range(k - 1)]
    def along(t):
        """t: place along a chain in joints (0 = first joint). Returns {bone index: weight}, -1 the head; half and half at a joint, one bone alone in the middle of each"""
        i = int(math.floor(t)); f = t - i; o = {}
        if f < .4: k = .5 * (1 - f / .4); o[i - 1] = k; o[i] = 1 - k
        elif f > .6: k = .5 * (f - .6) / .4; o[i + 1] = k; o[i] = 1 - k
        else: o[i] = 1.
        return o
    Wd = {}
    def addw(i, bone, w):
        if w > 0: Wd.setdefault(bone, {}); Wd[bone][i] = Wd[bone].get(i, 0) + w
    for i, P in enumerate(VA):
        jc, v, kind, s = META[i % n0]; z = P[2]
        if kind in ('dome', 'fringe'): addw(i, 'head', 1.); continue
        if kind == 'lock':
            base = [k for k in chains if k.startswith('Acc_Hair_%d_' % (8 if P[0] > CX else 9))][0]; mix = {base: 1.}; t = float(np.interp(s, SJ, range(len(SJ)))) if s >= SJ[0] else -1 + s / SJ[0]; nb = len(SJ)
        else:
            u = math.degrees(math.atan2(P[0] - CX, P[1] - tb(TY0, z))) / tb(TA, z); keys = [k for k in chains if int(k.split('_')[2]) <= 7]
            if u <= CU[0]: mix = {keys[0]: 1.}
            elif u >= CU[-1]: mix = {keys[-1]: 1.}
            else: k = int(np.searchsorted(CU, u)) - 1; q = (u - CU[k]) / (CU[k + 1] - CU[k]); mix = {keys[k]: 1 - q, keys[k + 1]: q}
            t = float(np.interp(-z, [-q for q in ZJ], range(len(ZJ)))) if z <= ZJ[0] else -(z - ZJ[0]) / .05; nb = len(ZJ)
        for bi_, w in along(max(t, -1.)).items():
            bi_ = min(bi_, nb - 2)
            if bi_ < 0: addw(i, 'head', w)
            else:
                for base, m in mix.items(): addw(i, names(base, nb)[min(bi_, nb - 2)], w * m)
    cnt_ = np.zeros(len(VA), int)
    for b_, d in Wd.items():
        for i in d: cnt_[i] += 1
    W = cnt_
    # ---- calm light: normals lean to a round head on the dome, to a plain column lower down
    nt = np.zeros_like(VA); nk = np.zeros(len(VA))
    for i, P in enumerate(VA[:n0]):
        jc, v, kind, s = META[i]; a = P - C if kind in ('dome', 'fringe') else P - (CX, tb(TY0, P[2]) - .03, P[2]); nt[i] = a / np.linalg.norm(a); nk[i] = .85 - .5 * ss(.3, 1., (.985 - v) / .26) if kind == 'dome' else .40
    nt[n0:] = -nt[:n0]; nk[n0:] = .0
    h = dict(V=VA, F=FA, UV=UV, W=Wd, chains=chains, reg=REGS, nt=nt, nk=nk, n0=n0, meta=META); pickle.dump(h, open('hair.pkl', 'wb'))
    q = sum(len(f) == 4 for f in FA); t = sum(len(f) == 3 for f in FA); print('hair: points %d, quads %d, triangles %d -> %d triangles | outer sheet %d quads %d tris | points: fringe 5, locks 2, back %d' % (len(VA), q, t, 2 * q + t, sum(len(f) == 4 for f in F), sum(len(f) == 3 for f in F), len(CPTS)))
    return h
LINES = {0: (1.0, 1.0), 2: (.8, .78), 4: (.8, .78), 6: (.9, .80), 10: (.9, .80), 12: (.8, .74), 14: (.8, .74), 17: (.8, .74), 20: (.8, .74), 22: (.8, .74), 24: (.35, .70), 8: (.35, .70), 15.5: (.3, .66), 18.5: (.3, .66)}
def texture(path='silver_hair.png', Wd=2048, Ht=1024):
    import cv2
    u = (np.arange(Wd) + .5) / Wd; v = 1 - (np.arange(Ht) + .5) / Ht; U, Vv = np.meshgrid(u, v); col = U * 51 - .5; col = np.where(col > 48, col - 48, col); col = np.where(col > 24, 48 - col, col)
    base = np.array((.75, .75, .81)); deep = np.array((.57, .56, .70)); lite = np.array((.90, .90, .95)); ink = np.array((.38, .37, .54))
    k = ss(.55, .05, Vv) * .55 + .12 * g(Vv, .70, .03); Cc = base * (1 - k[..., None]) + deep * k[..., None]; b = .75 * g(Vv, .86, .022) * (.6 + .4 * np.cos(col * 2.1)); Cc = Cc * (1 - b[..., None]) + lite * b[..., None]
    rng = np.random.RandomState(4)
    for x0 in rng.uniform(0, 24, 70): a = .22 * g(col, x0, .07) * ss(.93, .72, Vv); Cc = Cc * (1 - a[..., None]) + deep * a[..., None]
    for x0, (st, top) in LINES.items(): a = st * g(col, x0, .085 + .05 * (1 - Vv)) * ss(top, top - .14, Vv); Cc = Cc * (1 - a[..., None]) + ink * a[..., None]
    Cc[:, int(.984 * Wd):] = deep * .93; cv2.imwrite(path, (np.clip(Cc[..., ::-1], 0, 1) * 255).astype(np.uint8)); return path
def gear():
    """head gear, all on the head bone: ear pieces, band, straps, crest. Returns nothing: adds to PARTS"""
    ex, ey, ez = np.eye(3)
    for sg, nm in ((1, 'l'), (-1, 'r')):
        n_ = np.array((sg * 1., -.10, .04)); n_ /= np.linalg.norm(n_); c = np.array((CX + sg * .1075, -.032, 1.561)); a, b, _ = frame(n_)
        tube('ear_base_' + nm, 'metal', [(c - n_ * .034, a, b, .010, .010), (c - n_ * .030, a, b, .036, .036), (c - n_ * .006, a, b, .0405, .0405)], 'head', n=14, close=(True, False), mirror=False, out=lambda q, c=c, n_=n_: q - (c - n_ * .05))
        orb('ear_' + nm, c, n_, .027, 'head', ring=1.45, h=.50, seg=14)
        for p_ in PARTS[-2:]: p_['mirror'] = False
        # strap over the top, from the crest's upper corner to the back of the crown
        R = []
        for t in np.linspace(0, 1, 13):
            el = 47 + 66 * t; x = sg * (.033 + .020 * t); d = np.array((x / RX, -math.cos(D(el)), math.sin(D(el)))); d[1:] *= math.sqrt(max(1e-6, 1 - d[0] ** 2)); P = dome(d); n2 = (P - C) / np.array((RX, RYF if d[1] < 0 else RYB, RZ)) ** 2; n2 /= np.linalg.norm(n2)
            tg = np.cross(ex, n2); tg /= np.linalg.norm(tg); sd = np.cross(n2, tg); k = 1 - ss(.88, 1., t) * .9; R.append((P + n2 * (.0025 - .006 * ss(.85, 1, t)), sd, n2, .0052 * k, .0028 * k, 3.0))
        tube('strap_' + nm, 'metal', R, 'head', n=6, close=(True, True), mirror=False)
    R = []
    for u in np.linspace(-1, 1, 25):
        z = 1.556; P = surf(u * .955, z); P2 = surf(u * .955 + .01, z); tg = P2 - P; tg /= np.linalg.norm(tg); n2 = np.cross(tg, ez); n2 /= np.linalg.norm(n2)
        if n2 @ (P - (CX, -.02, z)) < 0: n2 = -n2
        R.append((P + n2 * .0045, n2, ez, .0032, .0085, 3.5))
    tube('band', 'metal', R, 'head', n=6, close=(True, True), mirror=False)
    # crest: a silver frame with a red stone, point down, standing a little off the fringe
    cor = [np.array((CX - .036, 1.664)), np.array((CX + .036, 1.664)), np.array((CX, 1.600))]; out2 = []
    for a_, b_ in zip(cor, cor[1:] + cor[:1]): out2 += [a_ + (b_ - a_) * t for t in (0, .25, .5, .75)]
    cen = np.mean(cor, 0)
    def lift(p, off):
        d = ddir(math.degrees(math.asin(np.clip((p[0] - CX) / (RX * .93), -1, 1))), max(p[1], 1.62)); P = dome(d); n2 = (P - C); n2 /= np.linalg.norm(n2); P = P + n2 * off
        P[2] = p[1]; P[1] -= .010 * ss(1.635, 1.60, p[1]); return P
    rings = [(1.0, .001), (1.0, .0075), (.70, .0080), (.66, .0065), (.34, .0105)]; V = []; F = []; KD = []
    for sc, off in rings: V += [lift(cen + (p - cen) * sc, off) for p in out2]
    V.append(lift(cen, .0125)); n = 12
    for r in range(4):
        for i in range(n): F.append([r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i])
    for i in range(n): F.append([4 * n + i, 4 * n + (i + 1) % n, 5 * n])
    V.append(lift(cen, .0005)); FB = [[5 * n + 1, (i + 1) % n, i] for i in range(n)]
    V = np.array(V); c3 = V[:24].mean(0); F = orient(V, F[:n], lambda c: c - c3) + orient(V, F[n:], lambda c: c - C) + orient(V, FB, lambda c: C - c)
    for nm, kd, ff in (('crest_frame', 'metal', F[:2 * n] + F[5 * n:]), ('crest_stone', 'orb', F[2 * n:5 * n])):
        us = sorted({i for f in ff for i in f}); ix = {v: k for k, v in enumerate(us)}; part(nm, kd, V[us], [[ix[i] for i in f] for f in ff], wone(len(us), head=1), mirror=False)
if __name__ == '__main__':
    h = build(); texture(); print('chains', {k: len(v) for k, v in h['chains'].items()})
