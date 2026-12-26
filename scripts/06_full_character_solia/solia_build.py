# polygonal-anime-modeling / scripts/06_full_character_solia/solia_build.py
# Origin: Solia v1-v4 (original file sol5/solia_build.py).
# What: Full hand-built character: surfaces from the sheet, body, armour plates, gloves with fingers and thumb, shoes. Uses polykit.
# Local imports: polykit (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P solia_build.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

import sys, math, numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from polykit import *
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator, PchipInterpolator
S_ = 1.75 / 942                                   # metres per concept pixel
Z = lambda py: (988 - py) * S_
X = lambda dx: dx * S_
D = math.radians
RED, BLK, GRY, SKIN, HAIR = 'mat_armor', 'mat_suit', 'mat_rubber', 'mat_skin', 'mat_hair'

# ------------------------------------------------------------------ surfaces (metres, read off the sheet)
BC = np.array([.0665, 1.302]); 
def bust(p, u):
    if p[1] < .02:
        d = ((abs(p[0]) - BC[0]) / .064) ** 2 + ((p[2] - BC[1]) / (.060 if p[2] < BC[1] else .072)) ** 2
        if d < 1: p = p.copy(); p[1] -= .050 * (1 - d) ** .62 * (1 - sstep(-.050, .016, p[1]))
    return p
TOR = [(.90,.160,-.062,.104),(.955,.168,-.073,.118),(.985,.1645,-.077,.122),(1.02,.154,-.078,.122),(1.055,.140,-.075,.112),(1.09,.118,-.071,.090),
       (1.12,.100,-.069,.070),(1.15,.0915,-.069,.060),(1.18,.0915,-.071,.061),(1.205,.098,-.072,.071),(1.235,.108,-.074,.086),(1.265,.1145,-.076,.096),
       (1.30,.119,-.074,.103),(1.335,.125,-.063,.107),(1.365,.124,-.048,.107),(1.395,.112,-.034,.102),(1.425,.080,-.018,.093),(1.445,.050,-.004,.083),(1.46,.0385,.003,.0785),(1.49,.035,.001,.072)]
T  = Loft([(z, -w, w, f, b) for z, w, f, b in TOR], extra=bust)          # body
T0 = Loft([(z, -w, w, f, b) for z, w, f, b in TOR])                      # body without the bust
LEG = [(.93,.004,.1735,-.068,.110),(.90,.005,.180,-.070,.108),(.86,.009,.186,-.072,.104),(.80,.013,.184,-.072,.100),(.74,.021,.180,-.067,.094),(.68,.034,.172,-.058,.086),(.64,.048,.166,-.044,.078),
       (.605,.060,.165,-.036,.074),(.571,.061,.167,-.034,.076),(.54,.058,.174,-.032,.086),(.50,.052,.188,-.032,.103),(.45,.052,.203,-.030,.117),(.40,.060,.200,-.026,.117),(.34,.079,.191,-.016,.107),
       (.28,.094,.188,-.008,.094),(.22,.099,.189,-.002,.087),(.16,.100,.189,.000,.085),(.10,.105,.195,-.01,.09)]
L = Loft(LEG)
ARM = [(.14,.052,1.383,.050,.046),(.17,.052,1.382,.043,.041),(.20,.052,1.381,.040,.0385),(.225,.052,1.380,.0375,.0365),(.29,.052,1.378,.0355,.0345),(.34,.053,1.377,.0325,.0325),(.36,.053,1.377,.032,.032),(.39,.054,1.378,.040,.040),
       (.43,.055,1.379,.044,.046),(.48,.056,1.381,.038,.038),(.53,.057,1.383,.034,.034),(.575,.057,1.385,.033,.030)]
A = Arm(ARM)
W1 = lambda *rows: rows
def chain(p3, axis, joints):                      # joints: (value, halfblend, bone_before, bone_after)
    w = {joints[0][2]: 1.0}
    for v, h, a, b in joints:
        k = sstep(v - h, v + h, axis(p3))
        if k > 0: w = {q: x * (1 - k) for q, x in w.items()}; w[b] = w.get(b, 0) + k
    return {q: x for q, x in w.items() if x > .004}
wtorso = lambda p: chain(p, lambda q: q[2], [(1.095,.035,'pelvis','spine_01'),(1.175,.035,'spine_01','spine_02'),(1.245,.035,'spine_02','spine_03'),(1.452,.022,'spine_03','neck_01'),(1.50,.02,'neck_01','head')])
wleg = lambda p: chain(p, lambda q: -q[2], [(-.945,.06,'pelvis','thigh_l'),(-.571,.05,'thigh_l','calf_l'),(-.14,.03,'calf_l','foot_l')])
warm = lambda p: chain(p, lambda q: q[0], [(.095,.03,'spine_03','clavicle_l'),(.15,.035,'clavicle_l','upperarm_l'),(.359,.03,'upperarm_l','lowerarm_l'),(.565,.02,'lowerarm_l','hand_l')])
def wbody(p):
    if p[0] > .07 and p[2] > 1.3:
        k = sstep(.075, .13, p[0]) ; a, b = wtorso(p), warm(p); w = {q: x * (1 - k) for q, x in a.items()}
        for q, x in b.items(): w[q] = w.get(q, 0) + x * k
        return w
    if p[2] < 1.0:
        a = wtorso(p); b = wleg(p); k = max(sstep(.02, .07, p[0]), 1 - sstep(.855, .900, p[2])); w = {q: x * (1 - k) for q, x in a.items()}
        for q, x in b.items(): w[q] = w.get(q, 0) + x * k
        return w
    return wtorso(p)

