# polygonal-anime-modeling / scripts/00_common/thumbs.py
# Origin: Solia v2 (original file sv/thumbs.py).
# What: Rewrites only the thumb tracks of clips so the thumb folds over a closing fist.
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P thumbs.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Fold the thumb over the fingers whenever the hand closes. Only the thumb tracks of the clips are rewritten."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix, Quaternion
from scipy.optimize import minimize
def ss(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def use(arm, A):
    if not arm.animation_data: arm.animation_data_create()
    arm.animation_data.action = A; arm.animation_data.action_slot = [s for s in A.slots if s.target_id_type == 'OBJECT'][0]
def curls(arm, s):
    P = lambda b: arm.pose.bones[f'{b}_{s}'].head; w = P('hand'); ax = P('middle_01') - w
    return min(math.degrees((P('index_02') - P('index_01')).angle(ax)), math.degrees((P('middle_02') - P('middle_01')).angle(ax)))
TW = .6          # price of twisting the thumb about its own length
JW, GAP = 40, .0215      # pull of the joint towards the index finger; nearest the bones may come
LIM = 60         # price of bending a joint past about 57 degrees: past that the knuckle tears open
NAIL = (.48, .11, .84)      # where the thumbnail points at rest; the mesh uses the same direction
REACH = -.25     # where the tip rests: 0 on the middle finger, towards 1 on the ring finger, below 0 back to the index
def solve(arm, s):
    """tucked thumb for the fist that the armature is in now -> three local rotations"""
    pb, B = arm.pose.bones, arm.data.bones; N = [f'thumb_0{i}_{s}' for i in (1, 2, 3)]; hand = pb[f'hand_{s}'].matrix.copy(); rel = [(B[N[0]].parent.matrix_local.inverted() if i == 0 else B[N[i - 1]].matrix_local.inverted()) @ B[N[i]].matrix_local for i in range(3)]
    nail = Vector((NAIL[0] * (1 if s == 'l' else -1), NAIL[1], NAIL[2])); hinge = []
    for n in N: b = B[n]; d = (b.tail_local - b.head_local).normalized(); hinge.append((b.matrix_local.to_3x3().inverted() @ d.cross(nail)).normalized())
    H = lambda b: pb[f'{b}_{s}'].head; seg = lambda f: ((H(f + '_02') + H(f + '_03')) / 2, (H(f + '_03') - H(f + '_02')).normalized())
    palm = (H('hand') + H('middle_01')) / 2; out = {}
    for f in ('index', 'middle', 'ring'): c, d = seg(f); v = c - palm; out[f] = (c, (v - d * v.dot(d)).normalized())
    goal_tip = out['middle'][0] * (1 - REACH) + out['ring' if REACH > 0 else 'index'][0] * abs(REACH) + out['middle'][1] * .0225 if REACH > 0 else out['middle'][0] * (1 + REACH) - out['index'][0] * REACH + out['middle'][1] * .0235; goal_j = out['index'][0] + out['index'][1] * .0245
    fin = [(H(f + a), H(f + b)) for f in ('index', 'middle', 'ring') for a, b in (('_01', '_02'), ('_02', '_03'))]
    def quats(x): r = Vector(x[:3]); return [Quaternion(r.normalized(), r.length) if r.length > 1e-6 else Quaternion(), Quaternion(hinge[1], x[3]), Quaternion(hinge[2], x[4])]
    def fk(x):
        M = hand; J = []
        for i, q in enumerate(quats(x)): M = M @ rel[i] @ q.to_matrix().to_4x4(); J.append(M.translation.copy())
        J.append(M @ Vector((0, (B[N[2]].tail_local - B[N[2]].head_local).length, 0))); return J
    def dseg(p, a, b): d = b - a; t = min(1, max(0, (p - a).dot(d) / d.length_squared)); return (p - a - d * t).length
    def cost(x):
        J = fk(x); c = 40 * (J[3] - goal_tip).length_squared + JW * (J[2] - goal_j).length_squared
        for p in (J[1], (J[1] + J[2]) / 2, J[2], (J[2] + J[3]) / 2, J[3]): c += sum(60 * max(0, GAP - dseg(p, a, b)) ** 2 for a, b in fin)
        return c * 1e3 + .05 * (x[0] ** 2 + x[2] ** 2) + TW * x[1] ** 2 + .03 * (x[3] - .45) ** 2 + .03 * (x[4] - .55) ** 2 + LIM * (max(0, abs(x[3] - .45) - .55) ** 2 + max(0, abs(x[4] - .45) - .55) ** 2)
    best = min((minimize(cost, x0, method='Nelder-Mead', options=dict(maxiter=4000, xatol=1e-4, fatol=1e-7)) for x0 in ([0, 0, 0, .4, .5], [0, 1.3, 0, .4, .5], [0, -1.3, 0, .4, .5], [.5, 0, 0, .4, .5], [-.5, 0, 0, .4, .5], [0, .5, 0, .4, .5], [0, -.5, 0, .4, .5], [0, 0, .6, .4, .5], [0, 0, -.6, .4, .5])), key=lambda r: r.fun)
    J = fk(best.x); print(f'thumb {s}: tip {(J[3] - goal_tip).length * 1000:.1f} mm from the fingers it should rest on, joint {(J[2] - goal_j).length * 1000:.1f} mm, bends', [round(math.degrees(v)) for v in best.x])
    return quats(best.x)
def tuck(arm, ref='punch_cross_fit', frac=.45, lo=48, hi=78):
    sc = bpy.context.scene; A0 = bpy.data.actions[ref]; use(arm, A0); f0, f1 = A0.frame_range; T = {}
    for s in 'lr':
        fr = max(range(int(f0), int(f1) + 1), key=lambda f: (sc.frame_set(f), curls(arm, s))[1]); sc.frame_set(fr); T[s] = solve(arm, s)
    n = 0
    for A in list(bpy.data.actions):
        use(arm, A); f0, f1 = [int(round(v)) for v in A.frame_range]; new = {}
        for f in range(f0, f1 + 1):
            sc.frame_set(f)
            for s in 'lr':
                k = ss(lo, hi, curls(arm, s))
                for i in range(3): b = f'thumb_0{i + 1}_{s}'; q = arm.pose.bones[b].rotation_quaternion.copy(); t = T[s][i].copy(); t = t if q.dot(t) >= 0 else -t; new.setdefault(b, []).append((f, q.slerp(t, k), k))
        bag = A.layers[0].strips[0].channelbag(arm.animation_data.action_slot)
        for b, L in new.items():
            if max(k for _, _, k in L) <= 0: continue
            n += 1; path = f'pose.bones["{b}"].rotation_quaternion'; prev = None; Q = []
            for f, q, _ in L: q = q if prev is None or q.dot(prev) >= 0 else -q; Q.append((f, q)); prev = q
            for c in range(4):
                fc = bag.fcurves.find(path, index=c) or bag.fcurves.new(path, index=c); fc.keyframe_points.clear(); fc.keyframe_points.add(len(Q)); co = [v for f, q in Q for v in (f, q[c])]; fc.keyframe_points.foreach_set('co', co)
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
                fc.update()
    print('thumb tracks rewritten:', n, 'of', len(bpy.data.actions) * 6); arm.animation_data.action = None
    for p in arm.pose.bones: p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0)
