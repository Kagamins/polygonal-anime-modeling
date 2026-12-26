# polygonal-anime-modeling / scripts/07_hair/hair_map_draw.py
# Origin: Solia 18 Dec (original file hair5/hairmap.py).
# What: Draws the hair topology map from the same list hair_map_sheets.py builds from.
# Local imports: hair7, zr (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): work/gem/gemini_head_parts.jpg, work/solia/ref_, /tmp/map.jpg
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P hair_map_draw.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""draws the hair's topology map from hair7's list, before the mesh is judged: regions, pole, parting, rings, where columns double, where the rim parts"""
import numpy as np, cv2, sys
import hair_map_sheets as hair7
from zr import render
S = 1.75 / 942; g = np.load('game.npz'); GV, GF, fp = g['V'], g['F'], g['fp']; HF = [list(f) for f in GF[fp == 10]]
def draw(h, view, k, size, z0, xc, base=None, tint=.55, lw=1, labels=False):
    V, F = h['V'], h['F']; Vm = np.r_[GV, V]; Fm = HF + [[i + len(GV) for i in f] for f in F]; col = [(215, 212, 208)] * len(HF) + [hair7.REGION[r] for r in h['reg']]
    img, zb, P, dp = render(Vm, Fm, col, view, k=k, size=size, z0=z0, xc=xc, full=True); P = P[len(GV):]; dp = dp[len(GV):]
    if base is not None: m = (zb < 1e8)[..., None]; img = np.where(m, (base * (1 - tint) + img * tint).astype(np.uint8), base)
    H, W = img.shape[:2]
    def vis(a, b, eps=.004):
        q = (P[a] + P[b]) / 2; x, y = int(q[0]), int(q[1]); return 0 <= x < W and 0 <= y < H and (dp[a] + dp[b]) / 2 <= zb[y, x] + eps
    def line(a, b, c, w): cv2.line(img, tuple(np.round(P[a] * 8).astype(int)), tuple(np.round(P[b] * 8).astype(int)), c, w, cv2.LINE_AA, 3)
    seen = set()
    for f, r in zip(F, h['reg']):
        if r in ('under', 'cap'): continue
        for i in range(len(f)):
            e = (min(f[i], f[(i + 1) % len(f)]), max(f[i], f[(i + 1) % len(f)]))
            if e in seen: continue
            seen.add(e)
            if vis(*e): line(e[0], e[1], (40, 30, 30), lw)
    M = h['marks']
    for t in M['tri']:
        if vis(t[0], t[1]): ov = img.copy(); cv2.fillPoly(ov, [np.round(P[t] * 8).astype(np.int32)], (255, 255, 255), cv2.LINE_AA, 3); img = cv2.addWeighted(ov, .55, img, .45, 0); cv2.polylines(img, [np.round(P[t] * 8).astype(np.int32)], True, (40, 30, 30), lw, cv2.LINE_AA, 3)
    for a, b in M['split']:
        if vis(a, b): line(a, b, (255, 255, 255), lw + 2)
    for a, b in M['part']:
        if vis(a, b, .008): line(a, b, (0, 0, 235), lw + 3)
    p = M['pole']
    if p is not None and 0 <= P[p][0] < W and 0 <= P[p][1] < H and dp[p] <= zb[int(P[p][1]), int(P[p][0])] + .006: cv2.circle(img, tuple(np.round(P[p]).astype(int)), 5 + lw, (0, 0, 235), -1, cv2.LINE_AA); cv2.circle(img, tuple(np.round(P[p]).astype(int)), 5 + lw, (255, 255, 255), 1, cv2.LINE_AA)
    if view == 'top': img = np.ascontiguousarray(img[::-1])
    if labels:
        for l in h['locks']:
            t = l['tip']; q = {'top': (t[0] / k + W / 2, H - (t[1] + .2) / k)}.get(view)
            if q is not None: cv2.putText(img, l['name'], (int(q[0]) - 14, int(q[1]) + 4), 0, .42, (255, 255, 255), 3, cv2.LINE_AA); cv2.putText(img, l['name'], (int(q[0]) - 14, int(q[1]) + 4), 0, .42, (20, 20, 20), 1, cv2.LINE_AA)
    return img
def sheet(h, out='/tmp/map.jpg'):
    N = 760; k = .00050; a = [draw(h, 'top', .00058, (N, N), 1.79, None, labels=True)] + [draw(h, v, k, (N, N), 1.79, None) for v in ('front', 'left', 'back')]
    for im, t in zip(a, ('FROM ABOVE (face at the bottom)', 'FRONT', 'HER LEFT SIDE', 'BACK')): cv2.putText(im, t, (12, 26), 0, .7, (30, 30, 30), 2, cv2.LINE_AA)
    r1 = np.hstack(a); b = []; q = 3
    for v, rv, xc, hw in (('front', 'front', 512, 125), ('left', 'side1', 170, 125), ('back', 'back', 512, 125)):
        ref = cv2.imread('work/solia/ref_%s.png' % rv); big = cv2.resize(ref, None, fx=q, fy=q, interpolation=cv2.INTER_CUBIC); im = draw(h, v, S / q, (big.shape[1], big.shape[0]), 988 * S, xc * q, base=big, tint=.42, lw=1)
        y0, y1 = int((988 - 1.80 / S) * q), int((988 - 1.42 / S) * q); x0 = max(0, (xc - hw) * q); c = im[y0:y1, x0:(xc + hw) * q]; c = cv2.resize(c, (int(c.shape[1] * N / c.shape[0]), N), interpolation=cv2.INTER_AREA); pad = np.full((N, N, 3), 255, np.uint8); o = (N - c.shape[1]) // 2; pad[:, max(o, 0):max(o, 0) + c.shape[1]] = c[:, :N]; b.append(pad)
    L = np.full((N, N, 3), 255, np.uint8); y = 40
    def tx(s, c=(30, 30, 30), sc=.58, dy=30, sw=None):
        nonlocal y
        if sw is not None: cv2.rectangle(L, (20, y - 16), (48, y + 4), sw, -1); cv2.rectangle(L, (20, y - 16), (48, y + 4), (40, 30, 30), 1)
        cv2.putText(L, s, (60 if sw is not None else 20, y), 0, sc, c, 1 if sc < .7 else 2, cv2.LINE_AA); y += dy
    tx('HAIR TOPOLOGY MAP', sc=.8, dy=40); R_ = hair7.REGION
    tx('fringe: combed left from the parting', sw=R_['fringe']); tx('right of the parting', sw=R_['right']); tx('top sheet, sides', sw=R_['topside']); tx('top sheet, back', sw=R_['topback']); tx('middle sheet (under the top)', sw=R_['mid']); tx('low sheet (nape)', sw=R_['low']); tx('strands in front of the ears', sw=R_['strand']); y += 8
    cv2.circle(L, (34, y - 6), 7, (0, 0, 235), -1, cv2.LINE_AA); tx('     the pole (whorl): rows are rings round it'); cv2.line(L, (20, y - 6), (48, y - 6), (0, 0, 235), 4); tx('     the parting: deepest pleat, from pole to forehead')
    cv2.line(L, (20, y - 6), (48, y - 6), (40, 30, 30), 5); cv2.line(L, (20, y - 6), (48, y - 6), (255, 255, 255), 3); tx('     where a sheet parts into points')
    cv2.fillPoly(L, [np.array([[22, y + 2], [46, y + 2], [34, y - 16]])], (255, 255, 255)); cv2.polylines(L, [np.array([[22, y + 2], [46, y + 2], [34, y - 16]])], True, (40, 30, 30), 1, cv2.LINE_AA); tx('     triangle: here the columns double'); y += 8
    for s in hair7.check(h).split(' | ')[:2]: tx(s, sc=.5, dy=26)
    tx('columns run out from pole and parting, swept back', sc=.5, dy=26); tx('each sheet stays welded through its bell', sc=.5, dy=26); tx('lower row: the same map over the concept', sc=.5, dy=26)
    r2 = np.hstack(b + [L]); out_ = np.vstack([r1, r2]); G = cv2.imread('work/gem/gemini_head_parts.jpg')
    if G is not None:
        Gc = G[250:520]; Gc = cv2.resize(Gc, (out_.shape[1], int(Gc.shape[0] * out_.shape[1] / Gc.shape[1])), interpolation=cv2.INTER_CUBIC); cv2.putText(Gc, "PART VIEWS ASKED FROM GEMINI (layout only, not measured)", (12, 28), 0, .7, (30, 30, 30), 2, cv2.LINE_AA); out_ = np.vstack([out_, Gc])
    cv2.imwrite(out, out_, [1, 88]); return out_
if __name__ == '__main__':
    h = hair7.build(paint=False); print(hair7.check(h)); o = sheet(h); print(o.shape)