# ------------------------------------------------------------------ one connected body cage (all quads)
def body(M):
    th = [D(a) for a in (0,15,32,50,70,90,110,130,148,165,180)]; nc = len(th)
    zs = [.955,.985,1.02,1.055,1.09,1.12,1.15,1.18,1.205,1.235,1.265,1.30,1.335,1.365,1.395,1.425,1.445,1.458]
    V, idx = [], {}
    for j, z in enumerate(zs):
        for c, u in enumerate(th):
            p = T0(u, z); p[0] = 0 if c in (0, nc - 1) else p[0]; idx[j, c] = len(V); V.append(p)
    F, Ms = [], []; c0, c1, r0, r1 = 3, 7, 12, 15
    for j in range(len(zs) - 1):
        for c in range(nc - 1):
            if r0 <= j < r1 and c0 <= c < c1: continue
            F.append((idx[j, c], idx[j, c + 1], idx[j + 1, c + 1], idx[j + 1, c])); Ms.append(SKIN if (1.085 if c >= 3 else 1.01) < zs[j] < 1.22 else BLK)
    def tube(ring0, S, sec, n_blend, angle, mat):
        nonlocal V
        n = len(ring0); a0 = np.unwrap([angle(V[i]) for i in ring0]); d = 1 if a0[-1] > a0[0] else -1
        uni = np.array([a0.mean() - d * pi * (n - 1) / n + d * 2 * pi * i / n for i in range(n)]); prev = ring0
        for k, s in enumerate(sec):
            f = min(1, (k + 1) / n_blend); cur = []
            for i in range(n): cur.append(len(V)); V.append(S(a0[i] * (1 - f) + uni[i] * f, s))
            for i in range(n): F.append((prev[i], cur[i], cur[(i + 1) % n], prev[(i + 1) % n])); Ms.append(mat(s))
            prev = cur
    hole = [idx[r0, c] for c in range(c0, c1)] + [idx[r, c1] for r in range(r0, r1)] + [idx[r1, c] for c in range(c1, c0, -1)] + [idx[r, c0] for r in range(r1, r0, -1)]
    tube(hole, A, [.145,.165,.19,.222,.26,.30,.333,.359,.385,.43,.48,.53,.575], 3, lambda p: math.atan2(p[2] - 1.383, -(p[1] - .052)), lambda s: SKIN if .225 < s < .345 else BLK)
    cr = []
    for y, z in ((.066,.905),(.02,.888),(-.030,.905)): cr.append(len(V)); V.append(np.array([0, y, z]))
    lr = [idx[0, c] for c in range(nc)] + cr
    tube(lr, L, [.925,.895,.86,.80,.74,.68,.635,.60,.571,.542,.505,.45,.40,.34,.28,.22,.16], 4, lambda p: math.atan2(p[0] - .095, -(p[1] - .018)), lambda s: BLK)
    cen = lambda c: (c - np.array([.10, .02, c[2]])) if c[2] < .93 else (c - np.array([c[0], .052, 1.383]) if c[0] > .15 else c - np.array([0, .015, c[2]]))
    uv = []
    for p in V: uv.append((math.atan2(p[0], -p[1] + .02) * .12, p[2]))
    # orient per face (tubes differ)
    for k, f in enumerate(F):
        q = [V[i] for i in f]; c = sum(q) / 4; n = np.cross(q[2] - q[0], q[3] - q[1])
        if np.dot(n, cen(c)) < 0: F[k] = tuple(reversed(f))
    nb = {}                                                    # ease shoulder and hip into the trunk
    for f in F:
        for i in range(4): nb.setdefault(f[i], set()).update((f[i - 1], f[(i + 1) % 4]))
    for _ in range(3):
        V2 = [p.copy() for p in V]
        for i, p in enumerate(V):
            k = max(sstep(.84, .88, p[2]) * (1 - sstep(.97, 1.0, p[2])), sstep(1.31, 1.34, p[2]) * sstep(.085, .10, abs(p[0])) * (1 - sstep(.18, .22, abs(p[0])))) * .55
            if k > 0 and len(nb.get(i, ())) >= 4 and p[0] > 1e-4: V2[i] = p * (1 - k) + np.mean([V[j] for j in nb[i]], 0) * k
        V = V2
    M.add(V, F, Ms, wbody, None)

