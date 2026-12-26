# polygonal-anime-modeling / scripts/07_hair/hair_map_sheets.py
# Origin: Solia 18 Dec (original file hair5/hair7.py).
# What: Hair built from its topology map: welded bell sheets parting into points, pleats.
# Local imports: hair5 (keep them in the same folder or on sys.path).
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P hair_map_sheets.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Solia's hair, built from its topology map (see hairmap.py, which draws the map from this same list).
The map: one pole (the whorl), rings round it, a parting from the whorl to the forehead, and every column running out from whorl and parting.
Three sheets lie over each other like skirts (top, middle, low). Each sheet stays welded through its bell and only its rim parts into broad points.
Columns double two rings out from the whorl. Under it all a closed cap; the two thin locks in front of the ears are strands of their own.
Numbers in metres, Blender frame (faces -Y, her left = +X)."""
import numpy as np, math, collections
from hair_whorl_locks import C, R, D, nrm, ss, dome, at, on_dome, slerp, free, ring, widths, tier_tip, out, colour, CAPK
import hair_whorl_locks as hair5

WH = on_dome(-.034, .030)                          # the pole: top of the head, a little to her right
PART = nrm(at(-13, 1.672) - C)                    # where the parting reaches the forehead
def cast(dw, via, de, s):                          # a column: combed along the parting first, then away from it. s = share of the way
    t = math.sqrt(s); return nrm(slerp(slerp(dw, via, t), slerp(via, de, t), t))
def cyl(p): return math.atan2(p[0] - C[0], -(p[1] - C[1])), math.hypot(p[0] - C[0], p[1] - C[1]), p[2]
def cmix(p, q, f):                                 # between two points, going round the head and not straight through it
    a0, r0, z0 = cyl(p); a1, r1, z1 = cyl(q); d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi; a = a0 + d * f; r = r0 + (r1 - r0) * f
    return np.array([C[0] + r * math.sin(a), C[1] - r * math.cos(a), z0 + (z1 - z0) * f])

REGION = dict(fringe=(60, 140, 255), right=(70, 200, 240), topside=(90, 200, 110), topback=(230, 150, 70), mid=(220, 110, 200), low=(200, 200, 90), strand=(120, 220, 220), under=(95, 60, 60), cap=(150, 150, 150))   # BGR
PARAMS = dict(groove=.0030, lining=.0045, halve=2,
    # per lobe: azimuth where it leaves the dome, share of the sheet, columns, reach, height offset, how far the tip points down, how far along the parting it is combed first
    T=dict(tip=(1.592, .168, .150), drop=.027, ze=1.634, zdrop=.040, ts=[.10, .26, .42, .58, .72, .86, 1.0], lift=.009, flare=.010, jl=3, gamma=.80, thick=.30, sweep=26, comb=58, ext=[.25, .50, .66], locks=[
        (73, .022, 2, .95, .006, 30, 0), (99, .036, 4, 1.0, .000, 26, 0), (138, .040, 4, 1.0, .000, 48, 0), (180, .040, 4, 1.0, -.004, 58, 0)]),
    M=dict(tip=(1.545, .184, .170), drop=.0, ze=1.598, zdrop=.014, ts=[.52, .66, .78, .89, 1.0], lift=.000, flare=.014, jl=1, gamma=.80, thick=.30, sweep=22, comb=48, ext=[.25, .50, .70], locks=[
        (62, .020, 2, .95, .006, 34, 0), (90, .036, 4, 1.0, .000, 26, 0), (123, .036, 4, 1.0, .000, 26, 0), (158, .040, 4, 1.0, .000, 28, 0)]),
    L=dict(tip=(1.496, .135, .138), drop=.016, ze=1.570, zdrop=.008, ts=[.62, .75, .88, 1.0], lift=-.008, flare=.008, jl=1, gamma=.72, thick=.30, sweep=10, comb=26, ext=[.30], locks=[
        (80, .022, 2, .98, .004, 50, 0), (101, .030, 4, 1.0, .000, 46, 0), (128, .030, 4, 1.0, .000, 56, 0), (155, .028, 2, 1.0, .000, 66, 0), (180, .028, 2, 1.0, -.004, 72, 0)]),
    front=[
        # name, region, azimuth and height where it leaves the sheet, tip, tip direction, share, how far it rides over its neighbours, how far along the parting, extras
        ('F_big', 'fringe',  6, 1.640, (.019, -.096, 1.558), (.22, .0, -1), .032, .0060, .80, dict(gamma=.95, thick=.20, wfree=.047, pull=(.40, .30), nc=4)),      # the big lock, ending between the eyes
        ('F_l1', 'fringe',  29, 1.614, (.054, -.087, 1.596), (.35, .05, -1), .026, .0000, .58, dict(gamma=.9, thick=.20, wfree=.040, nc=4)),
        ('F_l2', 'fringe',  50, 1.606, (.081, -.060, 1.583), (.40, .15, -1), .024, .0030, .36, dict(gamma=.9, thick=.20, wfree=.032)),
        ('F_r1', 'right',  -24, 1.648, (-.050, -.090, 1.600), (-.55, .05, -1), .022, .0000, .72, dict(gamma=.9, thick=.20, wfree=.030)),
        ('F_r2', 'right',  -50, 1.610, (-.080, -.062, 1.575), (-.45, .15, -1), .024, .0030, .42, dict(gamma=.9, thick=.20, wfree=.028)),
    ],
    strands=[   # separate strands: name, azimuth, height it comes out at, tip, tip direction, half width, lift, start, extras
        ('S_l',  62, 1.622, (.066, -.052, 1.462), (.05, -.10, -1), .017, .0040, .55, dict(gamma=.70, thick=.30, wfree=.022, pull=(.5, .3), via=(.086, -.058, 1.545))),
        ('S_r', -62, 1.622, (-.064, -.052, 1.476), (-.05, -.10, -1), .017, .0040, .55, dict(gamma=.70, thick=.30, wfree=.022, pull=(.5, .3), via=(-.086, -.058, 1.552))),
    ])

def build(P=PARAMS, tex=2048, paint=True):
    V = []; F = []; LK = []; dw = nrm(WH - C); own = []; NK = []; marks = dict(part=[], split=[], pole=None, tri=[])
    def put(p, nk=0.0): V.append(np.asarray(p, float)); NK.append(nk); return len(V) - 1
    def face(f, o=-1): F.append(list(f)); own.append(o)
    def sheet(name, specs, ts, lift, closed, jl, fan, jh, nk0):
        """one welded sheet. Locks side by side share their edge line from the first ring, through the bell, to where the rim parts into points"""
        n = len(specs); nt = len(ts); f_start = len(F); t0 = ts[0]; tt = lambda j: (ts[j] - t0) / (1 - t0); fl = lambda f, t: lift + f * ss(.45, 1, (t - t0) / (1 - t0)) ** 1.5
        nkj = lambda j: nk0[0] + (nk0[1] - nk0[0]) * tt(j)
        for o in specs:                                                                   # each lock alone: its line over the dome and its curve through the air to the tip
            o['de'] = nrm(at(o['phi'], o['ze']) - C); o['dir'] = [cast(dw, o['via'], o['de'], t) for t in ts]
            c0, n0 = dome(o['de'], fl(o['flare'], 1)); tE = nrm(c0 - dome(cast(dw, o['via'], o['de'], .96), fl(o['flare'], .96))[0]); n0 = nrm(n0 - tE * (n0 @ tE))
            cf, tf, nf, pf = free(c0, tE, n0, o['tip'], o['tdir'], twist=o['twist'], rise=o['rise'], **o['kw']); o['free'] = (cf, tf, nf, pf)
            def ev(arr, p, pf=pf): i = float(np.interp(p, pf, np.arange(len(pf)))); a = int(min(i, len(pf) - 2)); return arr[a] * (1 - (i - a)) + arr[a + 1] * (i - a)
            o['E'] = [(ev(cf, p), nrm(ev(tf, p)), nrm(ev(nf, p))) for p in o['ext']]
        pairs = [(i, (i + 1) % n) for i in range(n if closed else n - 1)]; bd = {}; bfl = {}; bgr = {}; bne = {}; bf = {}
        for a, b in pairs:
            A, B = specs[a], specs[b]; f = A['w'] / (A['w'] + B['w']); bf[a] = f; bd[a] = [nrm(slerp(A['dir'][j], B['dir'][j], f)) for j in range(nt)]; bfl[a] = A['flare'] * (1 - f) + B['flare'] * f
            bgr[a] = 2.0 if {A['name'], B['name']} == {'F_big', 'F_r1'} else 1.0; bne[a] = min(len(A['ext']), len(B['ext']))          # the parting is the deepest pleat, and runs right up to the whorl
        if not closed:                                                                    # the two ends of an open sheet
            bd[-1] = [nrm(slerp(specs[0]['dir'][j], specs[1]['dir'][j], -.5)) for j in range(nt)]; bd[n - 1] = [nrm(slerp(specs[-1]['dir'][j], specs[-2]['dir'][j], -.5)) for j in range(nt)]
            bfl[-1] = specs[0]['flare']; bfl[n - 1] = specs[-1]['flare']; bgr[-1] = bgr[n - 1] = 0; bne[-1] = bne[n - 1] = 0
        gv = lambda k, j: P['groove'] * (bgr[k] * ss(.40, 1, tt(j)) if bgr[k] < 2 else 2 * ss(.12, .6, tt(j)))     # pleats deepen towards the rim; the top stays smooth
        lt = lambda j: P['lining'] * (.35 + .65 * ss(jl, jl + 1.5, j))
        bi = {k: [put(dome(bd[k][j], fl(bfl[k], ts[j]) - gv(k, j))[0], nkj(j)) for j in range(nt)] for k in bd}
        bl = {k: {j: put(dome(bd[k][j], fl(bfl[k], ts[j]) - gv(k, j) - lt(j))[0]) for j in range(jl, nt)} for k in bd}     # lining: the sheet has thickness where it stands off the head
        for a, b in pairs:
            A, B = specs[a], specs[b]
            for e in range(bne[a]):
                pa, _, na = A['E'][e]; pb, _, nb = B['E'][e]; nn = nrm(na * (1 - bf[a]) + nb * bf[a]); p = cmix(pa, pb, bf[a]) - nn * P['groove'] * bgr[a] * (1 + .7 * (e + 1) / bne[a])
                bi[a].append(put(p, nk0[2])); bl[a][nt + e] = put(p - nn * P['lining'])
            if bgr[a] == 2: marks['part'] += [[bi[a][j], bi[a][j + 1]] for j in range(nt - 1)]
        wc = put(dome(dw, lift - .003)[0], nk0[0]) if fan else None
        if fan: marks['pole'] = wc
        for i, o in enumerate(specs):
            nc = o['nc']; kl = (i - 1) % n if closed else i - 1; kr = i; ne = len(o['ext']); r0 = nt + ne - 1; top = []; gp = []; lin = {}; cen = []; li = len(LK); us = np.linspace(-1, 1, nc + 1)
            for j in range(nt):
                half = nc == 4 and j < jh; Lb, Rb = bd[kl][j], bd[kr][j]; row = [bi[kl][j]]; prow = [V[bi[kl][j]]]; lrow = [bl[kl][j]] if j >= jl else None
                for ci, u in enumerate(us[1:-1], 1):
                    d = nrm(slerp(Lb, o['dir'][j], u + 1)) if u < 0 else nrm(slerp(o['dir'][j], Rb, u)); h = fl(o['flare'], ts[j]) + (.0010 + .0028 * ss(.35, 1, tt(j))) * (1 - u * u) - .5 * (gv(kl, j) if u < 0 else gv(kr, j)) * u * u
                    p = dome(d, h)[0]; prow.append(p); row.append(None if half and ci % 2 else put(p, nkj(j)))
                    if j >= jl: lrow.append(put(dome(d, h - lt(j))[0]))
                row.append(bi[kr][j]); prow.append(V[bi[kr][j]]); top.append(row); gp.append(prow); cen.append(dome(o['dir'][j], fl(o['flare'], ts[j]))[0])
                if j >= jl: lrow.append(bl[kr][j]); lin[j] = lrow
            cf, tf, nf, pf = o['free']; rimL, rimR = V[bi[kl][nt - 1]], V[bi[kr][nt - 1]]; s0 = nrm(np.cross(tf[0], nf[0])); flip = (rimR - rimL) @ s0 < 0; wrl, wrr = abs((cf[0] - rimL) @ s0), abs((rimR - cf[0]) @ s0)
            for e in range(ne):                                                           # the bell: still welded to its neighbours, off the head
                pc, tc, nn = o['E'][e]; sd = nrm(np.cross(tc, nn)) * (-1 if flip else 1); j = nt + e
                def edge(k, side):
                    if e < bne[k]: return bi[k][j], bl[k][j]
                    q = pc + sd * side * (wrl if side < 0 else wrr) - nn * P['groove'] * .5; return put(q, nk0[2]), put(q - nn * P['lining'])
                Li, Ll = edge(kl, -1); Ri, Rl = edge(kr, 1); row = [Li]; lrow = [Ll]
                for u in us[1:-1]: q = (cmix(V[Li], pc, u + 1) if u < 0 else cmix(pc, V[Ri], u)) + nn * .0040 * (1 - u * u); row.append(put(q, nk0[2])); lrow.append(put(q - nn * P['lining']))
                row.append(Ri); lrow.append(Rl); top.append(row); gp.append([V[x] for x in row]); lin[j] = lrow; cen.append(pc)
            ps = o['ext'][-1] if ne else 0.0; cs, tS, nS = o['E'][-1] if ne else (cf[0], tf[0], nf[0]); sd0 = nrm(np.cross(tS, nS)) * (-1 if flip else 1); eL, eR = V[top[r0][0]], V[top[r0][-1]]
            w0l, w0r = abs((cs - eL) @ sd0), abs((eR - cs) @ sd0); und = [lin[r0][nc // 2]]; wfree = o.get('wfree') or o.get('wk', 1.0) * (w0l + w0r) / 2; step = pf[1] - pf[0]
            for k in range(1, len(cf)):                                                   # the point: on its own from here
                if pf[k] < ps + .7 * step: continue
                q = (pf[k] - ps) / (1 - ps); sd = nrm(np.cross(tf[k], nf[k])) * (-1 if flip else 1); wl, wr, hr, hd, hb = widths(q, w0l, w0r, wfree, o['gamma'], o['thick'])
                if ne: hr = max(hr, .0040 * (1 - q)); hb = max(hb, P['lining'] * (1 - q))
                t_, b_ = ring(cf[k], sd, nf[k], wl, wr, hr, hd, hb, nc); top.append([put(p, nk0[2]) for p in t_]); gp.append(list(t_)); und.append(put(b_)); cen.append(cf[k])
            nr = len(top); marks['split'] += [[top[r0][c_], top[r0][c_ + 1]] for c_ in range(nc)]
            if fan:
                cols = [c_ for c_ in range(nc + 1) if top[0][c_] is not None]
                for a_, b_ in zip(cols, cols[1:]): face([wc, top[0][b_], top[0][a_]], li)
            for j in range(nr - 1):
                A_, B_ = top[j], top[j + 1]
                if None in A_ and None not in B_:                                         # here the columns double: one quad and one triangle for each half
                    face([A_[0], A_[2], B_[2], B_[1]], li); face([A_[0], B_[1], B_[0]], li); face([A_[2], A_[4], B_[4], B_[3]], li); face([A_[2], B_[3], B_[2]], li); marks['tri'] += [[A_[0], B_[1], B_[0]], [A_[2], B_[3], B_[2]]]
                elif None in A_: face([A_[0], A_[2], B_[2], B_[0]], li); face([A_[2], A_[4], B_[4], B_[2]], li)
                else:
                    for c_ in range(nc): face([A_[c_], A_[c_ + 1], B_[c_ + 1], B_[c_]], li)
            for j in range(jl, r0):
                for c_ in range(nc): face([lin[j][c_], lin[j + 1][c_], lin[j + 1][c_ + 1], lin[j][c_ + 1]])
            for k, c_ in ((kl, 0), (kr, nc)):                                             # an edge it does not share (its neighbour parts earlier): close it with a wall
                for e in range(bne[k], ne): j = nt + e; face([top[j - 1][c_], top[j][c_], lin[j][c_], lin[j - 1][c_]])
            for k in range(len(und) - 1):
                j = r0 + k; face([top[j][nc], und[k], und[k + 1], top[j + 1][nc]]); face([und[k], top[j][0], top[j + 1][0], und[k + 1]])
            for h_ in ((0, 1, 2), (2, 3, 4)) if nc == 4 else ((0, 1, 2),): face([top[-1][h_[0]], top[-1][h_[1]], top[-1][h_[2]], und[-1]])
            L_ = lin[r0]                                                                  # close the gap between the lining and the underside of the point
            if nc == 2: face([top[r0][0], L_[0], L_[1]]); face([top[r0][2], L_[1], L_[2]])
            else: face([top[r0][0], L_[0], L_[1], L_[2]]); face([top[r0][4], L_[2], L_[3], L_[4]])
            cen = np.array(cen); wmax = max(np.linalg.norm(np.asarray(r_[0]) - np.asarray(r_[-1])) for r_ in gp) / 2
            LK.append(dict(name=o['name'], region=o['region'], sheet=name, pe=(bgr[kl] == 2, bgr[kr] == 2), shared=(bne[kl] > 0 or closed or i > 0, bne[kr] > 0 or closed or i < n - 1), top=top, gp=gp, len=np.r_[0, np.cumsum(np.linalg.norm(np.diff(cen, axis=0), axis=1))], wmax=wmax, nc=nc, wc=wc, r0=r0, nt=nt, tip=cen[-1]))
        if not closed:                                                                    # side walls at both ends of an open sheet
            for k in (-1, n - 1):
                for j in range(jl, nt - 1): face([bi[k][j], bi[k][j + 1], bl[k][j + 1], bl[k][j]])
        orient(V, F, f_start, len(F), seed=None)
    def strand(name, phi, ze, tip, tdir, w, lift, start, kw):
        kw = dict(kw); wf = kw.pop('wfree', w); gamma = kw.pop('gamma', .9); thick = kw.pop('thick', .3); nc = kw.pop('nc', 2); de = nrm(at(phi, ze) - C); top = []; und = []; cen = []; gp = []; f0 = len(F); li = len(LK)
        ts = np.linspace(start, 1, 4)
        for a_, t in enumerate(ts[:-1]):
            c_, n_ = dome(slerp(dw, de, t), lift); tn = nrm(dome(slerp(dw, de, t + .02), lift)[0] - c_); sd = nrm(np.cross(tn, n_)); wq = w * (.30 + .70 * ss(0, 1, a_ / (len(ts) - 2))); t_, b_ = ring(c_, sd, n_, wq, wq, min(.14 * wq, .0022), .0012, .0028, nc); top.append([put(p, .3) for p in t_]); gp.append(list(t_)); und.append(put(b_)); cen.append(c_)
        c0, n0 = dome(de, lift); tE = nrm(c0 - dome(slerp(dw, de, .97), lift)[0]); cf, tf, nf, pf = free(c0, tE, n0, tip, tdir, **kw)
        for q in range(len(cf)):
            sd = nrm(np.cross(tf[q], nf[q])); wl, wr, hr, hd, hb = widths(pf[q], w, w, wf, gamma, thick); t_, b_ = ring(cf[q], sd, nf[q], wl, wr, hr, hd, hb, nc); top.append([put(p, .3) for p in t_]); gp.append(list(t_)); und.append(put(b_)); cen.append(cf[q])
        nr = len(top)
        for j in range(nr - 1):
            for c_ in range(nc): face([top[j][c_], top[j][c_ + 1], top[j + 1][c_ + 1], top[j + 1][c_]], li)
            face([top[j][nc], und[j], und[j + 1], top[j + 1][nc]]); face([und[j], top[j][0], top[j + 1][0], und[j + 1]])
        for r_ in (0, nr - 1): face([top[r_][0], top[r_][1], top[r_][2], und[r_]])
        orient(V, F, f0, len(F), seed='volume'); cen = np.array(cen); LK.append(dict(name=name, region='strand', sheet='strand', top=top, gp=gp, len=np.r_[0, np.cumsum(np.linalg.norm(np.diff(cen, axis=0), axis=1))], wmax=max(w, wf), nc=nc, wc=None, r0=0, nt=0, tip=cen[-1]))
    def tier(key):
        T = P[key]; S = []
        for sg in (1, -1):
            for k, (ph, w, nc, rs, dz, dn, part) in enumerate(T['locks']):
                if ph == 180 and sg < 0: continue
                f = sg * ph; z, rx, ry = T['tip']; sw = T['sweep'] * ss(175, 90, ph); reg = {'T': 'topside' if ph < 115 else 'topback', 'M': 'mid', 'L': 'low'}[key]
                S.append(dict(name=f'{key}{k + 1}{"LR"[sg < 0] if ph < 180 else ""}', region=reg, phi=f, ze=T['ze'] - T['zdrop'] * ss(100, 172, ph), tip=tier_tip(f + sg * sw, z - T['drop'] * ss(100, 172, ph) + dz, rx * rs, ry * rs), tdir=out(f + sg * (sw + 22 * ss(175, 90, ph)), dn),
                    w=w, twist=0, gamma=T['gamma'], thick=T['thick'], rise=0, nc=nc, flare=T['flare'] * ss(55, 80, ph), via=nrm(at(f - sg * T['comb'] * ss(178, 100, ph), 1.668) - C), ext=T['ext'], wk=1.0, kw={}))
        return T, S
    # ---------------- top sheet: all the way round the whorl, with the fringe
    T, S = tier('T')
    for name, reg, phi, ze, tip, td, w, rise, part, kw in P['front']:
        kw = dict(kw); S.append(dict(name=name, region=reg, phi=phi, ze=ze, tip=tip, tdir=td, w=w, wfree=kw.pop('wfree', w), twist=0, gamma=kw.pop('gamma', .9), thick=kw.pop('thick', .2), rise=rise, nc=kw.pop('nc', 2), flare=0, via=nrm(slerp(dw, PART, part)), ext=[], kw=kw))
    S.sort(key=lambda o: o['phi']); sheet('top', S, T['ts'], T['lift'], True, T['jl'], True, P['halve'], (.85, .55, .35))
    # ---------------- the two sheets underneath: open at the front, rooted out of sight under the one above
    for key in ('M', 'L'):
        T, S = tier(key); S.sort(key=lambda o: o['phi'] % 360); sheet(key, S, T['ts'], T['lift'], False, T['jl'], False, 0, (.5, .45, .35))
    for name, phi, ze, tip, td, w, lift, start, kw in P['strands']: strand(name, phi, ze, tip, td, w, lift, start, kw)
    nl = len(V); fl_ = len(F); hair5.CAPK = CAPK; cv, cf_, crow = hair5.cap(inset=.0165)
    for f in cf_: face([i + nl for i in f])
    V = np.array(V + list(cv)); NK = np.array(NK + [0.0] * len(cv)); q = V[F[fl_]]
    if np.cross(q[1] - q[0], q[2] - q[0])[2] < 0:
        for k in range(fl_, len(F)): F[k] = F[k][::-1]
    vn = np.zeros_like(V)
    for f in F:
        q = V[f]; nq = np.cross(q[1] - q[0], q[2] - q[0]) if len(f) == 3 else np.cross(q[2] - q[0], q[3] - q[1])
        for i in f: vn[i] += nq
    vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12
    # ---------------- UVs: every lock is a straight upright strip from the first ring to its tip; undersides and lining share one dark patch; the cap is laid out flat from above
    import cv2
    S_ = tex; img = np.zeros((S_, S_, 3), np.float32); img[:] = (.40, .036, .088); FU = [None] * len(F); x0 = 6; y0 = 6; rowh = 0; uvs = {}
    for li in sorted(range(len(LK)), key=lambda i: -LK[i]['len'][-1]):
        l = LK[li]; nc = l['nc']; top = l['top']; m = len(top); ln = l['len']; hpx = int(ln[-1] * 2500) + 2; wt = max(24, int(l['wmax'] * 2 * 1700)); w = wt + 4
        if x0 + w > S_ - 6: x0 = 6; y0 += rowh + 6; rowh = 0
        rowh = max(rowh, hpx); vv = y0 + ln / ln[-1] * (hpx - 2) + 1; ut = x0 + np.linspace(0, 1, nc + 1) * (wt - 2) + 1; uvt = {}
        for i in range(m):
            for j in range(nc + 1):
                if top[i][j] is not None: uvt[top[i][j]] = (ut[j], vv[i])
        if l['wc'] is not None: uvt[l['wc']] = (ut[nc // 2], vv[0])
        uvs[li] = uvt
        if paint:
            g = np.array(l['gp'], np.float32); gn = np.array([[vn[i] if i is not None else nrm((np.asarray(p) - C) / R ** 2) for i, p in zip(ri, rp)] for ri, rp in zip(top, l['gp'])], np.float32)
            xs = np.interp(np.arange(wt), ut - x0, np.arange(nc + 1)).astype(np.float32); ys = np.interp(np.arange(hpx), vv - y0, np.arange(m)).astype(np.float32)
            mx, my = np.meshgrid(xs, ys); pw = cv2.remap(g, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); nw = cv2.remap(gn, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            col = colour(pw, nw, False, None); e = np.abs(np.linspace(-1, 1, wt))[None, :, None]; fr = np.clip((ys - .45 * max(l['nt'], 1)) / (.45 * max(l['nt'], 1) + 1e-6), 0, 1)[:, None, None]
            col = col * (1 - .15 * fr * np.clip((e - .70) / .30, 0, 1) ** 1.5)                                                   # a shade deeper in the pleats, towards the rim only
            if l['sheet'] != 'strand':                                                    # and a drawn line in each pleat, fading out towards the crown; the parting keeps its line all the way up
                hw = np.interp(ys, np.arange(m), [np.linalg.norm(np.asarray(r_[0]) - np.asarray(r_[-1])) / 2 for r_ in l['gp']])[:, None]; us_ = np.linspace(-1, 1, wt)[None, :]; rr = ys[:, None]; ink = np.array([.30, .022, .060], np.float32)
                for sg_, pe_, sh_ in ((-1, l['pe'][0], l['shared'][0]), (1, l['pe'][1], l['shared'][1])):
                    if not sh_: continue
                    grow = np.clip((rr - (.22 if pe_ else .30) * l['nt']) / (.5 * l['nt']), 0, 1) * np.clip((l['r0'] + .8 - rr) / .8, 0, 1); lw_ = (.0022 if pe_ else .0019) * grow
                    a_ = np.clip((lw_ - (1 - sg_ * us_) * hw) / .0007, 0, 1)[..., None]; col = col * (1 - a_) + ink * a_
            img[y0:y0 + hpx, x0:x0 + wt] = col
        x0 += w + 2
    y0 += rowh + 8; dark = (S_ - 20.5, y0 + 20.5); cs = S_ - y0 - 6; cx, cy = S_ // 2, y0 + cs // 2; sc = cs / 2 / .16; assert cs > 150, ('texture full', y0)
    if paint: img[y0:S_] = (.46, .045, .10); img[y0:y0 + 44, S_ - 44:] = (.40, .036, .088)
    for k, f in enumerate(F):
        if k >= fl_: FU[k] = [(cx + V[i][0] * sc * .8, cy + (V[i][1] - C[1]) * sc * .8) for i in f]
        elif own[k] >= 0: FU[k] = [uvs[own[k]][i] for i in f]
        else: FU[k] = [dark] * len(f)
    FU = [[(u / S_, 1 - v / S_) for u, v in f] for f in FU]
    reg = ['cap' if k >= fl_ else (LK[own[k]]['region'] if own[k] >= 0 else 'under') for k in range(len(F))]
    return dict(V=V, F=F, UV=FU, img=img, locks=LK, own=own, nl=nl, vn=vn, nk=NK, reg=reg, marks=marks)

def orient(V, F, a, b, seed=None):
    """make faces a..b wind the same way (flood over shared edges), then outward: away from the dome's centre for a sheet, by volume for a closed strand"""
    E = collections.defaultdict(list)
    for k in range(a, b):
        f = F[k]
        for i in range(len(f)): E[(min(f[i], f[(i + 1) % len(f)]), max(f[i], f[(i + 1) % len(f)]))].append(k)
    seen = set(); comps = []
    for s in range(a, b):
        if s in seen: continue
        seen.add(s); q = [s]; comp = [s]
        while q:
            k = q.pop(); f = F[k]; de = {(f[i], f[(i + 1) % len(f)]) for i in range(len(f))}
            for (x, y) in list(de):
                for o in E[(min(x, y), max(x, y))]:
                    if o in seen: continue
                    g = F[o]
                    if any((g[i], g[(i + 1) % len(g)]) == (x, y) for i in range(len(g))): F[o] = g[::-1]
                    seen.add(o); q.append(o); comp.append(o)
        comps.append(comp)
    for comp in comps:
        if seed == 'volume':
            vol = sum(np.dot(V[F[k][0]], np.cross(V[F[k][i]], V[F[k][i + 1]])) for k in comp for i in range(1, len(F[k]) - 1)); bad = vol < 0
        else:
            k = comp[0]; p = [np.asarray(V[i]) for i in F[k]]; nq = np.cross(p[1] - p[0], p[2] - p[0]); bad = nq @ (np.mean(p, 0) - C) < 0      # the first face of a sheet is on its outer side
        if bad:
            for k in comp: F[k] = F[k][::-1]

