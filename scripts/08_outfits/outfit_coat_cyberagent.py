# polygonal-anime-modeling / scripts/08_outfits/outfit_coat_cyberagent.py
# Origin: Cyber Agent 19 Dec (original file ca/cyber.py).
# What: Coat example: top lifted from body faces, skirt loft of level rows tucked under, collar, cuffs, pads, plates, boots, ear pods, coat chains.
# Local imports: forms, parts, solia_build (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/sol5/bones.json, /tmp/ca.jpg
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P outfit_coat_cyberagent.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Cyber Agent, every part but head and hair. Read off four part-view sheets (turnaround, without the coat, head, outfit parts):
violet greatcoat to mid-shin with a tall collar, open front, shoulder pads and wide turned-back cuffs; under it a purple bodysuit,
magenta corset with white piping and a yellow V, black high collar with a pink gem, white hip plates with yellow diamonds,
black thigh-highs, magenta knee and shin armour, heeled boots with white soles and an ankle strap, magenta gloves."""
from parts import *
import forms
I = np.interp
Yf = lambda z: np.array([sm.body(float(q))[2] for q in np.atleast_1d(z)]); Yb = lambda z: np.array([sm.body(float(q))[3] for q in np.atleast_1d(z)])
def front(P): z = np.clip(P[:, 2], .95, 1.5); m = (Yf(z) + Yb(z)) / 2; return ss(.01, -.02, P[:, 1] - m)
ex, ey, ez = np.eye(3)
# ---- the coat's front edge, from the turnaround: close beside the bust, wider down to the hem
XE = lambda z: I(z, [.27, .60, 1.00, 1.12, 1.25, 1.33, 1.40, 1.46], [.165, .160, .150, .140, .122, .105, .088, .070])
ZW = 1.105          # the waist line: above it the coat lies on the body, below it hangs as a skirt
def shell2(name, kind, inside, off, where=None, lip=.55, wall=.004):
    return shell(name, kind, inside, off, lip=lip, wall=wall, where=where)
def coat_top():
    """shoulders, back, sides and sleeves to the elbow: the body's own faces lifted, so the coat bends exactly with arms and spine"""
    def inside(P):
        ax = np.abs(P[:, 0]); z = P[:, 2]; f = front(P); arm = ax > .15
        op = np.where(arm, 1., f * (ax - XE(z)) + (1 - f) * .2)
        return np.minimum.reduce([z - (ZW - .012), 1.452 - z + 1.4 * arm, .395 - ax, op])
    return shell2('coat_top', 'coat', inside, lambda P: .012 + .004 * ss(.15, .30, np.abs(P[:, 0])) * 0 + .003 * ss(1.30, 1.15, P[:, 2]), where=lambda P: (P[:, 2] > ZW - .06))
def skirt_rings():
    """the hanging part as rings: half width a, front y f, back y b, measured off the front and side views"""
    Z = [1.13, 1.096, 1.019, .942, .865, .787, .710, .633, .556, .479, .401, .324, .27]
    A = [.150, .168, .214, .232, .238, .240, .242, .244, .247, .250, .255, .261, .264]
    Fy = [-.170, -.180, -.192, -.195, -.198, -.201, -.203, -.205, -.207, -.209, -.211, -.214, -.216]
    By = [.022, .048, .088, .098, .102, .106, .110, .114, .118, .122, .127, .132, .135]
    return Z, A, Fy, By
