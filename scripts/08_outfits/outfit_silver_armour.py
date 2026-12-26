# polygonal-anime-modeling / scripts/08_outfits/outfit_silver_armour.py
# Origin: Silver 19 Dec (original file sv/silver.py).
# What: Armour character example: plates lifted off the body, pauldrons, orbs, crest, boots.
# Local imports: forms, look_s, parts, solia_build (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/sol5/bones.json, /tmp/sv.jpg
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P outfit_silver_armour.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Silver, every part but head and hair. Design read off the part-view sheets: white armour with red trim and red orbs in silver rings on a black suit."""
from parts import *
import forms
Yf = lambda z: np.array([sm.body(float(q))[2] for q in np.atleast_1d(z)]); Yb = lambda z: np.array([sm.body(float(q))[3] for q in np.atleast_1d(z)])
TORSO = lambda P: np.abs(P[:, 0]) < .150
def front(P): z = np.clip(P[:, 2], .95, 1.5); m = (Yf(z) + Yb(z)) / 2; return ss(.01, -.02, P[:, 1] - m)      # 1 on the front half, 0 on the back
def build():
    PARTS.clear(); x = np.abs(S[:, 0]); z = S[:, 2]
    part('body', 'body', S, H, WB, mirror=False)
    # ---- chest armour: a bustier with a V neck in front and a plate over the shoulder blades, one shell
    def chest(P):
        ax = np.abs(P[:, 0]); zz = P[:, 2]; f = front(P)
        low = 1.238 - .030 * g(ax, .068, .032) + .018 * g(ax, 0, .020); top = 1.292 + .125 * np.clip(ax / .105, 0, 1) ** 1.05
        lowb = 1.228 + .0 * ax; topb = 1.432 - .05 * np.clip((ax - .09) / .04, 0, 1)
        lo = low * f + lowb * (1 - f); hi = top * f + topb * (1 - f); return np.minimum(zz - lo, hi - zz)
    shell('chest_armour', 'chest', chest, lambda P: .0055 + .0025 * front(P) * g(np.abs(P[:, 0]), .07, .05), where=lambda P: (np.abs(P[:, 0]) < .136) & (P[:, 2] > 1.19) & (P[:, 2] < 1.44))
    # ---- thigh band: red over white, higher on the outside
    def band(P): ax = np.abs(P[:, 0]); top = .842 + .046 * np.clip((ax - .085) / .095, -1, 1) * front(P) + .012 * (1 - front(P)); return np.minimum(top - P[:, 2], P[:, 2] - (top - .058))
    shell('thigh_band', 'band', band, .0035, where=lambda P: (P[:, 2] > .70) & (P[:, 2] < .915))
    # ---- shin: the white boot shaft from under the knee to the ankle, cut to a point behind the knee
    def shin(P): bk = 1 - ss(-.02, .02, -(P[:, 1] - (-.045))); top = .588 - .040 * bk * g(np.abs(P[:, 0]), .095, .03) + .012 * (1 - bk) * 0; return np.minimum(top - P[:, 2], P[:, 2] - .186)
    shell('shin', 'armor', shin, .007, where=lambda P: P[:, 2] < .62)
    # ---- forearm: bracer widening to a big silver cuff at the wrist
    ex, ey, ez = np.array((1., 0, 0)), np.array((0, 1., 0)), np.array((0, 0, 1.)); ac = lambda q: np.array((q, sm.arm(q)[0], sm.arm(q)[1]))
    tube('bracer', 'armor', [(ac(q), ey, ez, r, r, 2.3) for q, r in ((.383, .033), (.386, .044), (.40, .049), (.45, .054), (.50, .057), (.545, .058), (.548, .034))], 'lowerarm_l', close=(False, False))
    tube('bracer_ring', 'metal', [(ac(q), ey, ez, r, r, 2.3) for q, r in ((.378, .034), (.380, .047), (.392, .048), (.394, .034))], 'lowerarm_l', close=(False, False))
    tube('bracer_cuff', 'metal', [(ac(q), ey, ez, r, r, 2.4) for q, r in ((.532, .050), (.535, .063), (.560, .066), (.583, .064), (.586, .054), (.580, .050), (.575, .032))], 'lowerarm_l', close=(False, False))
    # ---- shoulder: round cap with an orb in front
    pc = np.array((.158, -.028, 1.408)); cap('pauldron', 'armor', pc, (ey, -ex * math.cos(D(28)) + ez * 0 - ez * math.sin(D(28)) * 0, None) if False else (ey, np.cross(np.array((math.sin(D(30)), 0, math.cos(D(30)))), ey), np.array((math.sin(D(30)), 0, math.cos(D(30))))), (.066, .058, .064), 'upperarm_l', cover=.60, n=10)
    on = np.array((.10, -1., .12)); on /= np.linalg.norm(on); orb('pauldron_orb', pc + on * np.array((.058, .066, .064)) * .985, on, .019, 'upperarm_l')
    # ---- knee: pointed guard in front, an orb on each side of the joint
    kc = np.array((.094, -.058, .598)); kn = np.array((0, -1., .06)); kn /= np.linalg.norm(kn); ka, kb, _ = frame(kn)
    def shield(d): s = d.copy(); s[1] *= 1 + .55 * max(0., -d[1]) ** 2; return s      # longer and narrower towards the bottom
    cap('knee_guard', 'armor', kc, (ka, kb, kn), (.058, .098, .062), {'calf_l': .65, 'thigh_l': .35}, cover=.50, squash=shield)
    for sx, nm in ((1, 'knee_orb_out'), (-1, 'knee_orb_in')):
        c_ = np.array((.094 + sx * .052, -.046, .600)); orb(nm, c_, (sx, -.15, 0), .017 if sx > 0 else .012, {'calf_l': .65, 'thigh_l': .35})
    # ---- ankle ring with an orb outside, then the heeled boot
    A0 = np.array((.096, -.014, .198)); tube('ankle_ring', 'metal', [(A0 + ez * q, ex, ey, rx, ry, 2.2) for q, rx, ry in ((-.030, .034, .046), (-.027, .046, .058), (.0, .048, .060), (.024, .046, .058), (.027, .036, .048))], 'calf_l', close=(False, False))
    orb('ankle_orb', A0 + np.array((.047, .004, -.002)), (1, 0, 0), .017, 'calf_l')
    boot(); hands(); neck()
    return PARTS
def boot():
    ex, ey, ez = np.eye(3); xs = lambda y: .096 + .011 * (-y) / .19
    sole = lambda y: np.interp(y, [-.202, -.185, -.125, -.085, -.04, .0, .046], [.016, .004, .004, .030, .074, .098, .104]); upper = lambda y: np.interp(y, [-.202, -.185, -.15, -.10, -.06, .0, .046], [.020, .040, .062, .110, .178, .188, .184])
    hw = lambda y: np.interp(y, [-.202, -.185, -.15, -.12, -.08, -.03, .02, .046], [.012, .030, .042, .046, .041, .036, .034, .026])
    R = []
    for y in (-.202, -.192, -.175, -.150, -.122, -.095, -.068, -.040, -.012, .016, .036, .046):
        zb, zt = sole(y), upper(y); R.append(((xs(y), y, (zb + zt) / 2), ex, ez, hw(y), (zt - zb) / 2, 2.6))
    w = lambda V: wone(len(V), foot_l=1) * (1 - ss(-.100, -.128, V[:, 1]))[:, None] + wone(len(V), ball_l=1) * ss(-.100, -.128, V[:, 1])[:, None]
    tube('boot', 'boot', R, w, n=12, close=(True, True), out=lambda c: c - np.array((xs(c[1]), c[1], (sole(c[1]) + upper(c[1])) / 2)) + np.array((0, 1e-4 * (c[1] + .08), 0)))
    tube('heel', 'sole', [((.096, y0 + (y1 - y0) / 2, z_), ex, ey, hx, (y1 - y0) / 2, 3.0) for z_, y0, y1, hx in ((.104, -.012, .046, .027), (.085, -.004, .046, .025), (.04, .012, .044, .019), (.0, .016, .042, .018))], 'foot_l', n=8, close=(False, True))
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
def neck():
    """choker: a red band round the neck with a small gem in front"""
    ex, ey, ez = np.eye(3); c = np.array((0, -.014, 1.449)); tl = np.array((0, .18, 1.)); tl /= np.linalg.norm(tl); a, b = ex, np.cross(tl, ex)
    tube('choker', 'trim', [(c + tl * q, a, b, rx, ry, 2.1) for q, rx, ry in ((-.011, .041, .045), (-.009, .0455, .0495), (.009, .0445, .0485), (.011, .040, .044))], 'neck_01', n=16, close=(False, False), mirror=False)
KCOL = dict(chest=(245, 245, 245), body=(200, 190, 185), armor=(245, 245, 245), band=(90, 90, 230), metal=(160, 160, 165), orb=(40, 40, 200), boot=(240, 240, 240), sole=(40, 40, 40), hand=(60, 60, 60), trim=(40, 40, 210), hair=(230, 225, 235))
def merged(P=None, mirror=True):
    V = []; F = []; C = []; o = 0
    for p in (P or PARTS):
        for sx in ((1, -1) if (p['mirror'] and mirror) else (1,)):
            V.append(p['V'] * (sx, 1, 1)); F += [[i + o for i in (f if sx > 0 else f[::-1])] for f in p['F']]; C += [KCOL[p['kind']]] * len(p['F']); o += len(p['V'])
    return np.concatenate(V), F, C
if __name__ == '__main__':
    import cv2; from zr import render
    build(); V, F, C = merged(); print('parts', [(p['name'], len(p['V']), sum(len(f) - 2 for f in p['F']) * (2 if p['mirror'] else 1)) for p in PARTS]); print('triangles', sum(len(f) - 2 for f in F))
    import look_s
    a = [look_s.wire(V, F, v, k=.00125, size=(560, 1460), z0=1.75) if False else render(V, F, C, v, k=.00125, size=(620, 1460), z0=1.75) for v in ('front', 'left', 'back', 'q34')]; cv2.imwrite('/tmp/sv.jpg', np.hstack(a), [1, 88])