def check(h):
    V, F = h['V'], h['F']; E = collections.Counter(tuple(sorted((f[i], f[(i + 1) % len(f)]))) for f in F for i in range(len(f))); D2 = collections.Counter((f[i], f[(i + 1) % len(f)]) for f in F for i in range(len(f)))
    rim = sum(l['nc'] for l in h['locks'] if l['sheet'] == 'top'); crown = sum((l['nc'] // 2 if l['nc'] == 4 else l['nc']) for l in h['locks'] if l['sheet'] == 'top')
    return 'locks %d (top %d, middle %d, low %d, strands %d) | columns round the top sheet: %d at the crown, %d at the rim | points %d, quads %d, tris %d -> triangles %d | open edges %d, edges with 3+ faces %d, turned %d' % (
        len(h['locks']), *[sum(l['sheet'] == s for l in h['locks']) for s in ('top', 'M', 'L', 'strand')], crown, rim, len(V), sum(len(f) == 4 for f in F), sum(len(f) == 3 for f in F), sum(len(f) - 2 for f in F), sum(c == 1 for c in E.values()), sum(c > 2 for c in E.values()), sum(c > 1 for c in D2.values()))

if __name__ == '__main__':
    import cv2, pickle, sys
    h = build(); print(check(h))
    cv2.imwrite('hair5.png', (np.clip(h['img'], 0, 1)[..., ::-1] * 255).astype(np.uint8))
    pickle.dump(dict(V=h['V'], F=h['F'], UV=h['UV'], vn=h['vn'], own=h['own'], names=[l['name'] for l in h['locks']], nl=h['nl'], nk=h['nk'], reg=h['reg']), open('hair5.pkl', 'wb'))
