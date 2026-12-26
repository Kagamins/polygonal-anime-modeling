# polygonal-anime-modeling / scripts/00_common/polykit.py
# Origin: Solia v1-v4, 16-17 Dec (original file sol5/polykit.py).
# What: Quad-modelling kit: rings, lofts, bridge, caps, mirror+weld, relax, Catmull-Clark matrix, checks. Used by the Solia builds.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P polykit.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""polykit - small quad-modelling kit for stylised characters (Blender bpy + numpy).
Frame: Blender, Z up, character faces -Y, character's left = +X. Build the +X half, mirror() makes the other.
A Surf is a body surface P(u, v); armour is drawn ON it as 4-sided plates whose outlines are traced from the concept."""
import math, re, numpy as np
from scipy.interpolate import PchipInterpolator

pi = math.pi
# Chains that exist once per side but carry only a number: prefix -> how many in all. Add yours here before mirroring, or the mirrored half stays tied to the left chains (Leon's coat bunched up in every sprint, 22 Dec 2026).
SIDE_CHAINS = {'Acc_Coat_': 8}
def lerp(a, b, t): return a + (b - a) * t
def sstep(a, b, x):
    t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)

class Table:
    """rows of (v, a, b, c ...) -> smooth monotone interpolation"""
    def __init__(s, rows):
        r = np.array(sorted(rows), float); s.f = PchipInterpolator(r[:, 0], r[:, 1:], axis=0); s.lo, s.hi = r[0, 0], r[-1, 0]
    def __call__(s, v): return s.f(min(s.hi, max(s.lo, v)))

class Loft:
    """upright limb / torso. rows: z, x0, x1, yfront, yback[, n]; u = 0 front, pi/2 outer (+x), pi back"""
    def __init__(s, rows, extra=None, n=2.2):
        s.t = Table([tuple(r) + ((n,) if len(r) == 5 else ()) for r in rows]); s.extra = extra
    def par(s, z):
        x0, x1, yf, yb, n = s.t(z); return (x0 + x1) / 2, (x1 - x0) / 2, (yf + yb) / 2, (yb - yf) / 2, n
    def __call__(s, u, z):
        cx, w, cy, d, n = s.par(z); a, b = math.sin(u), math.cos(u); e = 2 / n
        p = np.array([cx + w * math.copysign(abs(a) ** e, a), cy - d * math.copysign(abs(b) ** e, b), z])
        return s.extra(p, u) if s.extra else p
    def ux(s, x, z, back=False):
        cx, w, cy, d, n = s.par(z); q = max(-1, min(1, (x - cx) / w))
        a = math.asin(math.copysign(abs(q) ** (n / 2), q)); return pi - a if back else a
    def uy(s, y, z):
        cx, w, cy, d, n = s.par(z); q = max(-1, min(1, (cy - y) / d)); return math.acos(math.copysign(abs(q) ** (n / 2), q))

class Arm:
    """limb along +x. rows: x, yc, zc, ry, rz; u = 0 front (-y), pi/2 top"""
    def __init__(s, rows, n=2.2): s.t = Table(rows); s.n = n
    def __call__(s, u, x):
        yc, zc, ry, rz = s.t(x); a, b = math.sin(u), math.cos(u); e = 2 / s.n
        return np.array([x, yc - ry * math.copysign(abs(b) ** e, b), zc + rz * math.copysign(abs(a) ** e, a)])

class Fn:
    def __init__(s, f): s.f = f
    def __call__(s, u, v): return np.asarray(s.f(u, v), float)

def normal(S, u, v, ref=None, e=2e-3):
    du, dv = S(u + e, v) - S(u - e, v), S(u, v + e) - S(u, v - e)
    n = np.cross(du, dv); l = np.linalg.norm(n)
    if l < 1e-12: n = np.array([0, 0, 1.]); l = 1
    n = n / l
    if ref is not None and np.dot(n, S(u, v) - ref(u, v)) < 0: n = -n
    return n

class Mesh:
    def __init__(s): s.v, s.f, s.m, s.w, s.uv, s.isl, s.tag = [], [], [], [], [], 0, []
    def add(s, verts, faces, mat, weight, uvs=None, out=None, tag=None):
        """weight: bone name, or f(p)->{bone: w}. uvs: per-vertex (u, v) in metres. out: orient so normals point along out(center)"""
        o = len(s.v); P = [np.asarray(p, float) for p in verts]
        if out is not None:
            t = 0
            for f in faces:
                q = [P[i] for i in f]; c = sum(q) / len(q); n = np.cross(q[2] - q[0], q[-1] - q[1]) if len(q) > 3 else np.cross(q[1] - q[0], q[2] - q[0])
                t += np.dot(n, out(c) if callable(out) else out)
            if t < 0: faces = [tuple(reversed(f)) for f in faces]
        s.v += P; s.tag += [tag] * len(P)
        s.w += [({weight: 1.0} if isinstance(weight, str) else weight(p)) for p in P]
        for k, f in enumerate(faces):
            s.f.append(tuple(i + o for i in f)); s.m.append(mat[k] if isinstance(mat, list) else mat)
            s.uv.append([(tuple(uvs[i]) if isinstance(uvs[i][0], str) else (uvs[i][0], uvs[i][1], s.isl)) if uvs is not None else (0, 0, s.isl) for i in f])
        s.isl += 1; return o
    def mirror(s, start=0, fstart=0):
        def sw(b):
            m = re.match(r'(.*?_)(\d+)(_.*)$', b)                      # numbered chains: 1..n/2 on the left, the rest on the right
            if m and m[1] in SIDE_CHAINS:
                n = SIDE_CHAINS[m[1]]; return m[1] + str((int(m[2]) - 1 + n // 2) % n + 1) + m[3]
            return b[:-2] + '_r' if b.endswith('_l') else b[:-2] + '_l' if b.endswith('_r') else b.replace('Left', 'Right')
        n, o = len(s.v), len(s.v) - start
        for i in range(start, n):
            s.v.append(s.v[i] * np.array([-1, 1, 1])); s.w.append({sw(b): x for b, x in s.w[i].items()}); s.tag.append(s.tag[i])
        base = s.isl
        for k in range(fstart, len(s.f)):
            s.f.append(tuple(reversed([i + o for i in s.f[k]]))); s.m.append(s.m[k])
            s.uv.append([((a, 1 - b, c) if b < 1 else (a, b, c)) if isinstance(a, str) else (-a, b, c + base) for a, b, c in reversed(s.uv[k])])
        s.isl = base * 2
    def weld(s, eps=1e-5):
        key, mp, nv, nw, nt = {}, [], [], [], []
        for i, p in enumerate(s.v):
            k = tuple(np.round(p / eps).astype(int))
            if k not in key: key[k] = len(nv); nv.append(p); nw.append(s.w[i]); nt.append(s.tag[i])
            mp.append(key[k])
        s.v, s.w, s.tag = nv, nw, nt; F, M, U = [], [], []
        for f, m, u in zip(s.f, s.m, s.uv):
            g = [mp[i] for i in f]; keep = [i for i in range(len(g)) if g[i] != g[i - 1]]
            if len(set(g[i] for i in keep)) >= 3: F.append(tuple(g[i] for i in keep)); M.append(m); U.append([u[i] for i in keep])
        s.f, s.m, s.uv = F, M, U

def _edge(keys, S3, svals):
    """polyline (u, v) keys -> points at svals; interior keys snap to the nearest interior sample so corners stay crisp"""
    K = np.array(keys, float); L = np.r_[0, np.cumsum([np.linalg.norm(S3(*K[i + 1]) - S3(*K[i])) for i in range(len(K) - 1)])]; L /= max(L[-1], 1e-9)
    ks = [0.0]; used = {0, len(svals) - 1}
    for l in L[1:-1]:
        c = [i for i in range(1, len(svals) - 1) if i not in used and svals[i] > ks[-1]]
        if not c: ks.append(min(l, .999)); continue
        j = min(c, key=lambda i: abs(svals[i] - l)); used.add(j); ks.append(svals[j])
    ks.append(1.0)
    return np.c_[np.interp(svals, ks, K[:, 0]), np.interp(svals, ks, K[:, 1])]

QS = .0210                                          # edge length of an armour quad (metres)
def _calm(UV_, lockrows, lockcols, S, its=140, wrap=False):
    """relax a grid of (u, v) so a kink in an edge fades out towards the middle instead of running through the whole plate"""
    G = np.array(UV_, float); nb, na = G.shape[:2]; j = [k for k in range(nb) if k not in lockrows]; i = [k for k in range(na) if k not in lockcols]
    if not j or (not i and not wrap): return G
    J, I = np.ix_(j, i); q = G[nb // 2, na // 2]; e = 1e-3; su = np.linalg.norm(S(q[0] + e, q[1]) - S(*q)) / e; sv = np.linalg.norm(S(q[0], q[1] + e) - S(*q)) / e
    dj = np.linalg.norm((G[0, na // 2] - G[-1, na // 2]) * [su, sv]) / max(nb - 1, 1); di = np.linalg.norm((G[nb // 2, 0] - G[nb // 2, -1]) * [su, sv]) / max(na - 1, 1) if not wrap else dj; a, b = 1 / max(dj, 1e-4) ** 2, 1 / max(di, 1e-4) ** 2
    for _ in range(its): G[J, I] = (a * (G[np.array(J) - 1, I] + G[np.array(J) + 1, I]) + b * (G[J, np.array(I) - 1] + G[J, np.array(I) + 1])) / (2 * a + 2 * b)
    return G
def plate(M, S, top, right, bottom, left, nu, nv, mat, weight, h=.008, bev=.003, base=-.004, dome=0, ref=None, flip=False, tag=None, sym=None, keep=False):
    """bevelled 4-sided armour plate on S. top/bottom run left->right, left/right run top->bottom, points are (u, v) on S"""
    L = lambda e: sum(np.linalg.norm(S(*e[i + 1]) - S(*e[i])) for i in range(len(e) - 1))
    wu, wv = max(L(top), L(bottom), 1e-4), max(L(left), L(right), 1e-4)
    if QS and not keep: nu, nv = max(len(top) - 1, len(bottom) - 1, round(wu / QS), 1), max(len(left) - 1, len(right) - 1, round(wv / QS), 1)
    g = lambda n, w: np.r_[0, min(bev / w, .3 / n), np.arange(1, n) / n, 1 - min(bev / w, .3 / n), 1] if bev else np.arange(n + 1) / n
    a, b = g(nu, wu), g(nv, wv)
    if sym and bev:                               # this side lies on the mirror plane: no bevel, no wall
        if sym == 'left': a = np.delete(a, 1)
        if sym == 'right': a = np.delete(a, -2)
        if sym == 'bottom': b = np.delete(b, -2)
    T, B, Lf, R = _edge(top, S, a), _edge(bottom, S, a), _edge(left, S, b), _edge(right, S, b)
    na, nb = len(a), len(b); V, UV, idx = [], [], {}
    sgn = -1 if flip else 1
    GR = np.array([[(1 - t) * T[i] + t * B[i] + (1 - s_) * Lf[j] + s_ * R[j] - ((1 - s_) * (1 - t) * T[0] + s_ * (1 - t) * T[-1] + (1 - s_) * t * B[0] + s_ * t * B[-1]) for i, s_ in enumerate(a)] for j, t in enumerate(b)])
    k_ = 2 if bev else 1; GR = _calm(GR, set(range(k_ if sym != 'top' else 1)) | set(range(nb - (1 if sym == 'bottom' else k_), nb)), set(range(1 if sym == 'left' else k_)) | set(range(na - (1 if sym == 'right' else k_), na)), S)
    for j, t in enumerate(b):
        for i, s_ in enumerate(a):
            uv = GR[j, i]
            rim = (i == 0 and sym != 'left') or (i == na - 1 and sym != 'right') or j == 0 or (j == nb - 1 and sym != 'bottom')
            p = S(*uv); n = normal(S, *uv, ref) * sgn
            idx[i, j] = len(V); V.append(p + n * ((h - bev * .8 if rim and bev else h) + dome * math.sin(pi * s_) ** .8 * math.sin(pi * t) ** .8)); UV.append((s_ * wu, -t * wv))
    F = [(idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]) for j in range(nb - 1) for i in range(na - 1)]
    loop = [(i, 0) for i in range(na - 1)] + [(na - 1, j) for j in range(nb - 1)] + [(i, nb - 1) for i in range(na - 1, 0, -1)] + [(0, j) for j in range(nb - 1, 0, -1)]
    if base is not None:
        low = []
        for (i, j) in loop:
            s_, t = a[i], b[j]; uv = (1 - t) * T[i] + t * B[i] if j in (0, nb - 1) else (1 - s_) * Lf[j] + s_ * R[j]
            low.append(len(V)); V.append(S(*uv) + normal(S, *uv, ref) * sgn * base); k = h - base
            q = UV[idx[i, j]]; UV.append((q[0] + (-k if i == 0 else k if i == na - 1 else 0), q[1] + (k if j == 0 else -k if j == nb - 1 else 0)))
        for k in range(len(loop)):
            p_, q_ = loop[k], loop[(k + 1) % len(loop)]
            if (sym == 'left' and p_[0] == q_[0] == 0) or (sym == 'right' and p_[0] == q_[0] == na - 1) or (sym == 'bottom' and p_[1] == q_[1] == nb - 1): continue
            F.append((idx[loop[k]], low[k], low[(k + 1) % len(low)], idx[loop[(k + 1) % len(loop)]]))
    if sym:
        for i, p in enumerate(V):
            if abs(p[0]) < 4e-4: p[0] = 0
    i0, j0 = na // 2, nb // 2; uv = (T[i0] + B[i0]) / 2; nn = normal(S, *uv, ref) * sgn
    c = F[(j0 - 1) * (na - 1) + i0 - 1]; q = [V[i] for i in c]
    if np.dot(np.cross(q[2] - q[0], q[3] - q[1]), nn) < 0: F = [tuple(reversed(f)) for f in F]
    return M.add(V, F, mat, weight, UV, tag=tag)

def ring(M, S, top, bottom, nu, nv, mat, weight, h=.008, bev=.003, base=-.004, ref=None, prof=None, flip=False, cap=False):
    """closed band round a limb; top/bottom = [(u, v), ...] keys over one turn (u from u0 to u0 + 2pi, first v = last v)"""
    if QS: pr_ = sum(np.linalg.norm(S(*top[i + 1]) - S(*top[i])) for i in range(len(top) - 1)); nu = max(len(top) - 1, len(bottom) - 1, 2 * round(pr_ / QS / 2), 12)
    a = np.arange(nu + 1) / nu; T, B = _edge(top, S, a), _edge(bottom, S, a); sgn = -1 if flip else 1
    if QS: nv = max(1, round(np.mean([np.linalg.norm(S(*T[i]) - S(*B[i])) for i in range(nu)]) / QS))
    wv = np.mean([np.linalg.norm(S(*T[i]) - S(*B[i])) for i in range(nu)]); bt = [0] + [min(bev / wv, .3 / nv)] + [k / nv for k in range(1, nv)] + [1 - min(bev / wv, .3 / nv)] + [1]
    rows = [(0, base)] + [(t, h - bev * .8 if t in (0, 1) else h + (prof(t) if prof else 0)) for t in bt] + [(1, base)]
    turn = np.array([T[-1][0] - T[0][0], 0]); G = np.array([[(1 - t) * T[i] + t * B[i] for i in range(nu)] for t in bt]); E_ = np.concatenate([G[:, -1:] - turn, G, G[:, :1] + turn], 1)
    for _ in range(140):                                # same as _calm, round a closed band
        E_[2:-2, 1:-1] = (E_[1:-3, 1:-1] + E_[3:-1, 1:-1] + .8 * (E_[2:-2, :-2] + E_[2:-2, 2:])) / 3.6; E_[:, 0] = E_[:, -2] - turn; E_[:, -1] = E_[:, 1] + turn
    Gr = E_[:, 1:]; Gr = np.concatenate([Gr[:1], Gr, Gr[-1:]], 0)
    V, UV, F = [], [], []; per = np.linalg.norm(S(T[0][0], T[0][1]) - S(T[0][0] + pi, T[0][1])) * pi
    for j, (t, o) in enumerate(rows):
        for i in range(nu + 1):
            uv = Gr[j, i]; V.append(S(*uv) + normal(S, *uv, ref) * sgn * o)
            UV.append((i / nu * per, -t * wv + (h - base if j == 0 else base - h if j == len(rows) - 1 else 0)))
    W = nu + 1
    for j in range(len(rows) - 1):
        for i in range(nu): F.append((j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i))
    k = (len(rows) // 2) * nu; q = [V[i] for i in F[k]]; c = sum(q) / 4
    uv = (T[0] + B[0]) / 2
    if np.dot(np.cross(q[2] - q[0], q[3] - q[1]), normal(S, *uv, ref) * sgn) < 0: F = [tuple(reversed(f)) for f in F]
    return M.add(V, F, mat, weight, UV)

def loft(M, rings, mat, weight, cap0=False, cap1=False, closed=True, out=None):
    """bridge equal-count point loops; mat may be a function (ring j, side i) -> material"""
    n = len(rings[0]); W = n + 1 if closed else n; V, UV, F, Ms = [], [], [], []; L = 0
    for j, r in enumerate(rings):
        if j: L += np.mean([np.linalg.norm(np.subtract(r[i], rings[j - 1][i])) for i in range(n)])
        acc = 0
        for i in range(W):
            if i: acc += np.linalg.norm(np.subtract(r[i % n], r[i - 1]))
            V.append(np.array(r[i % n], float)); UV.append((acc, -L))
    for j in range(len(rings) - 1):
        for i in range(W - 1): F.append((j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i)); Ms.append(mat(j, i) if callable(mat) else mat)
    for on, j in ((cap0, 0), (cap1, len(rings) - 1)):
        if on:   # quad cap: zip opposite sides of the loop
            base = j * W; k = len(V)
            c = np.mean([V[base + i] for i in range(n)], 0)
            ids = [base + i for i in range(n)]; m = n // 2
            V2 = []
            q0 = V[base] - c; e1 = q0 / (np.linalg.norm(q0) + 1e-9); q1 = V[base + n // 4] - c; e2 = q1 - e1 * np.dot(q1, e1); e2 /= np.linalg.norm(e2) + 1e-9
            for i in range(n): V.append(V[base + i].copy()); d = V[-1] - c; UV.append((np.dot(d, e1) - .6 - .6 * (j > 0), np.dot(d, e2)))      # caps get their own flat island
            for i in range(m - 1):
                a_, b_, c_, d_ = i, i + 1, n - 2 - i, n - 1 - i
                if len({a_, b_, c_, d_}) == 4: F.append((k + a_, k + b_, k + c_, k + d_) if j else (k + d_, k + c_, k + b_, k + a_)); Ms.append(mat(j if j == 0 else j - 1, i) if callable(mat) else mat)
    cen = [np.mean(np.array(r, float), 0) for r in rings]; C = np.array(cen)
    if out is None: out = lambda c: c - C[np.argmin(np.linalg.norm(C - c, axis=1))]
    return M.add(V, F, Ms, weight, UV, out=out)

def catmull(P, n):
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for t in np.linspace(0, len(P) - 1, n):
        i = min(int(t), len(P) - 2); f = t - i; a, b, c, d = Q[i:i + 4]
        out.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    return np.array(out)

def clump(M, pts, w, th, center, mat='mat_hair', weight='head', n=9, twist=0, root=.55, peak=.4, tag='hair', belly=.35, sharp=1.45):
    """tapered hair / ribbon lock: path points, half width, thickness; flat side faces away from `center`"""
    C = catmull(pts, n); R = []; center = center if callable(center) else np.asarray(center, float)
    for i, p in enumerate(C):
        t = i / (n - 1); T = C[min(i + 1, n - 1)] - C[max(i - 1, 0)]; T /= np.linalg.norm(T)
        ax = center(p) if callable(center) else center
        N = p - ax; N = N - T * np.dot(N, T); N /= np.linalg.norm(N) + 1e-9; W = np.cross(T, N)
        a = twist * t; N, W = N * math.cos(a) + W * math.sin(a), W * math.cos(a) - N * math.sin(a)
        k = lerp(root, 1, sstep(0, peak, t)) if t < peak else max(0, 1 - ((t - peak) / (1 - peak)) ** sharp)
        k = max(k, .02); q = w * k; h = th * (k ** .7)
        R.append([p - W * q, p - W * q * .55 + N * h * .75, p + N * h, p + W * q * .55 + N * h * .75, p + W * q, p - N * h * belly])
    return loft(M, R, mat, weight, cap0=True)

def _resample(P, n):
    P = np.array(P, float); C = catmull(P, 8 * len(P)) if len(P) > 2 else P; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    s = np.linspace(0, L[-1], n); return np.stack([np.interp(s, L, C[:, i]) for i in range(C.shape[1])], 1)

def shell(M, on, curves, tips, nu=4, nr=8, nt=7, off=0.0, bulge=.005, th=.010, mat='mat_hair', weight='head', crease=None, jt=0, flare=None):
    """Hair as ONE sheet that splits into points near its ends.
    on(az, z, off) -> point on the hair volume. curves: K + 1 boundary lines [(az, z), ...] from the root to the split; neighbours share them,
    so the sheet above the split is continuous. tips: K dicts(p=tip, via=optional control point, w1=optional width direction at the tip, sharp=1.3)."""
    K = len(tips); C = []
    for c in curves:                                           # rows an even distance apart on the head, along a smooth line
        c = np.array(c, float); u = np.linspace(0, len(c) - 1, 80); q = np.array([np.interp(u, range(len(c)), c[:, i]) for i in (0, 1)]).T
        for _ in range(60): q[1:-1] = (q[:-2] + q[2:]) / 2 * .5 + q[1:-1] * .5
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff([on(a_, b_, off) for a_, b_ in q], axis=0), axis=1))]; t = np.linspace(0, s[-1], nr); C.append(np.array([np.interp(t, s, q[:, i]) for i in (0, 1)]).T)
    V, UV, F, cr = [], [], [], []
    grid = {}; walls = []
    def put(p, uv, c): V.append(np.array(p, float)); UV.append(uv); cr.append(c); return len(V) - 1
    for j in range(nr):                                        # shared sheet
        ramp = sstep(0, .55, j / (nr - 1))
        for k in range(K):
            for i in range(nu + (k == K - 1)):
                if j < jt and i % 2: continue
                f = i / nu; a = C[k][j] * (1 - f) + C[k + 1][j] * f
                grid[j, k * nu + i] = put(on(a[0], a[1], off + bulge * ramp * math.sin(pi * f) ** .7 + (0 if flare is None else (flare[k] * (1 - sstep(0, 1, f)) + flare[k + 1] * sstep(0, 1, f)) * (j / (nr - 1)) ** 2.4)), (k * .05 + f * .045, -j * .02), 1.0 if i == 0 else 0.0)
    cr_end = grid[0, K * nu]; 
    for j in range(nr): cr[grid[j, K * nu]] = 1.0
    for j in range(nr - 1):
        if j == nr // 2: mark = len(F)
        for c in range(K * nu):
            if j < jt:                                         # crown: half the columns, with a row of triangles where they double
                if c % 2: continue
                A_, B_ = grid[j, c], grid[j, c + 2]
                if j < jt - 1: F.append((A_, B_, grid[j + 1, c + 2], grid[j + 1, c]))
                elif (c // 2) % 2: F.append((A_, B_, grid[j + 1, c + 2], grid[j + 1, c + 1])); F.append((A_, grid[j + 1, c + 1], grid[j + 1, c]))
                else: F.append((A_, B_, grid[j + 1, c + 1], grid[j + 1, c])); F.append((B_, grid[j + 1, c + 2], grid[j + 1, c + 1]))
            else: F.append((grid[j, c], grid[j, c + 1], grid[j + 1, c + 1], grid[j + 1, c]))
    for k, t in enumerate(tips):                               # each lock runs on from its part of the last row
        ids = [grid[nr - 1, k * nu + i] for i in range(nu + 1)]; up = [grid[nr - 2, k * nu + i] for i in range(nu + 1)]
        E0, E1 = V[ids[0]], V[ids[-1]]; c0 = (E0 + E1) / 2; cu = (V[up[0]] + V[up[-1]]) / 2; W0 = E1 - E0; w0 = np.linalg.norm(W0); W0 = W0 / w0; tip = np.array(t['p'], float)
        if 'via' in t: P = [cu, c0, np.array(t['via'], float), tip]
        else: d = (c0 - cu) / np.linalg.norm(c0 - cu); P = [cu, c0, c0 + d * np.linalg.norm(tip - c0) * .45, tip]
        cc = _resample(catmull(P, 40)[14:], nt + 1); cc[0] = c0
        W1 = np.array(t.get('w1', W0), float); W1 = W1 / np.linalg.norm(W1); W1 = W1 if np.dot(W1, W0) > -.2 else -W1
        sh = t.get('sharp', 1.0); T0 = (c0 - cu) / np.linalg.norm(c0 - cu); sl = [float(np.dot(V[i] - c0, T0)) for i in ids]; prev = ids; inner_prev = None; res = [V[i_] - c0 - W0 * w0 * (n_ / nu - .5) for n_, i_ in enumerate(ids)]; mid0 = np.mean([V[i] for i in ids[1:-1]], 0) - c0
        for q in range(1, nt + 1):
            s = q / nt; T = cc[min(q + 1, nt)] - cc[q - 1]; T = T / np.linalg.norm(T); W = W0 * (1 - sstep(.1, t.get('tw', 1.0), s)) + W1 * sstep(.1, t.get('tw', 1.0), s); W = W - T * np.dot(W, T) * sstep(0, .60, s); W /= np.linalg.norm(W)
            N = np.cross(W, T); N /= np.linalg.norm(N); N = N if np.dot(N, mid0) > 0 or q > 1 else -N
            if q == 1: sgn = 1 if np.dot(np.cross(W, T), mid0) > 0 else -1
            N = np.cross(W, T) * sgn; N /= np.linalg.norm(N); w = w0 * max(0, 1 - s ** sh) ** t.get('pw', 1.0) * (1 + t.get('fat', 0) * math.sin(pi * s) ** 2); h = (bulge + .35 * th) * max(0, 1 - s ** 2.2) ** .7 * (1 - (1 - s) ** 3)
            if q == nt:
                z = put(cc[q], (k * .05 + .022, -(nr + q) * .02), 0.0)
                for i in range(nu): F.append((prev[i], prev[i + 1], z))
                if inner_prev:
                    full = [prev[0]] + inner_prev + [prev[-1]]
                    for i in range(len(full) - 1): F.append((full[i + 1], full[i], z))
                break
            cur = [put(cc[q] + res[i] * (1 - s) ** 3 + W * w * (i / nu - .5) + N * h * math.sin(pi * i / nu) ** .75, (k * .05 + .0225 + .045 * (i / nu - .5) * (w / w0), -(nr + q) * .02), 0.0) for i in range(nu + 1)]
            for i in range(nu): F.append((prev[i], prev[i + 1], cur[i + 1], cur[i]))
            hi = th * .55 * max(0, 1 - s ** 2) ** .6; inn = [put(cc[q] + T * (sl[0] * (1 - f) + sl[-1] * f) * (1 - s) ** 2 + W * w * (f - .5) - N * hi * math.sin(pi * f) ** .75, (k * .05 + .0225 + .045 * (f - .5), -(nr + q) * .02 - 1.5), 0.0) for f in (.33, .67)]
            if inner_prev is None:                             # close the underside back up into the sheet
                base = [put(V[ids[0]] * (1 - f) + V[ids[-1]] * f - np.cross(W0, (c0 - cu) / np.linalg.norm(c0 - cu)) * sgn * th * .5, (k * .05 + .0225 + .045 * (f - .5), -nr * .02 - 1.5), 0.0) for f in (.33, .67)]; inner_prev = base
            a_ = [prev[0]] + inner_prev + [prev[-1]]; b_ = [cur[0]] + inn + [cur[-1]]
            for i in range(3): F.append((a_[i + 1], a_[i], b_[i], b_[i + 1]))
            prev, inner_prev = cur, inn
    rows = list(range(nr)); lin = {}      # lining: without an inner side the sheet shows its outline hull from within
    for j in rows:
        for c in range(0, K * nu + 1, 2):
            i = grid[j, c]; q_ = 2 if j < jt else 1; u_ = V[grid[j, min(c + q_, K * nu)]] - V[grid[j, max(c - q_, 0)]]; v_ = V[grid[min(j + 1, nr - 1), c]] - V[grid[max(j - 1, 0), c]]; n_ = np.cross(v_, u_); l_ = np.linalg.norm(n_); n_ = n_ / l_ if l_ > 1e-9 else np.zeros(3)
            if np.dot(n_, V[i] - np.array([0, .035, 1.60])) < 0: n_ = -n_
            lin[j, c] = put(V[i] - n_ * .0035, (c / nu * .05, -j * .02 - 3), 0.0)
    for a_, b_ in zip(rows, rows[1:]):
        for c in range(0, K * nu, 2): F.append((lin[a_, c + 2], lin[a_, c], lin[b_, c], lin[b_, c + 2]))
    for c, c2 in ((0, 2), (K * nu, K * nu - 2)):                # close the two open side edges, so no dark inside shows at the parting
        a_ = [put(V[grid[j, c]], (-.02 + c * .001, -j * .02 - 6), 0.0) for j in rows]; b_ = [put(V[lin[j, c]], (-.02 + c * .001 + .0035, -j * .02 - 6), 0.0) for j in rows]
        for j in range(nr - 1):
            f_ = (a_[j], a_[j + 1], b_[j + 1], b_[j]); q_ = [V[i] for i in f_]; F_flip = np.dot(np.cross(q_[2] - q_[0], q_[3] - q_[1]), V[grid[j, c]] - V[grid[j, c2]]) < 0; walls.append(tuple(reversed(f_)) if F_flip else f_)
    f = F[mark]; q = [V[i] for i in f]; c = sum(q) / 4
    if np.dot(np.cross(q[2] - q[0], q[3] - q[1]), c - np.array([0, .035, 1.60])) < 0: F = [tuple(reversed(f)) for f in F]
    F += walls
    o = M.add(V, F, mat, weight, UV, tag='hair')
    if not hasattr(M, 'crease'): M.crease = {}
    for i, c in enumerate(cr): M.crease[o + i] = c
    return o