# ------------------------------------------------------------------ armour
def t_(dx, py, back=False): z = Z(py); return (T.ux(X(dx), z, back), z)
def torso_armour(M):
    sp3 = 'spine_03'; k = dict(ref=None)
    # breast plates: inner + outer, with a gap that reads as the panel line
    plate(M, T, [t_(40,251),t_(57,250),t_(65,273)], [t_(65,273),t_(49,286),t_(44,300),t_(35,316)], [t_(7,301),t_(20,310),t_(35,316)], [t_(40,251),t_(35,267),t_(21,277),t_(9,291),t_(7,301)], 6, 7, RED, sp3, h=.010)
    plate(M, T, [t_(51,287.5),t_(66,275.5)], [t_(66,275.5),t_(66,288),(D(62),Z(300)),(D(58),Z(310))], [t_(37,317),t_(47,316),(D(58),Z(310))], [t_(51,287.5),t_(46,301),t_(37,317)], 4, 5, RED, sp3, h=.0085)
    plate(M, T, [(D(94),Z(280)),(D(101.5),Z(285))], [(D(101.5),Z(285)),(D(102),Z(297))], [(D(64),Z(308)),(D(84),Z(302.5)),(D(102),Z(297))], [(D(94),Z(280)),(D(94),Z(291)),(D(67),Z(302.5)),(D(64),Z(308))], 4, 3, RED, sp3, h=.0080, bev=.0025)
    # raised black trim along the neckline
    path = [(41,239),(34.5,262),(33,267),(19,276),(8,288),(0,294)]
    for a, b in zip(path[:-1], path[1:]): pass
    tr = [t_(*p) for p in path]; tr2 = [t_(*p) for p in [(34,239),(29.5,261),(28,264),(14,272.5),(4.5,284),(0,287)]]
    plate(M, T, [tr2[0], tr[0]], tr, [tr2[-1], (tr[-1][0] + 1e-4, tr[-1][1])], tr2, 1, 10, GRY, sp3, h=.0075, bev=.002, sym='bottom')
    plate(M, T, [t_(40,238),t_(57.5,237)], [t_(57.5,237),t_(57.5,249)], [t_(41,250),t_(57.5,249)], [t_(40,238),t_(41,250)], 2, 1, GRY, sp3, h=.011, bev=.002)
    # bodice under the bust, wraps to the back plates
    side = D(100)
    plate(M, T, [(0,Z(303)),t_(8,304),t_(20,313),t_(37,320),(D(62),Z(312)),(side,Z(300))], [(side,Z(300)),(side,Z(341))], [(0,Z(333)),t_(20,333),t_(28,345),t_(48,346),(D(70),Z(342)),(side,Z(341))], [(0,Z(303)),(0,Z(333))], 12, 4, RED, sp3, h=.008, sym='left')
    plate(M, T0, [(0,Z(323.5)),t_(15,323.5)], [t_(15,323.5),t_(18.5,334)], [(0,Z(334)),t_(18.5,334)], [(0,Z(323.5)),(0,Z(334))], 3, 1, GRY, sp3, h=.0135, bev=.002, base=.004, sym='left')
    plate(M, T, [t_(35,322),(D(58),Z(320)),(D(125),Z(318))], [(D(125),Z(318)),(D(125),Z(334))], [t_(37,338),(D(60),Z(338)),(D(125),Z(334))], [t_(35,322),t_(37,338)], 9, 2, GRY, sp3, h=.0175, bev=.003, base=.003)
    # collar pendant
    Pd = Fn(lambda u, v: (u, T0(0, v)[1] * 1.0 - .006 + 3.2 * u * u, v))
    plate(M, Pd, [(0,Z(220)),(X(12),Z(220)),(X(14.5),Z(229))], [(X(14.5),Z(229)),(X(8),Z(249))], [(0,Z(249)),(X(8),Z(249))], [(0,Z(220)),(0,Z(249))], 3, 4, RED, sp3, h=.011, bev=.003, sym='left')
    # back plates
    b_ = lambda dx, py: t_(dx, py, True)
    plate(M, T, [b_(20,209),b_(40,206),b_(56,214)], [b_(56,214),b_(60,240),b_(67,262),(D(108),Z(285)),(D(103),Z(298))], [b_(17,300),b_(38,303),b_(58,302),(D(103),Z(298))], [b_(20,209),b_(13,232),b_(10,248),b_(17,262),b_(17,300)], 6, 10, RED, sp3, h=.010)
    plate(M, T, [(D(103.5),Z(301)),b_(58,305),b_(17,303)][::-1], [(D(103.5),Z(301)),(D(103.5),Z(341))], [b_(16,342),b_(40,342),(D(103.5),Z(341))], [b_(17,303),b_(16,342)], 6, 3, RED, sp3, h=.009)
    plate(M, T, [b_(20,320),b_(50,320),(D(126),Z(318))], [(D(126),Z(318)),(D(126),Z(334))], [b_(21,336),b_(50,336),(D(126),Z(334))], [b_(20,320),b_(21,336)], 4, 2, GRY, sp3, h=.0175, base=.003)
    plate(M, T, [b_(33,245),b_(38,245)], [b_(38,245),b_(46,262),b_(46,276),b_(38,288)], [b_(32,288),b_(38,288)], [b_(33,245),b_(27,262),b_(27,276),b_(32,288)], 2, 5, GRY, sp3, h=.0145, bev=.0035, base=.003)
    # shoulder strap: ribbon over the shoulder
    P = [(X(48),-.052,Z(237)),(X(48.5),-.036,Z(222)),(X(48),-.008,Z(211)),(X(47.5),.030,Z(206)),(X(47),.068,Z(207)),(X(46),.098,Z(217))]
    rib(M, P, X(8.5), .011, RED, sp3, 8, up=lambda p: np.array([.0, p[1] - .03, .09]))
    # collar shell, open at the throat
    C = Loft([(Z(236),-.056,.056,-.030,.088,2.2),(Z(222),-.062,.062,-.036,.094,2.2),(Z(210),-.068,.068,-.036,.104,2.2),(Z(196),-.075,.075,-.036,.112,2.2)])
    c_ = lambda dx, py: (C.ux(X(dx), Z(py)), Z(py))
    for sg in (1,):
        plate(M, C, [c_(25,203),c_(34,198),(D(90),Z(199)),(D(180),Z(194))], [(D(180),Z(194)),(D(180),Z(232))], [c_(15,231),(D(55),Z(234)),(D(110),Z(232)),(D(180),Z(232))], [c_(25,203),c_(15,214),c_(15,231)], 12, 4, RED, sp3, h=.004, bev=.003, base=None, sym='right')
        plate(M, C, [c_(25,203),c_(34,198),(D(90),Z(199)),(D(180),Z(194))], [(D(180),Z(194)),(D(180),Z(232))], [c_(15,231),(D(55),Z(234)),(D(110),Z(232)),(D(180),Z(232))], [c_(25,203),c_(15,214),c_(15,231)], 12, 4, BLK, sp3, h=.006, bev=.003, base=None, flip=True, sym='right')
        rimstrip(M, C, [c_(15,231),c_(15,214),c_(25,203),c_(34,198),(D(90),Z(199)),(D(180),Z(194))], .0025, RED, sp3)

def rib(M, pts, hw, th, mat, weight, n, up):
    C = catmull(pts, n); R = []
    for i, p in enumerate(C):
        t = C[min(i + 1, n - 1)] - C[max(i - 1, 0)]; t /= np.linalg.norm(t); N = up(p); N = N - t * np.dot(N, t); N /= np.linalg.norm(N); B = np.cross(t, N); b = th * .3
        R.append([p - B * hw - N * th * .5, p - B * hw + N * (th - b), p - B * (hw - b) + N * th, p + B * (hw - b) + N * th, p + B * hw + N * (th - b), p + B * hw - N * th * .5])
    loft(M, R, mat, weight, cap0=True, cap1=True)

