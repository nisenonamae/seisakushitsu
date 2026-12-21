# 緑の地の部品の絵から、部品を切り出す（オオジシギの姿・町の人）
import numpy as np, cv2
def kiru(path, minA=6000, grow=15):
    s = cv2.imread(path); g = ((s[..., 1] > 150) & (s[..., 2] < 120) & (s[..., 0] < 150)).astype(np.uint8); a = cv2.erode(1 - g, np.ones((3, 3), np.uint8))
    n, l, st, c = cv2.connectedComponentsWithStats(cv2.dilate(a, np.ones((grow, grow), np.uint8)))
    bx = [tuple(int(v) for v in st[i][:4]) for i in range(1, n) if st[i][4] > minA]; hh = s.shape[0]
    bx.sort(key=lambda r: (r[1] + r[3] / 2 > hh / 2, r[0]))                       # 上の段 → 下の段、左から
    return [(s[y:y + h, x:x + w].copy(), cv2.GaussianBlur(a[y:y + h, x:x + w].astype(np.float32), (0, 0), 0.8)) for x, y, w, h in bx]
def hashi(sp):                                                                   # くちばしの先（いちばん左の点）
    ys, xs = np.where(sp[1] > 0.5); i = xs.argmin(); return float(xs[i]), float(ys[xs == xs[i]].mean())
def ashi(sp):                                                                    # 足もと（いちばん下の行のまん中）
    ys, xs = np.where(sp[1] > 0.5); yb = ys.max(); return float(xs[ys > yb - 6].mean()), float(yb)
def atama(sp):                                                                   # 人：上3割のまん中の x と、足もとの y
    ys, xs = np.where(sp[1] > 0.5); yt, yb = ys.min(), ys.max(); return float(xs[ys < yt + (yb - yt) * 0.3].mean()), float(yb)
