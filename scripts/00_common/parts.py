# polygonal-anime-modeling / scripts/00_common/parts.py
# Origin: Silver 19 Dec, Cyber Agent 19 Dec (original file ca/parts.py).
# What: Generic outfit parts as numbers: body at smooth level, plates lifted off it (shell), turned tubes, caps, orbs, frames, hands, weights. Reads cage.npz, skin.npz, clips.npz, bones.json from the working folder.
# Local imports: smeasure (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/sol5
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P parts.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Silver's parts as plain numbers (points, quads, weights): the body at its smooth level, plates lifted off it, turned tubes, caps, orbs, hands and heeled boots.
Blender frame, metres, she faces -Y, her left is +X. Everything is built for her left side and mirrored, except what lies on the middle."""
import numpy as np, math, json, sys, os
sys.path.append(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import smeasure as sm
D = math.radians; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); g = lambda x, m, s: np.exp(-.5 * ((np.asarray(x, float) - m) / s) ** 2)
d_ = np.load('cage.npz'); S = d_['S']; H = [list(map(int, f)) for f in d_['H']]; WB = np.load('skin.npz')['W']; BN = [str(b) for b in np.load('clips.npz')['names']]; bi = {b: i for i, b in enumerate(BN)}
J = {k: np.array(v) for k, v in json.load(open('bones.json')).items()}
def vnorm(V, F):
    N = np.zeros_like(V)
    for f in F:
        q = V[f]; n = np.cross(q[2] - q[0], q[3 % len(f)] - q[1]) if len(f) > 3 else np.cross(q[1] - q[0], q[2] - q[0])
        N[f] += n
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
NS = vnorm(S, H)
NB = [set() for _ in S]
for f in H:
    for a, b in zip(f, f[1:] + f[:1]): NB[a].add(b); NB[b].add(a)
PARTS = []
def wone(n, **bw):
    W = np.zeros((n, len(BN)), np.float32)
    for b, w in bw.items(): W[:, bi[b]] = w
    return W
def part(name, kind, V, F, W, mirror=True, smooth=True):
    V = np.asarray(V, float); F = [list(f) for f in F]; PARTS.append(dict(name=name, kind=kind, V=V, F=F, W=None if W is None else np.asarray(W, np.float32), mirror=mirror, smooth=smooth)); return PARTS[-1]
def orient(V, F, out):
    """wind every face so that it looks along out(centre)"""
    G = []
    for f in F:
        q = V[f]; c = q.mean(0); n = np.cross(q[2] - q[0], q[3 % len(f)] - q[1]) if len(f) > 3 else np.cross(q[1] - q[0], q[2] - q[0]); G.append(f if n @ out(c) >= 0 else f[::-1])
    return G
# ---------------------------------------------------------------- a plate lifted off the body
def shell(name, kind, inside, off, lip=.55, wall=.004, where=None, mirror=False):
    """the body's faces where inside(p) > 0, lifted `off` along the normals. The rim is slid onto the line inside = 0, lowered a little (a rounded lip) and walled down into the body.
    It keeps the body's own weights, so it bends, and swings, exactly with what is under it."""
    f = inside(S); ok = np.ones(len(S), bool) if where is None else where(S)
    sel = [k for k, q in enumerate(H) if f[q].mean() > 0 and ok[q].all()]; used = sorted({i for k in sel for i in H[k]}); us = set(used); P = S.copy()
    cnt = {}
    for k in sel:
        for a, b in zip(H[k], H[k][1:] + H[k][:1]): cnt[(min(a, b), max(a, b))] = cnt.get((min(a, b), max(a, b)), 0) + 1
    rim = {i for e, c in cnt.items() if c == 1 for i in e}
    for i in rim:                                   # slide the rim onto the line
        q = [j for j in NB[i] if f[j] * f[i] < 0 and ((j in us) if f[i] < 0 else True)]
        if q: P[i] = np.mean([S[i] + (S[j] - S[i]) * min(.95, f[i] / (f[i] - f[j])) for j in q], 0)
    o = off(P) if callable(off) else np.full(len(S), off); ix = {v: n for n, v in enumerate(used)}; nr = len(used); rl = sorted(rim); ir = {v: nr + n for n, v in enumerate(rl)}
    V = [P[v] + NS[v] * o[v] * (lip if v in rim else 1.0) for v in used] + [P[v] - NS[v] * wall for v in rl]; F = [[ix[i] for i in H[k]] for k in sel]
    for k in sel:
        q = H[k]
        for a, b in zip(q, q[1:] + q[:1]):
            if cnt[(min(a, b), max(a, b))] == 1: F.append([ix[b], ix[a], ir[a], ir[b]])
    return part(name, kind, V, F, WB[used + rl], mirror=mirror)