def rimstrip(M, S, keys, t, mat, weight):         # closes the open lip of a two-sided shell
    n = 16; s = np.arange(n + 1) / n; E = _edge_(keys, S, s); V, F = [], []
    for e in E:
        p, m = S(*e), normal(S, *e); V += [p + m * .0016, p - m * .0036]
    for i in range(n): F.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    c = np.mean(V, 0); M.add(V, F, mat, weight, [(i // 2 * .01, i % 2 * .005) for i in range(len(V))], out=lambda q: q - (c + [0, 0, -.2]))
from polykit import _edge as _edge_

def disc(M, c, n, r, th, mat, weight, sides=12):
    n = np.array(n, float); n /= np.linalg.norm(n); a = np.cross(n, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(a, n); c = np.array(c, float)
    ringp = lambda rr, o: [c + n * o + (a * math.cos(2 * pi * i / sides) + b * math.sin(2 * pi * i / sides)) * rr for i in range(sides)]
    loft(M, [ringp(r, -th * .6), ringp(r, th * .7), ringp(r * .88, th), ringp(r * .70, th), ringp(r * .64, th * .7), ringp(r * .56, th * .7), ringp(r * .5, th * .95)], mat, weight, cap1=True, out=None)
    
def pauldron(M):
    top = PchipInterpolator([50,57,70,90,110,125,142], [205,202,196,194,200,209,221]); bot = PchipInterpolator([50,57,70,85,100,120,142], [217,226,241,248,246,237,224]); ry = PchipInterpolator([50,57,85,110,130,142], [.058,.064,.080,.074,.054,.034])
    def f(u, v):                                  # u: -1 front .. 1 back, v: concept dx
        a = u * pi / 2; s = math.copysign(abs(math.sin(a)) ** .85, a); c = max(0, math.cos(a)) ** .8; zt, zb = Z(float(top(v))), Z(float(bot(v)))
        return (X(v), .050 + float(ry(v)) * s, zb + (zt - zb) * c)
    P = Fn(f); ref = lambda u, v: np.array([X(v) - .01, .05, 1.36]); w = lambda p: {'upperarm_l': .55, 'clavicle_l': .45}
    e = .999
    plate(M, P, [(-e,56),(-.4,55),(.4,55),(e,56)], [(e,56),(e,140)], [(-e,140),(0,141),(e,140)], [(-e,56),(-e,140)], 12, 7, GRY, w, h=.004, bev=.003, base=-.004, ref=ref)
    for a, b in ((57, 89), (91, 127)):
        l = lambda v: -.90 + .02 * sstep(60, 80, v) + .16 * sstep(95, 127, v)
        plate(M, P, [(l(a),a),(-l(a),a)], [(-l(a),a),(-l((a+b)/2),(a+b)/2),(-l(b),b)], [(l(b),b),(-l(b),b)], [(l(a),a),(l((a+b)/2),(a+b)/2),(l(b),b)], 8, 4, RED, w, h=.012, bev=.004, base=.001, ref=ref)
    for sg in (-1, 1):
        u = .80 * sg; p = P(u, 84); n = normal(P, u, 84, ref); disc(M, p + n * .006, (0, sg, .12), X(10.5), .010, GRY, w)

def arm_armour(M):
    r = lambda a, b, h, m, w, **k: ring(M, A, [(D(q), X(a)) for q in (0, 360)], [(D(q), X(b)) for q in (0, 360)], 14, k.pop('nv', 2), m, w, h=h, ref=lambda u, x: np.array([x, .054, 1.379]), **k)
    r(109, 120, .0065, GRY, 'upperarm_l', nv=1); r(181, 194, .007, GRY, 'lowerarm_l', nv=1)
    r(189, 229, .012, RED, 'lowerarm_l', nv=4, bev=.005, prof=lambda t: .004 * math.sin(pi * t)); r(231, 245, .0095, GRY, 'lowerarm_l', nv=1); r(247, 286, .0105, RED, 'lowerarm_l', nv=3, prof=lambda t: .002 * (1 - t))
    r(284, 309, .0185, GRY, 'lowerarm_l', nv=1, bev=.004)

def hand(M):
    """glove as one quad cage, every finger centred on its bones.
    Back of a knuckle: three loops spread apart (it stretches). Palm side: the same loops pinched together (it folds)."""
    BN = {'index': [(.681,.023,1.388),(.718,.022,1.388),(.752,.021,1.384),(.784,.020,1.380)], 'middle': [(.680,.048,1.390),(.720,.048,1.391),(.757,.047,1.386),(.793,.046,1.381)],
          'ring': [(.678,.072,1.388),(.716,.073,1.388),(.750,.075,1.385),(.780,.077,1.382)], 'pinky': [(.670,.0945,1.386),(.705,.098,1.384),(.733,.102,1.380),(.759,.1055,1.376)], 'thumb': [(.600,.030,1.362),(.633,.008,1.351),(.668,-.004,1.340),(.700,-.0155,1.3295)]}
    z0 = 1.386; F, V, Ms, W = [], [], [], []
    def put(p, w): V.append(np.array(p, float)); W.append(w); return len(V) - 1
    ys = np.array([.0115,.0232,.0355,.0480,.0602,.0722,.0838,.0948,.1060]); yc = .0575; n = len(ys)
    #      x     top     bottom   width  thenar (extra depth under the thumb side)  arch of the knuckles
    sec = [(.556,.0235,-.0215,.74,.000),(.571,.0240,-.0232,.78,.004),(.602,.0235,-.0250,.89,.011),(.630,.0220,-.0240,.96,.011),(.656,.0198,-.0200,1.0,.004),(.6715,.0165,-.0135,1.0,.000)]
    top, bot, mid = [], [], []; hw = {'hand_l': 1.0}
    for i, (x, zt, zb, sy, th) in enumerate(sec):
        u = i / (len(sec) - 1); row = lambda y: x - .0075 * abs((y - .046) / .05) ** 2 * u ** 2; crown = lambda y: 1 - ((y - yc) / .050) ** 2
        wr = lambda y: {'hand_l': .7, 'lowerarm_l': .3} if i == 0 else hw
        top.append([put((row(y), yc + (y - yc) * sy, z0 + zt * (.80 + .20 * crown(y)) + .002), wr(y)) for y in ys])
        bot.append([put((row(y), yc + (y - yc) * sy, z0 + zb * (.82 + .18 * crown(y)) - th * sstep(.062, .020, y) if False else z0 + zb * (.82 + .18 * crown(y)) - th * (1 - sstep(.022, .060, y)) - .25 * th * sstep(.075, .10, y)), wr(y)) for y in ys])
        mid.append([put((row(ys[0]), yc + (ys[0] - yc) * sy - .0035, z0 - th * .4), wr(0)), put((row(ys[-1]), yc + (ys[-1] - yc) * sy + .0035, z0), wr(0))])
    for i, dy in ((1, .003), (2, .010), (3, .008), (4, .002)): V[bot[i][1]][1] += dy; V[bot[i][2]][1] += dy * .55      # the ball of the thumb takes nearly half the palm
    for v, dx in ((mid[3][0], .001), (bot[3][0], .004), (bot[3][1], .002), (mid[2][0], .003), (bot[2][0], .003)): V[v][0] -= dx      # the web sits well behind the thumb's knuckle, so the loops have room to fan round it
    L_ = len(sec) - 1
    for j in range(1, n - 1, 2): V[top[L_][j]][2] += .0022; V[top[L_ - 1][j]][2] += .0012                    # the row of knuckles
    for j in range(2, n - 2, 2): V[top[L_][j]][2] -= .0014; V[top[L_][j]][0] -= .0030; V[bot[L_][j]][0] -= .0030      # and the dips between them
    em = [put((sec[-1][0] - .0075 * abs((y - .046) / .05) ** 2 + (.0 if j % 2 else -.0075), y, z0 + .0015), hw) for j, y in enumerate(ys[1:-1])]
    E = lambda j, k: top[L_][j] if k == 2 else bot[L_][j] if k == 0 else (mid[L_][0] if j == 0 else mid[L_][1] if j == n - 1 else em[j - 1])
    for i in range(L_):
        for j in range(n - 1):
            F.append((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1])); Ms.append(GRY)
            if not (1 <= i <= 2 and j == 0): F.append((bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j])); Ms.append(GRY)
        F.append((mid[i][0], mid[i + 1][0], top[i + 1][0], top[i][0])); Ms.append(GRY)
        if not 1 <= i <= 2: F.append((bot[i][0], bot[i + 1][0], mid[i + 1][0], mid[i][0])); Ms.append(GRY)
        F.append((mid[i][1], top[i][n - 1], top[i + 1][n - 1], mid[i + 1][1])); Ms.append(GRY); F.append((bot[i][n - 1], mid[i][1], mid[i + 1][1], bot[i + 1][n - 1])); Ms.append(GRY)
    def digit(root, J, names, r, back, start, thumb=False):
        """J: bone heads + tip. back: direction of the fingernail. start: where the first ring sits on the first bone"""
        J = np.array(J, float); R0 = np.array([V[i] for i in root]); prev = root; segs = 3; d = [(J[s + 1] - J[s]) for s in range(segs)]; ln = [np.linalg.norm(q) for q in d]; d = [q / l for q, l in zip(d, ln)]
        def frame(ax): u = np.array(back, float); u = u - ax * np.dot(u, ax); u /= np.linalg.norm(u); return np.cross(u, ax), u
        sd, up = frame(d[0]); rel = R0 - R0.mean(0); aa = np.unwrap([math.atan2(np.dot(q, up), np.dot(q, sd)) for q in rel]); dr = 1 if aa[-1] > aa[0] else -1; a = np.array([aa.mean() - dr * pi * 7 / 8 + dr * pi * k / 4 for k in range(8)])
        st = []                                                            # (segment, t along it, radius, colour, weights, spread along the axis on the back, on the palm)
        st += start(r, names)
        for s in range(1, segs):
            j = .0058 / ln[s - 1]; rr = r * (1 - .115 * s); p_, q_ = names[s - 1], names[s]
            if thumb:      # the thumb folds further than a finger: five loops at each joint, wide apart outside
                o1, o2 = ((-.0088, -.0046), (-.0130, -.0070))[s - 1]
                st += [(s - 1, 1, rr * 1.03, RED, {p_: .95, q_: .05}, o1, -.0042), (s - 1, 1, rr * 1.02, GRY, {p_: .74, q_: .26}, o2, -.0020), (s, 0, rr * 1.04, GRY, {p_: .5, q_: .5}, 0, 0), (s, 0, rr * 1.02, GRY, {p_: .26, q_: .74}, .0070, .0020), (s, 0, rr * .99, RED, {p_: .05, q_: .95}, .0130, .0042)]
            else: st += [(s - 1, 1, rr * 1.00, RED, {p_: .88, q_: .12}, -.0058, -.0018), (s, 0, rr * 1.03, GRY, {p_: .5, q_: .5}, 0, 0), (s, 0, rr * .99, GRY, {p_: .12, q_: .88}, .0058, .0018)]
            if thumb and s < segs - 1: st += [(s, .52, rr * .95, RED, {q_: 1}, 0, 0)]
            elif s < segs - 1: st += [(s, .36, rr * .97, RED, {q_: 1}, 0, 0), (s, .68, rr * .93, RED, {q_: 1}, 0, 0)]
        q_ = names[-1]; st += [(2, .42, r * .77, RED, {q_: 1}, 0, 0), (2, .70, r * .68, RED, {q_: 1}, 0, 0), (2, .90, r * .50, RED, {q_: 1}, .0008, -.0008), (2, 1.0, r * .24, RED, {q_: 1}, .0010, -.0010)]
        for s, t, rr, m, w, db, dp in st:
            ax = d[s] if 0 < t < 1 else (d[s] + d[min(s + 1, 2)]) / 2 if t >= 1 else (d[s] + d[max(s - 1, 0)]) / 2; ax = ax / np.linalg.norm(ax); sd, up = frame(ax); c = J[s] + d[s] * ln[s] * t; cur = []; knu = 1.0 if (s > 0 and t == 0) or t == 1 and s < 2 else 0.0; fan = thumb and s == 0 and t < 1
            for k in range(8):
                q = math.sin(a[k]); f = (q + 1) / 2
                if fan:      # rings of the thumb base: start on the edge of the hole in the palm, end square to the bone. They spread on the outside and close up at the web
                    s0 = np.dot(R0[k] - J[0], d[0]) / ln[0]; r0 = R0[k] - J[0] - d[0] * s0 * ln[0]; s1 = .74 + .12 * sstep(.2, .7, s0); g = t; r1 = sd * math.cos(a[k]) * rr + up * q * rr * (.94 if q > 0 else 1.06)
                    cur.append(put(J[0] + d[0] * ln[0] * (s0 + (s1 - s0) * g) + r0 * (1 - g) ** 1.25 + r1 * (1 - (1 - g) ** 1.25), w)); continue
                cur.append(put(c + ax * (db * f + dp * (1 - f)) + sd * math.cos(a[k]) * rr * .96 + up * q * rr * ((.90 + .13 * knu) if q > 0 else (1.12 - .14 * knu)), w))
            for k in range(8): F.append((prev[k], cur[k], cur[(k + 1) % 8], prev[(k + 1) % 8])); Ms.append(m)
            prev = cur
        F.append((prev[0], prev[1], prev[2], prev[3])); F.append((prev[0], prev[3], prev[4], prev[7])); F.append((prev[7], prev[4], prev[5], prev[6])); Ms.extend([RED] * 3)
    fs = lambda r, N: [(0, t, r * g, m_, {'hand_l': 1 - w, N[0]: w}, b_, p_) for t, g, m_, w, b_, p_ in ((.10, 1.03, GRY, .30, -.0035, 0), (.17, 1.05, GRY, .58, -.0010, -.0012), (.25, 1.07, GRY, .82, .0010, -.0024), (.34, 1.07, GRY, .97, .0022, -.0030), (.64, 1.05, RED, 1.0, 0, 0))]      # knuckle: four loops, apart on the back, together in the palm
    for f, nme in enumerate(('index', 'middle', 'ring', 'pinky')):
        j = 2 * f; root = [E(j, 0), E(j + 1, 0), E(j + 2, 0), E(j + 2, 1), E(j + 2, 2), E(j + 1, 2), E(j, 2), E(j, 1)]
        digit(root, BN[nme], [f'{nme}_0{q}_l' for q in (1, 2, 3)], {'index': .0110, 'middle': .0113, 'ring': .0108, 'pinky': .0096}[nme], (0, 0, 1), fs)
    # thumb: grows out of the fleshy base at the wrist, nail turned towards the index finger
    root = [bot[1][1], bot[2][1], bot[3][1], bot[3][0], mid[3][0], mid[2][0], mid[1][0], bot[1][0]]
    ts = lambda r, N: [(0, t, r * g, GRY, {'hand_l': 1 - w, N[0]: w}, 0, 0) for t, g, w in ((.20, 1.20, .26), (.40, 1.16, .46), (.60, 1.12, .66), (.80, 1.08, .84), (.995, 1.05, .96))]      # the turn of the thumb is shared out over five rings
    digit(root, BN['thumb'], ['thumb_01_l', 'thumb_02_l', 'thumb_03_l'], .0118, (.48, .11, .84), ts, thumb=True)
    nb = {}                                                    # even out palm and thumb base
    for f in F:
        for i in range(len(f)): nb.setdefault(f[i], set()).update((f[i - 1], f[(i + 1) % len(f)]))
    lock = set(top[0] + bot[0] + mid[0] + top[L_] + bot[L_] + mid[L_])
    for _ in range(4):
        V2 = [p.copy() for p in V]
        for i, p in enumerate(V):
            k = .40 * (1 - sstep(.632, .652, p[0])) * (1 - sstep(.040, .075, p[1]))
            if i in nb and i not in lock and k > 0: V2[i] = p * (1 - k) + np.mean([V[j] for j in nb[i]], 0) * k
        V[:] = V2
    a0, a1 = np.array(BN['thumb'][0]), np.array(BN['thumb'][1])      # palm and web follow the thumb a little, less with distance
    for i in range(1, 5):
        for v in [top[i][0], mid[i][0], bot[i][0], bot[i][1], bot[i][2], bot[i][3]]:
            t = min(1, max(0, np.dot(V[v] - a0, a1 - a0) / np.dot(a1 - a0, a1 - a0))); q = np.linalg.norm(V[v] - a0 - (a1 - a0) * t); k = .24 * math.exp(-max(0, q - .014) / .011) * (1 if i < 4 else .5)
            if k > .015: W[v] = {'hand_l': 1 - k, 'thumb_01_l': k}
    it = iter(W); M.add(V, F, Ms, lambda p: next(it), [(p[0], p[1] + (0 if p[2] > z0 else .15)) for p in V], tag='hand')
    zT = lambda v: float(np.interp(v, [s[0] for s in sec], [s[1] for s in sec]))
    Bk = Fn(lambda u, v: (v, u, z0 + .002 + zT(v) * (.80 + .20 * (1 - ((u - yc) / .050) ** 2))))
    plate(M, Bk, [(.024,.590),(.092,.590)], [(.092,.590),(.101,.630),(.099,.658)], [(.015,.663),(.048,.668),(.099,.658)], [(.024,.590),(.014,.630),(.015,.663)], 5, 3, RED, 'hand_l', h=.007, bev=.004, ref=lambda u, v: np.array([v, u, z0]))

def pelvis_armour(M):
    Bt = Loft([(Z(376),-.108,.108,-.070,.082),(Z(384),-.118,.118,-.074,.092),(Z(396),-.135,.135,-.079,.106),(Z(410),-.146,.146,-.084,.116),(Z(428),-.150,.150,-.087,.124),(Z(460),-.152,.152,-.088,.126)])
    b = lambda dx, py, bk=False: (Bt.ux(X(dx), Z(py), bk), Z(py))
    top = [b(14.5,426),b(22,414),b(54,388),(D(75),Z(380)),(D(105),Z(379)),b(45,383,True),b(14,384,True)]
    bot = [b(32,456),b(45,444),b(70,416),(D(80),Z(405)),(D(105),Z(404)),b(50,409,True),b(17,414,True)]
    plate(M, Bt, top, [b(14,384,True),b(17,414,True)], bot, [b(14.5,426),b(17,434),b(32,456)], 16, 3, RED, 'pelvis', h=.010, bev=.004, base=-.008)
    plate(M, Bt, [b(26,424),b(40,411),b(66,396),(D(85),Z(388)),(D(110),Z(388)),b(52,392,True)], [b(52,392,True),b(54,398,True)], [b(28,431),b(44,419),b(69,403),(D(85),Z(395)),(D(110),Z(395)),b(54,398,True)], [b(26,424),b(28,431)], 14, 1, GRY, 'pelvis', h=.0125, bev=.0015, base=.004)
    # buckle + cod piece
    C = Fn(lambda u, v: (u, -.090 + 2.6 * u * u + .9 * max(0, 1.005 - v) ** 1.0 * .35 + 6 * max(0, .965 - v) ** 2 * 1.6, v))
    q = lambda dx, py: (X(dx), Z(py))
    plate(M, C, [q(0,426),q(17.5,426)], [q(17.5,426),q(18,437),q(9.5,453)], [q(0,453),q(9.5,453)], [q(0,426),q(0,453)], 3, 3, GRY, 'pelvis', h=.010, bev=.003, sym='left')
    plate(M, C, [q(0,455),q(11,455),q(20,437),q(22.5,438)], [q(22.5,438),q(29.5,457),q(20,486),q(10,501)], [q(0,503),q(10,501)], [q(0,455),q(0,503)], 5, 6, RED, 'pelvis', h=.008, bev=.004, base=-.012, sym='left')
    Bk = Fn(lambda u, v: (u, .128 - 2.2 * u * u - .75 * max(0, .985 - v) ** 1.25 + .05 * min(0, 1.02 - v), v)); rf = lambda u, v: np.array([u, .0, v])
    plate(M, Bt, [b(0,385,True),b(12,385,True)], [b(12,385,True),b(15,400,True),b(10,411,True)], [b(0,411,True),b(10,411,True)], [b(0,385,True),b(0,411,True)], 2, 3, GRY, 'pelvis', h=.008, base=-.008, sym='left')
    plate(M, Bk, [q(0,414),q(12,414)], [q(12,414),q(33,446),q(20,490),q(11,503)], [q(0,504),q(11,503)], [q(0,414),q(0,504)], 4, 8, RED, 'pelvis', h=.012, bev=.004, ref=rf, base=-.012, sym='left')
    # hip skirts: shield wrapped round the side, flaring outward
    rows = [(Z(404),-.160,.160,-.078,.126),(Z(414),-.164,.164,-.084,.132),(Z(441),-.190,.190,-.089,.136),(Z(469),-.209,.209,-.086,.132),(Z(500),-.226,.226,-.080,.122),(Z(532),-.2425,.2425,-.070,.110)]
    Sk = Loft(rows, n=2.35); k = lambda dx, py, bk=False: (Sk.ux(X(dx), Z(py), bk), Z(py)); w = lambda p: {'pelvis': .5, 'thigh_l': .5}
    tp = [k(53,441),k(66,424),k(83,411),(D(90),Z(405)),k(83,411,True),k(66,424,True),k(53,441,True)]
    bt = [k(65,469),k(79,480),(D(62),Z(502)),(D(88),Z(527)),(D(96),Z(527)),(D(120),Z(502)),k(79,480,True),k(65,469,True)]
    for flip, mat, h in ((False, RED, .008), (True, BLK, .003)):
        plate(M, Sk, tp, [k(53,441,True),k(65,469,True)], bt, [k(53,441),k(65,469)], 16, 5, mat, w, h=h, bev=.004, base=(0 if not flip else -.0012), flip=flip)
    plate(M, Sk, [(D(47),Z(424)),(D(62),Z(415)),(D(90),Z(411)),(D(118),Z(415)),(D(133),Z(424))], [(D(133),Z(424)),(D(136),Z(445)),(D(126),Z(470)),(D(112),Z(493))], [(D(66),Z(493)),(D(80),Z(503)),(D(100),Z(503)),(D(112),Z(493))], [(D(47),Z(424)),(D(43),Z(445)),(D(54),Z(470)),(D(66),Z(493))], 8, 6, GRY, w, h=.0125, bev=.003, base=.004)

def leg_armour(M):
    f = lambda dx, py, bk=False: (L.ux(X(dx), Z(py), bk), Z(py)); th, ca = 'thigh_l', 'calf_l'; wth = lambda p: chain(p, lambda q: -q[2], [(-.93,.07,'pelvis','thigh_l')])
    plate(M, L, [f(84,474),(D(64),Z(469)),(D(90),Z(466)),(D(116),Z(469)),f(84,474,True)], [f(84,474,True),f(61,502,True),f(57,545,True)], [f(57,545),(D(45),Z(573)),(D(90),Z(598)),(D(135),Z(573)),f(57,545,True)], [f(84,474),f(61,502),f(57,545)], 10, 6, RED, wth, h=.010, bev=.004)
    u0 = D(-90)
    tk = [(u0,Z(574)),f(16,568),f(57,549.5),(D(45),Z(577.5)),(D(90),Z(602.5)),(D(135),Z(577.5)),f(57,549.5,True),f(16,568,True),(u0+2*pi,Z(574))]
    bk = [(u0,Z(651)),f(33,651),f(44,628),f(64,625),f(85,627),f(95,650),(D(90),Z(651)),(D(150),Z(651)),(D(210),Z(651)),(u0+2*pi,Z(651))]
    ring(M, L, tk, bk, 20, 5, RED, th, h=.011, bev=.004)
    # knee cap: pointed dome in front of the joint
    K = Fn(lambda u, v: (X(66.5) + u, -.044 - .022 * max(0, 1 - ((v - Z(670)) / X(44)) ** 2) + 7.5 * u * u, v)); g = lambda dx, py: (X(dx), Z(py)); rk = lambda u, v: np.array([X(66.5), .05, v])
    plate(M, K, [g(-10,636),g(10,636)], [g(10,636),g(19,662),g(20,680),g(11,707)], [g(-11,707),g(11,707)], [g(-10,636),g(-19,662),g(-20,680),g(-11,707)], 4, 7, RED, lambda p: {th: .5, ca: .5}, h=.010, bev=.005, base=-.052, dome=.006, ref=rk)      # walls deep into the leg: the cap must not float when the knee folds
    # knee cuff: V in front, band behind
    tk = [(u0,Z(683)),f(36,672),f(50,707),f(64,711),f(80,707),f(96,672),(D(90),Z(676)),(D(150),Z(674)),(D(210),Z(674)),(u0+2*pi,Z(683))]
    bk = [(u0,Z(706)),f(31,706),f(50,727),f(59,747),f(84,747),f(96,722),(D(90),Z(702)),(D(150),Z(698)),(D(210),Z(698)),(u0+2*pi,Z(706))]
    ring(M, L, tk, bk, 22, 2, GRY, ca, h=.0165, bev=.004)
    # greave: shin plate, calf plate, ankle shell (panel lines = gaps)
    a0, a1 = D(-38), D(38); b0, b1 = D(41), D(319)
    plate(M, L, [(a0,Z(715)),(a1,Z(715))], [(a1,Z(715)),(a1,Z(800)),(a1,Z(903))], [(a0,Z(903)),(a1,Z(903))], [(a0,Z(715)),(a0,Z(800)),(a0,Z(903))], 4, 9, RED, ca, h=.0095, bev=.004)
    cv = lambda p: [(b0,Z(770+p)),(D(90),Z(796+p)),(D(150),Z(812+p)),(D(180),Z(815+p)),(D(210),Z(812+p)),(D(270),Z(796+p)),(b1,Z(770+p))]
    plate(M, L, [(b0,Z(704)),(D(180),Z(690)),(b1,Z(704))], [(b1,Z(704)),(b1,Z(770))], cv(0), [(b0,Z(704)),(b0,Z(770))], 14, 6, RED, ca, h=.0115, bev=.004)
    plate(M, L, cv(5), [(b1,Z(775)),(b1,Z(908))], [(b0,Z(908)),(D(100),Z(918)),(D(180),Z(930)),(D(260),Z(918)),(b1,Z(908))], [(b0,Z(775)),(b0,Z(908))], 14, 5, RED, ca, h=.0085, bev=.004)

FOOT = (12.0, .151, .047)      # toe-out in degrees, and the point under the ankle that the shoe is measured from
def boot(M):
    """boot: one cage from heel to toe (the raised strap of the toe cap is a fold in it), squared toe box, sole, shank and heel block.
    Three loops at the ball of the foot, in the upper and in the sole, at the same places."""
    a = D(FOOT[0]); fw = np.array([math.sin(a), -math.cos(a), 0]); sd = np.array([math.cos(a), math.sin(a), 0]); o = np.array([FOOT[1], FOOT[2], 0]); BEND = .1235
    wf = lambda p: chain(p, lambda q: np.dot(q - o, fw), [(BEND, .020 + .038 * sstep(.040, .115, p[2]), 'foot_l', 'ball_l')])      # the top of the foot is far from the joint and closes up most: wider blend there
    HW = PchipInterpolator([-.072,-.064,-.030,.020,.060,.095,.125,.155,.185,.205,.216,.222,.2265], [.027,.038,.0430,.0405,.0425,.0505,.0560,.0575,.0550,.0492,.0420,.0345,.0230])
    MID = lambda s: -.0045 * sstep(.060, .200, s) + .0015 * sstep(-.02, .06, s) * (1 - sstep(.06, .13, s))      # the inner edge runs straight to the big toe, the outer one curves
    ZT = PchipInterpolator([-.072,-.058,-.030,0,.030,.060,.080,.095,.1105,.1235,.1365,.155,.175,.192,.206,.216,.222], [.094,.108,.128,.152,.176,.181,.174,.161,.1405,.1250,.1150,.1120,.1065,.0995,.0905,.0800,.0660])
    ZB = PchipInterpolator([-.072,-.03,0,.03,.060,.085,.11,.23], [.060,.060,.058,.051,.040,.032,.030,.030])                 # underside of the upper: the arch
    def sec(s, grow=0, inset=0, e=.62):
        w = float(HW(s)) + grow - inset; h = float(ZT(s)) + grow - inset * .6; z0 = float(ZB(s)) + inset * .3; r = []
        for k in range(16):
            t = 2 * pi * k / 16; c, q = math.cos(t), math.sin(t); ee = e if q > 0 else .45
            r.append(o + fw * s + sd * (MID(s) + w * math.copysign(abs(c) ** ee if abs(c) > 1e-9 else 0, c)) + np.array([0, 0, (z0 + h) / 2 + (h - z0) / 2 * math.copysign(abs(q) ** ee if abs(q) > 1e-9 else 0, q)]))
        return r
    S_ = [(-.0715,0,.006,.6),(-.0640,0,0,.66),(-.040,0,0,.70),(-.012,0,0,.72),(.015,0,0,.74),(.040,0,0,.76),(.062,0,0,.78),(.080,0,0,.80),(.096,0,0,.80)] + [(BEND + d, 0, 0, .78) for d in (-.0125, 0, .0110)] \
       + [(.1385,0,0,.76),(.1405,.0036,0,.76),(.1500,.0038,0,.75),(.1528,.0006,0,.74),(.168,0,0,.72),(.184,0,0,.70),(.198,0,0,.68),(.209,0,0,.64),(.2165,0,0,.62),(.2210,0,.0035,.60)]
    R = [sec(*q) for q in S_]; loft(M, [r[12:] + r[:12] for r in R], RED, wf)
    def lid(r, out):                       # 16 points close with a 4 x 4 grid, corners at 45 degrees: no pole at the tip of the toe
        g = np.zeros((5, 5, 3)); V = []; F = []
        for q in range(4): g[0, q], g[q, 4], g[4, 4 - q], g[4 - q, 0] = r[(6 - q) % 16], r[(2 - q) % 16], r[(14 - q) % 16], r[(10 - q) % 16]
        for i in range(5):
            for j in range(5):
                if 0 < i < 4 and 0 < j < 4:
                    u, v = j / 4, i / 4; g[i, j] = (1 - v) * g[0, j] + v * g[4, j] + (1 - u) * g[i, 0] + u * g[i, 4] - ((1 - u) * (1 - v) * g[0, 0] + u * (1 - v) * g[0, 4] + (1 - u) * v * g[4, 0] + u * v * g[4, 4])
                V.append(g[i, j] + (out * (1 - (j / 2 - 1) ** 2 * .6) * (1 - (i / 2 - 1) ** 2 * .6) if 0 < i < 4 and 0 < j < 4 else 0))
        for i in range(4):
            for j in range(4): F.append((i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5))
        M.add(V, F, RED, wf, [((p - o) @ sd, p[2]) for p in V], out=out)
    lid(R[0], -fw * .0035); lid(R[-1], fw * .0028)
    def slab(rows, mat, wt, at):
        """rows: (z, grow, back, front). at: where the columns stand between back and front, so the sole bends on the same loops as the upper"""
        R = []
        for z, g, s0, s1 in rows:
            ss = [s0] + [min(max(s, s0 + .004), s1 - .001) for s in at] + [s1]; L_ = [(s, max(.012, float(HW(min(.2265, max(-.072, s)))) + g)) for s in ss]
            R.append([o + fw * s + sd * (MID(s) + w) + [0, 0, z] for s, w in L_] + [o + fw * s + sd * (MID(s) - w) + [0, 0, z] for s, w in reversed(L_)])
        loft(M, R, mat, wt, cap0=True, cap1=True)
    bl = [BEND - .0125, BEND, BEND + .0125]
    slab([(0,.0000,.072,.2245),(.004,.0042,.068,.2290),(.028,.0048,.052,.2300),(.0335,.0048,.046,.2300),(.0358,.0026,.045,.2280)], BLK, wf, [.090] + bl + [.158,.185,.204,.2145,.2215])      # sole, slanting back into the arch
    slab([(.0345,-.0010,.006,.072),(.041,.0000,.004,.070),(.054,-.0015,.002,.056)], BLK, 'foot_l', [.028,.046])                                                       # shank under the arch
    slab([(0,-.0005,-.0725,.0170),(.004,.0030,-.0760,.0200),(.050,.0030,-.0760,.0215),(.090,.0035,-.0760,.0260),(.094,.0015,-.0740,.0240)], BLK, 'foot_l', [-.0690,-.056,-.030,-.004])   # heel block
    # ankle strap: tilted ring, high over the instep, low at the heel
    top_ = lambda u: .168 + .070 * sstep(-.05, .98, math.cos(u))      # level round the heel, climbing over the instep
    Ak = Fn(lambda u, v: (.1455 + .052 * math.sin(u), .040 - (.086 if math.cos(u) > 0 else .063) * math.cos(u) - .10 * v * max(0, math.cos(u)), top_(u) - v * (1 - .06 * math.cos(u))))
    up = D(-180); w = lambda p: {'foot_l': .6, 'calf_l': .4}
    ring(M, Ak, [(up,0),(up+2*pi,0)], [(up,X(37)),(up+2*pi,X(37))], 18, 2, GRY, w, h=.006, bev=.004, base=-.006, ref=lambda u, v: np.array([.1455, .04, top_(u) - v]))
    disc(M, (.2035,.046,Z(924.5)), (1,-.05,0), X(21.5), .011, GRY, w, 14); disc(M, (.1455,.108,Z(916)), (0,1,0), X(18), .010, GRY, w, 14); disc(M, (.0875,.048,Z(924.5)), (-1,0,0), X(16), .008, GRY, w, 14)