NCOL = 16           # columns on each side, from the front edge round to the middle of the back
def coat_skirt():
    """rows level, columns hanging straight from the waist to the hem, open at the front; tucked under the coat top's lower edge"""
    Z, A, Fy, By = skirt_rings(); zs = list(np.linspace(1.135, .27, 22)); V = []; F = []; ID = {}
    for r, z in enumerate(zs):
        a = I(-z, [-q for q in Z], A); fy = I(-z, [-q for q in Z], Fy); by = I(-z, [-q for q in Z], By); yc = (fy + by) / 2
        ab = max(abs(by - yc), .05); af = abs(yc - fy); xe = XE(z); te = math.pi - math.asin(min(.98, xe / a))
        for c in range(-NCOL, NCOL + 1):
            t = te * c / NCOL; s_, c_ = math.sin(t), math.cos(t); x = a * s_; y = yc + (ab if c_ > 0 else af) * c_
            if r == 0: x *= .94; y = yc + (y - yc) * .92        # the top row tucks under the coat top
            ID[r, c] = len(V); V.append((x, y, z))
    for r in range(len(zs) - 1):
        for c in range(-NCOL, NCOL): F.append([ID[r, c], ID[r + 1, c], ID[r + 1, c + 1], ID[r, c + 1]])
    V = np.array(V); F = orient(V, F, lambda q: q - (0, (Fy[0] + By[0]) / 2, q[2]))
    # thickness: lining 6 mm inside and a wall on the hem and the front edges
    n0 = len(V); N = vnorm(V, F); V2 = V - N * .006; FL = [[i + n0 for i in f[::-1]] for f in F]; FW = []
    cnt = {}
    for f in F:
        for a_, b_ in zip(f, f[1:] + f[:1]): cnt[(min(a_, b_), max(a_, b_))] = cnt.get((min(a_, b_), max(a_, b_)), 0) + 1
    for f in F:
        for a_, b_ in zip(f, f[1:] + f[:1]):
            if cnt[(min(a_, b_), max(a_, b_))] == 1 and V[a_, 2] < 1.13 and V[b_, 2] < 1.13: FW.append([b_, a_, a_ + n0, b_ + n0])
    VA = np.vstack([V, V2]); FA = F + FL + FW; KD = ['coat'] * len(F) + ['lining'] * len(FL) + ['coat'] * len(FW)
    return VA, FA, KD, zs, n0
CHAINS = 8          # coat chains round the skirt
def chain_cols():
    """the column each chain hangs down: evenly round from one front edge to the other, none on the middle of the back seam"""
    return [int(round(c)) for c in np.linspace(-NCOL + 2, NCOL - 2, CHAINS)]
def coat_chains(zs):
    """chains along the skirt: the first joint at the waist, then three bones to the hem"""
    Z, A, Fy, By = skirt_rings(); out = {}
    for k, c in enumerate(chain_cols()):
        pts = []
        for z in (1.10, .86, .62, .38, .27):
            a = I(-z, [-q for q in Z], A); fy = I(-z, [-q for q in Z], Fy); by = I(-z, [-q for q in Z], By); yc = (fy + by) / 2; ab = max(abs(by - yc), .05); af = abs(yc - fy)
            te = math.pi - math.asin(min(.98, XE(z) / a)); t = te * c / NCOL; s_, c_ = math.sin(t), math.cos(t)
            pts.append(np.array((a * s_ * .80, yc + (ab if c_ > 0 else af) * c_ * .80, z)))
        out['Acc_Coat_%d_k12d50g40' % (k + 1)] = pts
    return out
def skirt_weights(VA, zs, n0, chains):
    """across: blend between the two nearest chains by angle; along: half and half at each joint, the top rows on the pelvis and thighs like the body"""
    keys = list(chains); cc = np.array(chain_cols(), float); W = {}
    def add(i, b, w):
        if w > 1e-3: W.setdefault(b, {}); W[b][i] = W[b].get(i, 0) + w
    for i, P in enumerate(VA):
        j = i % n0; c = j % (2 * NCOL + 1) - NCOL; r = j // (2 * NCOL + 1); z = zs[r]
        if c <= cc[0]: mix = {keys[0]: 1.}
        elif c >= cc[-1]: mix = {keys[-1]: 1.}
        else: k = int(np.searchsorted(cc, c)) - 1; q = (c - cc[k]) / (cc[k + 1] - cc[k]); mix = {keys[k]: 1 - q, keys[k + 1]: q}
        t = float(I(-z, [-1.10, -.86, -.62, -.38, -.27], [0, 1, 2, 3, 3.6]))     # place along the chain in joints
        top = float(ss(1.06, 1.12, z))                                           # the waist rows hang on the pelvis
        add(i, 'pelvis', top)
        k0 = int(min(math.floor(t), 2)); fr = t - k0
        for base, m in mix.items():
            nm = lambda b: '%s_%s' % (base, 'tip' if b == 3 else b)
            if fr < .35: add(i, nm(k0), m * (1 - top) * (1 - .5 * (1 - fr / .35) * (k0 > 0))); add(i, nm(k0 - 1), m * (1 - top) * .5 * (1 - fr / .35) * (k0 > 0))
            elif fr > .65 and k0 < 2: add(i, nm(k0), m * (1 - top) * (1 - .5 * (fr - .65) / .35)); add(i, nm(k0 + 1), m * (1 - top) * .5 * (fr - .65) / .35)
            else: add(i, nm(k0), m * (1 - top))
    return W
