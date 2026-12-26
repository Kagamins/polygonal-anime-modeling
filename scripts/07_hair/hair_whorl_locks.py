# polygonal-anime-modeling / scripts/07_hair/hair_whorl_locks.py
# Origin: Solia 18 Dec (original file hair5/hair5.py).
# What: Hair as locks from one whorl over a closed inner cap (one line of numbers per lock).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P hair_whorl_locks.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Solia's hair as locks that all grow from one whorl, in three groups (front, sides, back) over a closed inner cap.
Every lock is its own tapering strip with a raised middle line, lying over its neighbour like a roof tile. Numbers in metres, Blender frame (faces -Y, her left = +X)."""
import numpy as np, math, json, sys
D = math.radians
C = np.array([0, .0205, 1.600]); R = np.array([.121, .127, .135])          # the dome the hair lies on, fitted to the sheet (front and back views)
def nrm(v): return v / (np.linalg.norm(v) + 1e-12)
def dome(d, lift=0.0):
    d = nrm(d); p = C + d / math.sqrt(((d / R) ** 2).sum()); n = nrm((p - C) / R ** 2); return p + n * lift, n
def at(phi, z):                                   # dome point by azimuth (0 front, 90 her left, 180 back) and height
    q = (z - C[2]) / R[2]; rho = math.sqrt(max(1e-6, 1 - q * q)); return np.array([R[0] * rho * math.sin(D(phi)), C[1] - R[1] * rho * math.cos(D(phi)), z])
def on_dome(x, y): return np.array([x, y, C[2] + R[2] * math.sqrt(1 - (x / R[0]) ** 2 - ((y - C[1]) / R[1]) ** 2)])
WH = on_dome(-.034, .046)                          # the whorl: back of the crown, on her right, where the parting starts
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
def slerp(a, b, t):
    w = math.acos(max(-1, min(1, a @ b))); return a if w < 1e-6 else (math.sin((1 - t) * w) * a + math.sin(t * w) * b) / math.sin(w)

TS = [.10, .30, .50, .68, .84, 1.0]            # rings of the crown: fractions of the way from the whorl to where a lock leaves the dome
LIFT = .009
def free(c0, tE, n0, tip, tdir, pull=(.42, .36), via=None, rows=.017, twist=0.0, rise=0.0):
    """the part of a lock that hangs free: centre line, tangent, normal (carried along without twisting, then turned by `twist`), progress 0..1"""
    T = np.array(tip, float); dist = np.linalg.norm(T - c0); b0, b3 = c0, T; b1 = b0 + tE * dist * pull[0]; b2 = T - nrm(np.array(tdir, float)) * dist * pull[1]
    if via is not None: v = np.array(via, float); b1 = b1 + (v - (b0 + b3) / 2) * .9; b2 = b2 + (v - (b0 + b3) / 2) * .9
    Q = np.array([(1 - t) ** 3 * b0 + 3 * (1 - t) ** 2 * t * b1 + 3 * (1 - t) * t * t * b2 + t ** 3 * b3 for t in np.linspace(0, 1, 60)]); Ls = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    n = max(3, round(Ls[-1] / rows)); s = np.linspace(0, Ls[-1], n + 1); cen = np.array([[np.interp(x, Ls, Q[:, i]) for i in range(3)] for x in s]); tan = np.array([nrm(cen[min(i + 1, n)] - cen[max(i - 1, 0)]) for i in range(n + 1)]); tan[0] = nrm(tE)
    nor = [nrm(n0 - tan[0] * (n0 @ tan[0]))]
    for i in range(1, n + 1): q = nor[-1] - tan[i] * (nor[-1] @ tan[i]); nor.append(nrm(q))
    pf = s / Ls[-1]; nor = np.array(nor)
    for i in range(n + 1):
        if twist: a = D(twist) * ss(0, .8, pf[i]); nor[i] = nor[i] * math.cos(a) + np.cross(tan[i], nor[i]) * math.sin(a)
        if rise: cen[i] = cen[i] + nor[i] * rise * ss(0, .4, pf[i]) * (1 - pf[i] ** 2)
    return cen, tan, nor, pf
def ring(c, sd, n, wl, wr, hr, hd, hb, nc):
    top = []
    for u in np.linspace(-1, 1, nc + 1): w = wl if u < 0 else wr; top.append(c + sd * u * w + n * (hr * (1 - u * u) - hd * u * u))
    return top, c - n * hb
def widths(pf, w0l, w0r, wfree, gamma, thick):
    k = ss(0, .35, pf); t = (1 - pf) ** gamma; wl = max(.0011, (w0l + (wfree - w0l) * k) * t); wr = max(.0011, (w0r + (wfree - w0r) * k) * t); w = (wl + wr) / 2
    hr = min(.14 * w, .0022) + (min(.30 * w, .0065) - min(.14 * w, .0022)) * ss(0, .3, pf); hb = .0028 + (min(thick * w, .011) - .0028) * ss(0, .25, pf) * (1 - pf ** 3 * .6); hd = min(.16 * w, .0012 + .0023 * ss(0, .3, pf)); return wl, wr, hr, hd, hb

def tier_tip(phi, z, rx, ry, drop=0.0):           # tips of a layer sit on an ellipse round the head
    return np.array([rx * math.sin(D(phi)), C[1] - ry * math.cos(D(phi)), z - drop])
def out(phi, down):                                # tip direction: outward and `down` degrees below level
    return np.array([math.sin(D(phi)) * math.cos(D(down)), -math.cos(D(phi)) * math.cos(D(down)), -math.sin(D(down))])

PARAMS = dict(sweep=6, flare=.013,
    # per lock: azimuth, half width on the dome, half width once free, twist (degrees: 0 lies flat, 90 stands like a fin), reach, height offset, how far the tip points down
    U=dict(tip=(1.590, .176, .162), ze=1.630, start=0, lift=.009, gamma=1.0, thick=.42, locks=[
        (78, .020, .022, 25, .80, .030, 50), (94, .024, .034, 62, 1.0, 0, 18), (116, .021, .026, 40, .90, .012, 35), (137, .024, .033, 58, .98, .004, 20), (159, .021, .026, 35, .92, .012, 35), (180, .024, .033, 60, 1.0, 0, 20)]),
    M=dict(tip=(1.545, .186, .172), ze=1.604, start=.50, lift=.000, gamma=1.0, thick=.42, locks=[
        (66, .020, .024, 30, .74, .022, 55), (88, .022, .036, 62, 1.0, 0, 24), (110, .021, .028, 40, .90, .010, 40), (128, .022, .034, 58, .98, .002, 26), (150, .021, .028, 35, .90, .010, 40), (169, .022, .034, 55, 1.0, 0, 26)]),
    L=dict(tip=(1.492, .142, .118), ze=1.578, start=.62, lift=-.008, gamma=.90, thick=.40, locks=[
        (78, .020, .026, 10, .80, .026, 66), (98, .022, .034, 60, 1.0, 0, 46), (120, .022, .034, 15, .86, .004, 72), (140, .022, .036, 0, .88, -.002, 78), (160, .022, .036, 0, .92, -.006, 80), (180, .022, .036, 0, .94, -.010, 82)]),
    front=[
        # name, azimuth and height where it leaves the dome, tip, tip direction, share of the crown, how far it rides over its neighbours, extras
        ('F_big',   6, 1.642, (.019, -.096, 1.558), (.22, .0, -1), .030, .0060, dict(gamma=.95, thick=.20, wfree=.047, pull=(.40, .30), nc=4)),      # the big lock, ending between the eyes
        ('F_l1',   28, 1.616, (.054, -.087, 1.596), (.35, .05, -1), .024, .0000, dict(gamma=.9, thick=.20, wfree=.040)),
        ('F_l2',   46, 1.608, (.081, -.060, 1.583), (.40, .15, -1), .020, .0030, dict(gamma=.9, thick=.20, wfree=.032)),
        ('F_r1',  -20, 1.650, (-.050, -.090, 1.600), (-.55, .05, -1), .022, .0000, dict(gamma=.9, thick=.20, wfree=.030)),
        ('F_r2',  -42, 1.612, (-.080, -.062, 1.575), (-.45, .15, -1), .020, .0030, dict(gamma=.9, thick=.20, wfree=.027)),
        ('S_l',    62, 1.618, (.066, -.052, 1.462), (.05, -.10, -1), .018, .0000, dict(gamma=.70, thick=.30, wfree=.024, pull=(.5, .3), via=(.085, -.058, 1.545))),      # the thin lock in front of each ear
        ('S_r',   -60, 1.618, (-.064, -.052, 1.476), (-.05, -.10, -1), .018, .0000, dict(gamma=.70, thick=.30, wfree=.024, pull=(.5, .3), via=(-.085, -.058, 1.552))),
    ])

# ---------------------------------------------------------------- inner cap: closes the head under the locks, tucked in to the hairline
CAPK = [  # azimuth, height of the rim, point on the head it tucks in to
    (0, 1.668, (0, -.074, 1.646)), (25, 1.662, (.034, -.070, 1.640)), (50, 1.642, (.064, -.048, 1.622)), (75, 1.615, (.081, -.018, 1.606)), (95, 1.598, (.082, .006, 1.598)),
    (120, 1.580, (.074, .036, 1.572)), (145, 1.562, (.048, .058, 1.535)), (165, 1.552, (.020, .066, 1.508)), (180, 1.550, (0, .067, 1.500))]
def cap(nphi=20, inset=.013):
    V = []; F = []; UV = []; thetas = [14, 32, 50, 68]; ph = [i * 360 / nphi for i in range(nphi)]
    def key(p):
        a = abs(((p + 180) % 360) - 180); k = np.array([c[0] for c in CAPK]); z = np.interp(a, k, [c[1] for c in CAPK]); h = np.array([np.interp(a, k, [c[2][i] for c in CAPK]) for i in range(3)]); h[0] *= 1 if ((p + 180) % 360) - 180 >= 0 else -1; return z, h
    top = len(V); V.append(dome(np.array([0, 0, 1.]), -inset)[0]); rows = []
    for t in thetas: rows.append([len(V) + i for i in range(nphi)]); V += [dome(np.array([math.sin(D(t)) * math.sin(D(p)), -math.sin(D(t)) * math.cos(D(p)), math.cos(D(t))]), -inset)[0] for p in ph]
    r = []; t_ = []; u_ = []
    for p in ph:
        z, h = key(p); a = at(p, z); n = nrm((a - C) / R ** 2); a = a - n * inset; r.append(a); mid = a * .45 + h * .55; mid[2] -= .010; t_.append(mid); u_.append(h)
    for q in (r, t_, u_): rows.append([len(V) + i for i in range(nphi)]); V += q
    for i in range(nphi): F.append([top, rows[0][i], rows[0][(i + 1) % nphi]])
    for a, b in zip(rows, rows[1:]):
        for i in range(nphi): F.append([a[i], b[i], b[(i + 1) % nphi], a[(i + 1) % nphi]])
    return np.array(V), F, len(rows)

# ---------------------------------------------------------------- mesh, UVs, texture
def colour(Pw, Nw, under, pf):
    """paint by place on the head, so the light band runs round the head whatever lock a texel is on"""
    x, y, z = Pw[..., 0], Pw[..., 1], Pw[..., 2]; az = np.arctan2(x, -(y - C[1])); base = np.array([.700, .090, .130]); dark = np.array([.430, .040, .095]); lite = np.array([.930, .400, .380])
    c = np.broadcast_to(base, Pw.shape).copy(); k = np.clip((1.60 - z) / .12, 0, 1)[..., None] * .30; c = c * (1 - k) + dark * k                     # a little deeper towards the ends
    zb = 1.692 + .0075 * np.sin(az * 9) + .0045 * np.sin(az * 23 + 1.3); band = np.clip((z - (zb - .011)) / .003, 0, 1) * np.clip(((zb + .010 - .008 * np.abs(np.sin(az * 14))) - z) / .003, 0, 1)
    up = np.clip((Nw[..., 2] + .15) / .5, 0, 1); c = c * (1 - (band * up * .78)[..., None]) + lite * (band * up * .78)[..., None]
    if under: c = c * .0 + dark * .92
    return np.clip(c, 0, 1)
def build(P=PARAMS, tex=2048, paint=True):
    V = []; F = []; LK = []; dw = nrm(WH - C)
    def put(p): V.append(np.asarray(p, float)); return len(V) - 1
    # ---------------- outer layer: one crown, welded, columns from the whorl; every lock carries its columns on down to its tip
    O = []
    for tier in ('U',):
        T = P[tier]
        for sg in (1, -1):
            for k, (ph, w, wf, tw, rs, dz, dn) in enumerate(T['locks']):
                if ph == 180 and sg < 0: continue
                f = sg * ph; z, rx, ry = T['tip']; O.append(dict(name=f'{tier}{k}{"LR"[sg < 0]}', group='back' if ph > 115 else 'side', phi=f, ze=T['ze'] + (.009 if k % 2 else -.007), tip=tier_tip(f, z + dz, rx * rs, ry * rs), tdir=out(f + sg * P['sweep'], dn), w=w, wfree=wf, twist=sg * tw, gamma=T['gamma'], thick=T['thick'], rise=.003 if k % 2 else 0, nc=4 if wf > .03 else 2, kw={}))
    for name, phi, ze, tip, td, w, rise, kw in P['front']:
        kw = dict(kw); O.append(dict(name=name, group='front', phi=phi, ze=ze, tip=tip, tdir=td, w=w, wfree=kw.pop('wfree', w), twist=0, gamma=kw.pop('gamma', .9), thick=kw.pop('thick', .2), rise=rise, nc=kw.pop('nc', 2), kw=kw))
    O.sort(key=lambda o: o['phi']); n = len(O)
    for o in O: o['de'] = nrm(at(o['phi'], o['ze']) - C); o['dir'] = [slerp(dw, o['de'], t) for t in TS]; o['flare'] = P['flare'] * ss(58, 82, abs(o['phi']))      # sides and back: the crown opens out like a bell before the locks leave it
    fl_ = lambda f, t: LIFT + f * ss(.45, 1, t) ** 1.4
    bd = [[slerp(O[i]['dir'][j], O[(i + 1) % n]['dir'][j], O[i]['w'] / (O[i]['w'] + O[(i + 1) % n]['w'])) for j in range(len(TS))] for i in range(n)]      # the line two neighbours share
    bidx = [[put(dome(bd[i][j], fl_((O[i]['flare'] + O[(i + 1) % n]['flare']) / 2, TS[j]))[0]) for j in range(len(TS))] for i in range(n)]; wc = put(dome(dw, LIFT - .003)[0])
    for i, o in enumerate(O):
        nc = o['nc']; L_, R_ = bd[i - 1], bd[i]; top = []; cen = []
        for j in range(len(TS)):
            row = [bidx[i - 1][j]]
            for u in np.linspace(-1, 1, nc + 1)[1:-1]:
                d = slerp(L_[j], o['dir'][j], u + 1) if u < 0 else slerp(o['dir'][j], R_[j], u); row.append(put(dome(d, fl_(o['flare'], TS[j]) + .0022 * ss(.05, .6, TS[j]) * (1 - u * u))[0]))
            row.append(bidx[i][j]); top.append(row); cen.append(dome(o['dir'][j], fl_(o['flare'], TS[j]))[0])
        c0, n0 = dome(o['de'], fl_(o['flare'], 1)); tE = nrm(c0 - dome(slerp(dw, o['de'], .96), fl_(o['flare'], .96))[0]); n0 = nrm(n0 - tE * (n0 @ tE)); cf, tf, nf, pf = free(c0, tE, n0, o['tip'], o['tdir'], twist=o['twist'], rise=o['rise'], **o['kw'])
        sd0 = nrm(np.cross(tf[0], nf[0])); eL, eR = V[bidx[i - 1][-1]], V[bidx[i][-1]]
        if (eR - eL) @ sd0 < 0: sd0 = -sd0; flip = True
        else: flip = False
        w0l, w0r = abs((c0 - eL) @ sd0), abs((eR - c0) @ sd0); und = [put(dome(o['de'], fl_(o['flare'], 1) - .0045)[0])]
        for k in range(1, len(cf)):
            sd = nrm(np.cross(tf[k], nf[k])) * (-1 if flip else 1); wl, wr, hr, hd, hb = widths(pf[k], w0l, w0r, o['wfree'], o['gamma'], o['thick']); t_, b_ = ring(cf[k], sd, nf[k], wl, wr, hr, hd, hb, nc); top.append([put(p) for p in t_]); und.append(put(b_)); cen.append(cf[k])
        f0 = len(F); nr = len(top); r0 = len(TS) - 1
        F.append(None); fan = []
        for c_ in range(nc): fan.append([wc, top[0][c_ + 1], top[0][c_]])
        F.pop(); F += fan
        for j in range(nr - 1):
            for c_ in range(nc): F.append([top[j][c_], top[j][c_ + 1], top[j + 1][c_ + 1], top[j + 1][c_]])
        for k in range(len(und) - 1):
            j = r0 + k; F.append([top[j][nc], und[k], und[k + 1], top[j + 1][nc]]); F.append([und[k], top[j][0], top[j + 1][0], und[k + 1]])
        F += [[top[-1][0], top[-1][1], top[-1][2], und[-1]]] if nc == 2 else [[top[-1][0], top[-1][1], top[-1][2], und[-1]], [top[-1][2], top[-1][3], top[-1][4], und[-1]]]
        q = [V[i_] for i_ in F[f0 + len(fan)]]                                              # outward: the first crown quad against the dome's normal
        if np.cross(q[2] - q[0], q[3] - q[1]) @ (q[0] - C) < 0:
            for k in range(f0, len(F)): F[k] = F[k][::-1]
        cen = np.array(cen); LK.append(dict(name=o['name'], group=o['group'], top=top, und=und, undrow0=r0, len=np.r_[0, np.cumsum(np.linalg.norm(np.diff(cen, axis=0), axis=1))], f=(f0, len(F)), wmax=max(o['w'], o['wfree']), nc=nc, fan=len(fan), wc=wc))
    # ---------------- the two layers underneath: closed locks of their own, rooted out of sight under the crown
    for tier in ('M', 'L'):
        T = P[tier]
        for sg in (1, -1):
            for k, (ph, w, wf, tw, rs, dz, dn) in enumerate(T['locks']):
                if ph == 180 and sg < 0: continue
                f = sg * ph; z, rx, ry = T['tip']; lf = T['lift'] + (.0022 if k % 2 else 0); de = nrm(at(f, T['ze']) - C); nc = 4 if wf > .04 else 2; top = []; und = []; cen = []
                ts = np.linspace(T['start'], 1, 4)
                for a_, t in enumerate(ts[:-1]):
                    c_, n_ = dome(slerp(dw, de, t), lf); c2 = dome(slerp(dw, de, t + .02), lf)[0]; tn = nrm(c2 - c_); sd = nrm(np.cross(tn, n_)); wq = w * (.30 + .70 * ss(0, 1, a_ / (len(ts) - 2))); t_, b_ = ring(c_, sd, n_, wq, wq, min(.14 * wq, .0022), .0012, .0028, nc); top.append([put(p) for p in t_]); und.append(put(b_)); cen.append(c_)
                c0, n0 = dome(de, lf); tE = nrm(c0 - dome(slerp(dw, de, .97), lf)[0]); cf, tf, nf, pf = free(c0, tE, n0, tier_tip(f, z + dz, rx * rs, ry * rs), out(f + sg * P['sweep'], dn), twist=sg * tw)
                for q in range(len(cf)):
                    sd = nrm(np.cross(tf[q], nf[q])); wl, wr, hr, hd, hb = widths(pf[q], w, w, wf, T['gamma'], T['thick']); t_, b_ = ring(cf[q], sd, nf[q], wl, wr, hr, hd, hb, nc); top.append([put(p) for p in t_]); und.append(put(b_)); cen.append(cf[q])
                f0 = len(F); nr = len(top)
                for j in range(nr - 1):
                    for c_ in range(nc): F.append([top[j][c_], top[j][c_ + 1], top[j + 1][c_ + 1], top[j + 1][c_]])
                    F.append([top[j][nc], und[j], und[j + 1], top[j + 1][nc]]); F.append([und[j], top[j][0], top[j + 1][0], und[j + 1]])
                for r_ in (0, nr - 1): F += [[top[r_][0], top[r_][1], top[r_][2], und[r_]]] if nc == 2 else [[top[r_][0], top[r_][1], top[r_][2], und[r_]], [top[r_][2], top[r_][3], top[r_][4], und[r_]]]
                if nc == 2: F[-2] = F[-2][::-1]
                else: F[-4] = F[-4][::-1]; F[-3] = F[-3][::-1]
                vol = 0
                for q in F[f0:]:
                    p = [V[i_] for i_ in q]; vol += np.dot(p[0], np.cross(p[1], p[2])) + np.dot(p[0], np.cross(p[2], p[3]))
                if vol < 0:
                    for k_ in range(f0, len(F)): F[k_] = F[k_][::-1]
                cen = np.array(cen); LK.append(dict(name=f'{tier}{k}{"LR"[sg < 0]}', group='back' if ph > 115 else 'side', top=top, und=und, undrow0=0, len=np.r_[0, np.cumsum(np.linalg.norm(np.diff(cen, axis=0), axis=1))], f=(f0, len(F)), wmax=max(w, wf), nc=nc, fan=0, wc=None))
    nl = len(V); fl = len(F); cv, cf_, crow = cap(); F += [[i + nl for i in f] for f in cf_]; V = np.array(V + list(cv))
    q = V[F[fl]]
    if np.cross(q[1] - q[0], q[2] - q[0])[2] < 0:
        for k in range(fl, len(F)): F[k] = F[k][::-1]
    vn = np.zeros_like(V)
    for f in F:
        q = V[f]; nq = np.cross(q[1] - q[0], q[2] - q[0]) if len(f) == 3 else np.cross(q[2] - q[0], q[3] - q[1])
        for i in f: vn[i] += nq
    vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
    # ---------------- UVs: every lock is a straight upright strip from whorl to tip, its underside a narrow strip beside it; the cap is laid out flat from above
    import cv2
    S = tex; img = np.zeros((S, S, 3), np.float32); img[:] = (.43, .04, .095); FU = [None] * len(F); x0 = 6; y0 = 6; rowh = 0
    for li in sorted(range(len(LK)), key=lambda i: -LK[i]['len'][-1]):
        l = LK[li]; nc = l['nc']; top = l['top']; m = len(top); ln = l['len']; hpx = int(ln[-1] * 1700) + 2; wt = max(18, int(l['wmax'] * 2 * 1300)); wb = 10; w = wt + wb + 6
        if x0 + w > S - 6: x0 = 6; y0 += rowh + 6; rowh = 0
        rowh = max(rowh, hpx); vv = y0 + ln / ln[-1] * (hpx - 2) + 1; ut = x0 + np.linspace(0, 1, nc + 1) * (wt - 2) + 1; ub = x0 + wt + 4 + np.array([0, .5, 1]) * (wb - 2) + 1; uvt = {}; uvb = {}
        for i in range(m):
            for j in range(nc + 1): uvt[top[i][j]] = (ut[j], vv[i])
        r0 = l['undrow0']
        for k, b in enumerate(l['und']): uvb[b] = (ub[1], vv[r0 + k]); uvb[top[r0 + k][nc], 'e'] = (ub[0], vv[r0 + k]); uvb[top[r0 + k][0], 'e'] = (ub[2], vv[r0 + k])
        if l['wc'] is not None: uvt[l['wc']] = (ut[nc // 2], vv[0] - 1)
        us = set(l['und'])
        for k in range(*l['f']):
            f = F[k]
            if us & set(f):
                nb = sum(i in us for i in f); FU[k] = [uvb[i] if i in us else uvb.get((i, 'e'), uvb[[q for q in f if q in us][0]]) for i in f] if (len(f) == 4 and nb == 2) else [uvb[[q for q in f if q in us][0]]] * len(f)
            else: FU[k] = [uvt[i] for i in f]
        if paint:
            g = np.array([[V[i] for i in row] for row in top], np.float32); gn = np.array([[vn[i] for i in row] for row in top], np.float32); xs = np.interp(np.arange(wt), ut - x0, np.arange(nc + 1)).astype(np.float32); ys = np.interp(np.arange(hpx), vv - y0, np.arange(m)).astype(np.float32)
            mx, my = np.meshgrid(xs, ys); pw = cv2.remap(g, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); nw = cv2.remap(gn, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            col = colour(pw, nw, False, None); e = np.abs(np.linspace(-1, 1, wt))[None, :, None]; fr = np.clip((ys - (r0 if l['wc'] is not None else 1.5)) / 1.5, 0, 1)[:, None, None]; col = col * (1 - .20 * fr * np.clip((e - .74) / .26, 0, 1))      # free locks: edges a shade deeper, so strands read without a drawn line
            img[y0:y0 + hpx, x0:x0 + wt] = col; img[y0:y0 + hpx, x0 + wt:x0 + w] = (.40, .036, .088)
        x0 += w + 4
    y0 += rowh + 8; cs = S - y0 - 6; cx, cy = S // 2, y0 + cs // 2; sc = cs / 2 / .16
    for k in range(fl, len(F)): FU[k] = [(cx + V[i][0] * sc, cy + (V[i][1] - C[1]) * sc) for i in F[k]]
    if paint: img[y0:S] = (.46, .045, .10)
    FU = [[(u / S, 1 - v / S) for u, v in f] for f in FU]
    return dict(V=V, F=F, UV=FU, img=img, locks=LK, info=[(0, 0) + l['f'] for l in LK], nl=nl, vn=vn)

if __name__ == '__main__':
    import cv2, pickle, collections
    h = build(); V, F = h['V'], h['F']
    E = collections.Counter(tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in F for i in range(len(f))); D2 = collections.Counter((f[i], f[(i + 1) % len(f)]) for f in F for i in range(len(f)))
    print('locks', len(h['locks']), 'points', len(V), 'quads', sum(len(f) == 4 for f in F), 'tris', sum(len(f) == 3 for f in F), '-> triangles', sum(len(f) - 2 for f in F), '| open edges', sum(c == 1 for c in E.values()), 'edges with 3+ faces', sum(c > 2 for c in E.values()), 'turned', sum(c > 1 for c in D2.values()))
    cv2.imwrite('hair5.png', (np.clip(h['img'], 0, 1)[..., ::-1] * 255).astype(np.uint8))
    pickle.dump(dict(V=V, F=F, UV=h['UV'], vn=h['vn'], groups=[l['group'] for l in h['locks']], names=[l['name'] for l in h['locks']], info=h['info'], nl=h['nl']), open('hair5.pkl', 'wb'))
