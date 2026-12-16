# ツバメのシートから、目と足の位置を正しく取る
import numpy as np, cv2
def eye(sp):
    """目＝頭の中の、丸くて暗い小さな点（くちばしは細長いので外す）"""
    o, a, off = sp; m = ((o.max(axis=2) < 70) & (a > 0.8)).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m); best = None
    for i in range(1, n):
        x, y, w, h, ar = st[i]
        if not (12 < ar < 600): continue
        rnd = ar / (w * h + 1e-6); asp = max(w, h) / max(1, min(w, h))
        if asp > 1.8 or rnd < 0.5: continue
        sc = ar
        if best is None or sc > best[0]: best = (sc, cen[i])
    return None if best is None else (best[1][0] + off[0], best[1][1] + off[1])
def feet(sp):
    """足＝おなか（クリーム色）のいちばん下の点の真下で、いちばん下の不透明な点"""
    o, a, off = sp; b, g, r = [o[..., i].astype(int) for i in range(3)]
    belly = (r > 215) & (g > 190) & (b > 150) & (a > 0.8)
    ys, xs = np.where(belly)
    if len(ys) < 50: return None
    yb = np.percentile(ys, 99); xb = xs[ys >= yb - 3].mean()
    x0, x1 = int(xb - 4), int(xb + 46); col = a[:, max(0, x0):x1]   # 尾は左下にのびるので、おなかの下から右側だけを見る
    yy = np.where(col.max(axis=1) > 0.5)[0]; yy = yy[yy > yb]
    if len(yy) == 0: return None
    # 足の先：いちばん下の行の、その窓の中での x の平均
    ylo = yy.max(); xx = np.where(a[ylo - 3:ylo + 1, max(0, x0):x1].max(axis=0) > 0.5)[0] + max(0, x0)
    if ylo - yb < 6: return None   # 足が見えない（飛んでいるコマ）
    return (xx.mean() + off[0], ylo + off[1])