def collar():
    """stand-up collar, open at the front, flaring out to the top; lined"""
    R = []; yc = -.020
    for z, rx, ry, tc, dy in ((1.418, .092, .080, 150, 0), (1.45, .096, .085, 146, .002), (1.50, .111, .097, 140, .006), (1.55, .123, .104, 134, .010), (1.585, .129, .108, 130, .012)):
        R.append([(rx * math.sin(math.radians(t)), yc + dy + ry * math.cos(math.radians(t)), z) for t in np.linspace(-tc, tc, 21)])
    V = [p for r in R for p in r]; n = 21; F = [[r * n + i, (r + 1) * n + i, (r + 1) * n + i + 1, r * n + i + 1] for r in range(len(R) - 1) for i in range(n - 1)]
    V = np.array(V); F = orient(V, F, lambda q: q - (0, yc, q[2])); n0 = len(V); N = vnorm(V, F); V2 = V - N * .007
    FL = [[i + n0 for i in f[::-1]] for f in F]; cnt = {}
    for f in F:
        for a_, b_ in zip(f, f[1:] + f[:1]): cnt[(min(a_, b_), max(a_, b_))] = cnt.get((min(a_, b_), max(a_, b_)), 0) + 1
    FW = [[b_, a_, a_ + n0, b_ + n0] for f in F for a_, b_ in zip(f, f[1:] + f[:1]) if cnt[(min(a_, b_), max(a_, b_))] == 1 and (V[a_, 2] > 1.42 or V[b_, 2] > 1.42)]
    VA = np.vstack([V, V2]); w = ss(1.42, 1.58, VA[:, 2]); W = wone(len(VA), spine_03=1) * (1 - .4 * w)[:, None] + wone(len(VA), neck_01=1) * (.4 * w)[:, None]
    part('collar', 'coat', VA, F + FL + FW, W, mirror=False); PARTS[-1]['kinds'] = ['coat'] * len(F) + ['lining'] * len(FL) + ['coat'] * len(FW)
def plate_cyl(name, kind, axis_c, r, th0, th1, z0, z1, outline, bone, nu=8, nv=10, off=.006, th=.005, mirror=True):
    """a curved plate on a vertical cylinder (centre axis_c, radius r) between angles th0..th1 and heights z0..z1;
    outline(u, v) in 0..1 shrinks the grid to the plate's shape (1 inside). Rim loop and a lining"""
    V = []; ID = {}
    for layer, d in ((0, off), (1, off - th)):
        for i in range(nu + 1):
            for j in range(nv + 1):
                u, v = i / nu, j / nv; uu, vv = outline(u, v); t = th0 + (th1 - th0) * uu; z = z0 + (z1 - z0) * vv; rr = r + d + .006 * math.sin(math.pi * uu) * (layer == 0)
                ID[layer, i, j] = len(V); V.append((axis_c[0] + rr * math.sin(t), axis_c[1] - rr * math.cos(t), z))
    F = []
    for i in range(nu):
        for j in range(nv): F.append([ID[0, i, j], ID[0, i + 1, j], ID[0, i + 1, j + 1], ID[0, i, j + 1]]); F.append([ID[1, i, j], ID[1, i, j + 1], ID[1, i + 1, j + 1], ID[1, i + 1, j]])
    B = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
    for q, r_ in zip(B, B[1:] + B[:1]): F.append([ID[0, q[0], q[1]], ID[1, q[0], q[1]], ID[1, r_[0], r_[1]], ID[0, r_[0], r_[1]]])
    V = np.array(V); c3 = np.array((axis_c[0], axis_c[1], (z0 + z1) / 2))
    F = [f if (np.cross(V[f[2]] - V[f[0]], V[f[3]] - V[f[1]]) @ (V[f].mean(0) - c3) >= 0) != all(i >= (nu + 1) * (nv + 1) for i in f) else f[::-1] for f in F]
    W = bone(V) if callable(bone) else wone(len(V), **(bone if isinstance(bone, dict) else {bone: 1.0})); return part(name, kind, V, F, W, mirror=mirror)