# ---------------------------------------------------------------- turned and lofted pieces
def tube(name, kind, rings, bone, n=12, close=(True, True), out=None, mirror=True, start=0.0):
    """rings: (centre, axis u, axis v, radius u, radius v[, power]) along the piece. Closed at the ends by a point each if asked"""
    V = []; F = []
    for c, u, v, ru, rv, *pw in rings:
        p = pw[0] if pw else 2.0
        for i in range(n): a = 2 * math.pi * (i + start) / n; ca, sa = math.cos(a), math.sin(a); V.append(np.asarray(c, float) + np.asarray(u, float) * ru * math.copysign(abs(ca) ** (2 / p), ca) + np.asarray(v, float) * rv * math.copysign(abs(sa) ** (2 / p), sa))
    m = len(rings)
    for j in range(m - 1):
        for i in range(n): F.append([j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i])
    for on, j in ((close[0], 0), (close[1], m - 1)):
        if on:
            k = len(V); V.append(np.mean(V[j * n:(j + 1) * n], 0))
            for i in range(n): F.append([k, j * n + (i + 1) % n, j * n + i] if j == 0 else [k, j * n + i, j * n + (i + 1) % n])
    V = np.array(V); C = np.array([np.asarray(r[0], float) for r in rings]); F = orient(V, F, out or (lambda c: c - C[np.argmin(np.linalg.norm(C - c, axis=1))] + 1e-6 * (c - C.mean(0))))
    W = bone(V) if callable(bone) else wone(len(V), **(bone if isinstance(bone, dict) else {bone: 1.0})); return part(name, kind, V, F, W, mirror=mirror)
def frame(n_):
    n_ = np.asarray(n_, float) / np.linalg.norm(n_); a = np.cross(n_, (0, 0, 1.)); a = a / np.linalg.norm(a) if np.linalg.norm(a) > 1e-6 else np.array((1., 0, 0)); return a, np.cross(n_, a), n_
def orb(name, c, n_, r, bone, ring=1.5, h=.55, seg=12):
    """a round gem in a metal ring, standing on a surface: centre, the way it faces, the gem's radius"""
    a, b, n_ = frame(n_); c = np.asarray(c, float); rr = r * ring
    tube(name + '_ring', 'metal', [(c - n_ * .006, a, b, rr * 1.04, rr * 1.04), (c + n_ * .004, a, b, rr, rr), (c + n_ * .006, a, b, rr * .86, rr * .86), (c + n_ * .0025, a, b, r * 1.02, r * 1.02)], bone, n=seg, close=(False, False), out=lambda q: q - (c - n_ * .02))
    tube(name, 'orb', [(c + n_ * .002, a, b, r, r), (c + n_ * (.002 + r * h * .55), a, b, r * .82, r * .82), (c + n_ * (.002 + r * h * .9), a, b, r * .45, r * .45)], bone, n=seg, close=(False, True), out=lambda q: q - (c - n_ * .02))
def cap(name, kind, c, ax, rad, bone, cover=.62, n=8, th=.006, power=2.0, mirror=True, squash=None):
    """a rounded shell: the part of an ellipsoid (axes ax, radii rad) on the +third-axis side, down to `cover` of a half turn, as an all-quad grid with a lining"""
    a, b, t = [np.asarray(x, float) for x in ax]; c = np.asarray(c, float); V = []; ID = {}
    def pt(u, v, k):
        x, y = u * math.sqrt(max(0, 1 - v * v / 2)), v * math.sqrt(max(0, 1 - u * u / 2)); r = math.hypot(x, y); th_ = r * cover * math.pi; ph = math.atan2(y, x); d = np.array([math.sin(th_) * math.cos(ph), math.sin(th_) * math.sin(ph), math.cos(th_)])
        if squash: d = squash(d)
        return c + (a * d[0] * rad[0] + b * d[1] * rad[1] + t * d[2] * rad[2]) * k
    us = np.linspace(-1, 1, n + 1); k_in = 1 - th / min(rad)
    for layer, k in ((0, 1.0), (1, k_in)):
        for i, u in enumerate(us):
            for j, v in enumerate(us): ID[layer, i, j] = len(V); V.append(pt(u, v, k))
    F = []
    for i in range(n):
        for j in range(n): F.append([ID[0, i, j], ID[0, i + 1, j], ID[0, i + 1, j + 1], ID[0, i, j + 1]]); F.append([ID[1, i, j], ID[1, i, j + 1], ID[1, i + 1, j + 1], ID[1, i + 1, j]])
    B = [(i, 0) for i in range(n)] + [(n, j) for j in range(n)] + [(i, n) for i in range(n, 0, -1)] + [(0, j) for j in range(n, 0, -1)]
    for q, r_ in zip(B, B[1:] + B[:1]): F.append([ID[0, q[0], q[1]], ID[1, q[0], q[1]], ID[1, r_[0], r_[1]], ID[0, r_[0], r_[1]]])
    V = np.array(V); G = []
    for k_, f in enumerate(F):                      # outer faces look away from the centre, lining towards it, the rim outward
        q = V[f]; cn = q.mean(0); nn = np.cross(q[2] - q[0], q[3] - q[1]); outer = all(i < (n + 1) ** 2 for i in f); inner = all(i >= (n + 1) ** 2 for i in f)
        s = nn @ (cn - c); G.append(f if (s >= 0) != inner else f[::-1])
    W = bone(V) if callable(bone) else wone(len(V), **(bone if isinstance(bone, dict) else {bone: 1.0})); return part(name, kind, V, G, W, mirror=mirror)
