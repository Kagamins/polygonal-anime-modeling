# polygonal-anime-modeling / scripts/07_hair/hair_long_map.py
# Origin: Silver 19 Dec (original file sv/hmap_s.py).
# What: Map for the long hair.
# Local imports: hair_s, zr (keep them in the same folder or on sys.path).
# Paths to set (relative to the folder you run from): /tmp/hmap.jpg
# Run with Blender's Python (pip 'bpy' module, or: blender -b -P hair_long_map.py -- args) when it imports bpy; else plain Python 3 + numpy/opencv.

"""Silver's hair map, drawn from the list hair_s.py builds from: regions in colours, every column and ring, the pole, the parting, where the sheet parts into points"""
import numpy as np, cv2, pickle, sys
from zr import render
import hair_long_chains as hs
RC = dict(fringe=(120, 190, 255), lock=(140, 225, 160), back=(245, 200, 150), dome=(235, 235, 235), lining=(150, 140, 170))
def view(h, v, k=.0011, size=(520, 620), z0=1.74, xc=None, extra=None):
    n0 = h['n0']; F = [f for f in h['F'] if max(f) < n0]; R = h['reg'][:len(F)]; V = h['V']; Cc = [RC[r] for r in R]
    Fa, Ca = (F + extra[1], Cc + extra[2]) if extra else (F, Cc); Va = np.vstack([V, extra[0]]) if extra else V
    if extra: Fa = F + [[i + len(V) for i in f] for f in extra[1]]
    img, zb, P, dp = render(Va, Fa, Ca, v, k=k, size=size, z0=z0, xc=xc, full=True); H, W = img.shape[:2]; seen = set()
    for f in F:
        for i in range(len(f)):
            e = (min(f[i], f[(i + 1) % len(f)]), max(f[i], f[(i + 1) % len(f)]))
            if e in seen: continue
            seen.add(e); q = (P[e[0]] + P[e[1]]) / 2; x, y = int(q[0]), int(q[1])
            if 0 <= x < W and 0 <= y < H and (dp[e[0]] + dp[e[1]]) / 2 <= zb[y, x] + .004:
                ja, jb = h['meta'][e[0]][0], h['meta'][e[1]][0]; part = ja is not None and ja == jb and (ja % 48) in (0,); cv2.line(img, tuple(np.round(P[e[0]] * 8).astype(int)), tuple(np.round(P[e[1]] * 8).astype(int)), (40, 40, 200) if part else (70, 55, 55), 2 if part else 1, cv2.LINE_AA, 3)
    p = P[0] if h['meta'][0][2] == 'dome' and h['meta'][0][0] is None else None
    i0 = [i for i in range(n0) if h['meta'][i][0] is None and h['meta'][i][2] == 'dome'][0]; x, y = int(P[i0][0]), int(P[i0][1])
    if 0 <= x < W and 0 <= y < H and dp[i0] <= zb[y, x] + .004: cv2.circle(img, (x, y), 6, (0, 0, 230), -1, cv2.LINE_AA)
    return img
if __name__ == '__main__':
    h = pickle.load(open('hair.pkl', 'rb')); T = cv2.imread('ref/silver_head_parts.png'); sp = [(16, 244), (264, 488), (508, 737), (1000, 1230)]; ref = [cv2.resize(T[150:500, a - 8:b + 8], (400, int(350 * 400 / (b - a + 16)))) for a, b in sp]
    hd = np.load('old.npz'); m = hd['fp'] == 22; Fh = [list(f) for f in hd['F'][m]]; ex = (hd['V'], Fh, [(205, 215, 240)] * len(Fh))
    a = [view(h, v, extra=ex, size=(520, 760), k=.0011) for v in ('front', 'left', 'back')] + [view(h, 'top', size=(520, 760), k=.0011, extra=ex)[::-1]]
    hh = max(r.shape[0] for r in ref); top = np.hstack([cv2.copyMakeBorder(r, 0, hh - r.shape[0], 60, 60, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for r in ref]); bot = np.hstack(a); top = cv2.resize(top, (bot.shape[1], int(top.shape[0] * bot.shape[1] / top.shape[1])))
    lab = np.full((60, bot.shape[1], 3), 255, np.uint8); cv2.putText(lab, 'red dot: pole (whorl)   red line: parting   orange: fringe, 5 points   green: locks in front of the ears   blue: back sheet, 11 points', (14, 38), cv2.FONT_HERSHEY_SIMPLEX, .62, (40, 40, 40), 1, cv2.LINE_AA)
    cv2.imwrite(sys.argv[1] if len(sys.argv) > 1 else '/tmp/hmap.jpg', np.vstack([top, lab, bot]), [1, 88])