def shield(u, v):
    """pointed at the bottom, square shoulders at the top"""
    w = 1 - .62 * ss(.45, 0., v)                     # narrows to the point
    return .5 + (u - .5) * w, v
def build():
    PARTS.clear()
    part('body', 'body', S, H, WB, mirror=False)
    # corset: magenta cups and the white band under them with a yellow V; open over the cleavage
    def chest(P):
        ax = np.abs(P[:, 0]); z = P[:, 2]
        low = 1.212 - .020 * ss(.03, 0, ax); top = 1.300 + .080 * ss(0, .062, ax) - .035 * ss(.075, .13, ax)
        return np.minimum.reduce([z - low, top - z, front(P) - .55])
    shell('corset', 'chest', chest, lambda P: .0045 + .002 * g(np.abs(P[:, 0]), .068, .04), where=lambda P: (np.abs(P[:, 0]) < .14) & (P[:, 2] > 1.17) & (P[:, 2] < 1.42))
    # black yoke round the neck base, a V to the gem in front
    def yoke(P):
        ax = np.abs(P[:, 0]); z = P[:, 2]; f = front(P); bot = f * (1.392 + .40 * ax) + (1 - f) * 1.405
        return np.minimum(z - bot, 1.452 - z)
    shell('yoke', 'yoke', yoke, .0035, where=lambda P: (P[:, 2] > 1.36) & (np.abs(P[:, 0]) < .14))
    tube('neck_band', 'yoke', [((0, -.018, z), ex, np.array((0, .15, 1.)) / np.linalg.norm((0, .15, 1.)) * 0 + ey, rx, ry, 2.2) for z, rx, ry in ((1.44, .046, .050), (1.47, .041, .046), (1.505, .043, .048), (1.512, .039, .044))], 'neck_01', n=16, close=(False, False), mirror=False)
    orb('gem', (0, -.118, 1.405), (0, -1, .25), .013, 'spine_03', ring=1.35, h=.7)
    # hip plates: white shields hanging at the sides of the hips
    plate_cyl('hip_plate', 'armor', (.090, -.040), .085, math.radians(55), math.radians(118), .855, 1.045, shield, {'thigh_l': .65, 'pelvis': .35}, off=.012)
    # small white plates with yellow diamonds on the front top of the stockings
    plate_cyl('stock_plate', 'armor', (.095, -.045), .060, math.radians(-12), math.radians(22), .775, .855, shield, 'thigh_l', nu=4, nv=6, off=.006)
    # knee and shin armour: lifted off the leg, a pointed knee cap in front, an orb of white on the outer side
    def shin(P): bk = ss(-.04, .0, P[:, 1] + .03); top = .640 - .055 * bk; return np.minimum(top - P[:, 2], P[:, 2] - .195)
    shell('shin', 'boot', shin, .0075, where=lambda P: P[:, 2] < .67)
    kc = np.array((.097, -.112, .600)); kn = np.array((0, -1., .10)); kn /= np.linalg.norm(kn); ka, kb, _ = frame(kn)
    def kshape(d): s = d.copy(); s[1] *= 1 + .55 * max(0., -d[1]) ** 2; return s
    cap('knee_cap', 'boot', kc, (ka, kb, kn), (.050, .085, .048), {'calf_l': .70, 'thigh_l': .30}, cover=.48, squash=kshape)
    plate_cyl('knee_side', 'armor', (.097, -.060), .058, math.radians(78), math.radians(112), .555, .625, lambda u, v: (.5 + (u - .5) * (1 - abs(2 * v - 1)), v), 'calf_l', nu=4, nv=6, off=.010)
    boot()
    # coat
    coat_top()
    VA, FA, KD, zs, n0 = coat_skirt(); ch = coat_chains(zs); Wd = skirt_weights(VA, zs, n0, ch)
    W = np.zeros((len(VA), len(BN) + len(ch) * 4), np.float32)
    part('coat_skirt', 'coat', VA, FA, None, mirror=False); PARTS[-1].update(kinds=KD, wdict=Wd, chains=ch)
    collar()
    # sleeves below the elbow: a magenta cuff widening to a big white turned-back cuff
    ac = lambda q: np.array((q, sm.arm(q)[0], sm.arm(q)[1]))
    tube('sleeve_cuff', 'cuff', [(ac(q), ey, ez, r, r * .96, 2.2) for q, r in ((.378, .044), (.42, .045), (.47, .047), (.51, .050), (.535, .052))], 'lowerarm_l', n=14, close=(False, False))
    tube('cuff_white', 'trim', [(ac(q), ey, ez, r, r * .96, 2.3) for q, r in ((.528, .050), (.531, .061), (.575, .064), (.578, .055), (.572, .047))], 'lowerarm_l', n=14, close=(False, False))
    # shoulder pads: angular caps riding on the upper arm
    pn = np.array((math.sin(math.radians(24)), 0, math.cos(math.radians(24)))); pa = ey; pb = np.cross(pn, pa)
    def pshape(d): s = d.copy(); s[0] *= 1 + .35 * max(0., d[0]); return s
    cap('shoulder_pad', 'pad', np.array((.150, -.022, 1.398)), (pa, pb, pn), (.068, .084, .060), 'upperarm_l', cover=.50, n=8, squash=pshape)
    ears(); hands()
    return PARTS
