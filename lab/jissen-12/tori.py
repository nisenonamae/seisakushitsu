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

# ---- 一般的な鳥の影絵（特定の種にしない）。左向きに飛ぶ。p＝羽ばたきの位相 0〜1（0＝つばさが上）----
import math
def kage(im, x, y, L, p, col, rot=0.0):
    """L＝体の長さ（px）。モデル：中くらいのシギ・チドリ類（夜に渡る。羽ばたきつづけて飛ぶ・1秒に約6回・時速50〜60キロ）。
    打ちおろしは打ちあげより少し長い（位相の 0〜0.55 が打ちおろし）"""
    th = math.cos(math.pi * (p / 0.55)) if p < 0.55 else -math.cos(math.pi * ((p - 0.55) / 0.45))      # +1 上 〜 −1 下
    up = 0.95 * th if th > 0 else 0.62 * th                                                              # 上は高く、下は浅く
    c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    def P(a, b): return (x + (a * c - b * s_) * L, y + (a * s_ + b * c) * L)
    body = [P(-0.50, 0.00), P(-0.30, -0.11), P(0.05, -0.12), P(0.38, -0.05), P(0.62, -0.02), P(0.60, 0.04), P(0.36, 0.07), P(0.02, 0.13), P(-0.30, 0.10)]
    wing = [P(-0.22, -0.02), P(-0.06, -0.50 * up - 0.06), P(0.30, -0.92 * up), P(0.20, -0.40 * up + 0.02), P(0.16, 0.02)]   # 肩 → 手首 → 先 → 後ろのふち
    wing2 = [P(-0.16, -0.02), P(0.02, -0.44 * up - 0.03), P(0.40, -0.80 * up), P(0.24, 0.02)]                              # 向こう側のつばさ（少し後ろ）
    for poly in (wing2, body, wing): cv2.fillPoly(im, [np.array(poly, np.float32).astype(np.int32)], col, cv2.LINE_AA)
    hx, hy = P(-0.50, -0.03); cv2.circle(im, (int(hx), int(hy)), max(int(0.105 * L), 1), col, -1, cv2.LINE_AA)
    cv2.fillPoly(im, [np.array([P(-0.58, -0.06), P(-0.80, -0.02), P(-0.58, 0.01)], np.float32).astype(np.int32)], col, cv2.LINE_AA)   # 短いくちばし