def boot():
    xs = lambda y: .111 + .010 * (-y) / .24
    sole = lambda y: I(y, [-.236, -.215, -.15, -.11, -.08, -.05, -.02, .022], [.014, .005, .005, .010, .033, .060, .066, .068])
    upper = lambda y: I(y, [-.236, -.215, -.17, -.13, -.10, -.07, -.03, .0, .022], [.030, .050, .064, .084, .128, .180, .192, .188, .176])
    hw = lambda y: I(y, [-.236, -.218, -.18, -.14, -.10, -.06, -.02, .012, .022], [.014, .034, .046, .050, .046, .042, .040, .036, .026])
    R = [((xs(y), y, (sole(y) + upper(y)) / 2), ex, ez, hw(y), (upper(y) - sole(y)) / 2, 2.6) for y in (-.236, -.226, -.212, -.192, -.170, -.148, -.126, -.104, -.082, -.060, -.036, -.012, .008, .022)]
    w = lambda V: wone(len(V), foot_l=1) * (1 - ss(-.118, -.150, V[:, 1]))[:, None] + wone(len(V), ball_l=1) * ss(-.118, -.150, V[:, 1])[:, None]
    tube('boot', 'boot', R, w, n=12, close=(True, True), out=lambda c: c - np.array((xs(c[1]), c[1], (sole(c[1]) + upper(c[1])) / 2)) + np.array((0, 1e-4 * (c[1] + .10), 0)))
    tube('heel', 'heel', [((.111, -.004 + .022, z_), ex, ey, hx, hy, 3.0) for z_, hx, hy in ((.070, .030, .030), (.050, .029, .029), (.0, .027, .027))], 'foot_l', n=8, close=(False, True))
    # ankle strap with a button outside
    tl = np.array((0, -.55, 1.)); tl /= np.linalg.norm(tl); c0 = np.array((.111, -.050, .150)); a_, b_ = ex, np.cross(tl, ex)
    tube('ankle_strap', 'trim', [(c0 + tl * q, a_, b_, rx, ry, 2.4) for q, rx, ry in ((-.012, .046, .060), (-.010, .051, .066), (.010, .051, .066), (.012, .046, .060))], 'foot_l', n=14, close=(False, False))
    orb('ankle_button', c0 + np.array((.053, .0, .0)), (1, -.1, 0), .010, 'foot_l', ring=1.3, h=.5, seg=10)
def ears():
    """magenta pods over the ears: a teardrop dome, point up and back, with a rim"""
    for sg, nm in ((1, 'l'), (-1, 'r')):
        n_ = np.array((sg, -.12, .05)); n_ /= np.linalg.norm(n_); c = np.array((.004 + sg * .113, -.036, 1.553)); up = np.array((0, .45, 1.)); up -= n_ * (up @ n_); up /= np.linalg.norm(up); sd = np.cross(n_, up)
        def tear(t, s): r = 1 - .45 * (1 + math.cos(t)) / 2 * 0; x = math.sin(t); y = -math.cos(t) + .65 * max(0, -math.cos(t)) ** 3 * 0; return np.array((s * .026 * x * (1 - .35 * max(0, math.cos(t))), s * .040 * (math.cos(t) * (1 + .25 * max(0, math.cos(t)))) ))
        R = []
        for s, h in ((1.0, -.010), (1.03, .004), (.92, .009), (.78, .012), (.55, .015), (.25, .016)):
            R.append([c + n_ * h + sd * tear(t, s)[0] + up * tear(t, s)[1] for t in np.linspace(0, 2 * math.pi, 17)[:-1]])
        V = [p for r in R for p in r]; m = 16; F = [[r * m + i, r * m + (i + 1) % m, (r + 1) * m + (i + 1) % m, (r + 1) * m + i] for r in range(len(R) - 1) for i in range(m)]
        k = len(V); V.append(c + n_ * .017); F += [[(len(R) - 1) * m + i, (len(R) - 1) * m + (i + 1) % m, k] for i in range(m)]
        k2 = len(V); V.append(c - n_ * .010); F += [[k2, (i + 1) % m, i] for i in range(m)]
        V = np.array(V); F = orient(V, F, lambda q: q - (c - n_ * .03)); part('ear_' + nm, 'ear', V, F, wone(len(V), head=1), mirror=False)
def hands():
    import solia_build as sb; from polykit import Mesh
    M = Mesh(); sb.hand(M); V = np.array(M.v); Js = {k: np.array(v) for k, v in json.load(open('work/sol5/bones.json')).items()}
    ch = {'hand_l': 'middle_01_l'}
    for f_, e in (('index', 'Index'), ('middle', 'Middle'), ('ring', 'Ring'), ('pinky', 'Pinky'), ('thumb', 'Thumb')): ch.update({f'{f_}_01_l': f'{f_}_02_l', f'{f_}_02_l': f'{f_}_03_l', f'{f_}_03_l': f'mixamorig:LeftHand{e}4'})
    def fr(Jx, b): h = Jx[b]; d = Jx[ch[b]] - h; L = np.linalg.norm(d); x = d / L; y = np.cross((0, 0, 1.), x); y /= np.linalg.norm(y); return h, np.stack([x, y, np.cross(x, y)], 1), L
    out = np.zeros_like(V); W = np.zeros((len(V), len(BN)), np.float32)
    for b in ch:
        hA, RA, LA = fr(Js, b); hB, RB, LB = fr(J, b); loc = (V - hA) @ RA; loc[:, 0] *= LB / LA; loc[:, 1:] *= (1.0, .92) if b == 'hand_l' else (1.0, 1.0); q = hB + loc @ RB.T
        for i, w in enumerate(M.w):
            k = w.get(b, 0) + (w.get('lowerarm_l', 0) if b == 'hand_l' else 0)
            if k: s_ = sum(w.values()); out[i] += q[i] * k / s_; W[i, bi[b]] += k / s_
    part('hand', 'hand', out, [list(f) for f in M.f], W)
KCOL = dict(body=(205, 120, 150), chest=(220, 80, 230), yoke=(40, 30, 35), armor=(245, 245, 245), metal=(160, 160, 165), orb=(150, 80, 240), boot=(220, 80, 230), heel=(240, 240, 240),
            hand=(220, 80, 230), trim=(245, 245, 245), coat=(200, 60, 130), lining=(130, 40, 90), cuff=(220, 80, 230), pad=(220, 80, 230), ear=(220, 80, 230), hair=(230, 225, 235))
def merged(P=None, mirror=True):
    V = []; F = []; C = []; o = 0
    for p in (P or PARTS):
        for sx in ((1, -1) if (p['mirror'] and mirror) else (1,)):
            V.append(p['V'] * (sx, 1, 1)); F += [[i + o for i in (f if sx > 0 else f[::-1])] for f in p['F']]
            C += [KCOL[k] for k in p['kinds']] if 'kinds' in p else [KCOL[p['kind']]] * len(p['F']); o += len(p['V'])
    return np.concatenate(V), F, C
if __name__ == '__main__':
    import cv2; from zr import render
    build(); V, F, C = merged(); print('parts', [(p['name'], len(p['V'])) for p in PARTS]); print('triangles', sum(len(f) - 2 for f in F))
    a = [render(V, F, C, v, k=.00135, size=(1240 if v in ('front', 'back') else 600, 1340), z0=1.75) for v in ('front', 'left', 'back', 'q34')]; cv2.imwrite('/tmp/ca.jpg', np.hstack(a), [1, 88])
