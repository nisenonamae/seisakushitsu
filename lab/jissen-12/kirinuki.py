# マゼンタ地の部品の絵を切り出す（ryo_b.masu・fuchi と yori.kesu_mg の写し。sj08 は共通の道具 dougu から読まれるので、sj07・sj08 が dougu を読むと輪になる → 何も読まない小さな形にした。ログ C・12月25日）
import os, numpy as np, cv2
from kumi import AI, put
AI = os.path.join(AI, '')
def fuchi(sp):
    """直すのは、本当に透けている所（地）のそばだけ。内がわ（目など、色のせいで少し透けた所）は元の色のまま、透けをなくす"""
    o, a = sp[0], sp[1].astype(np.float32); soto = (cv2.copyMakeBorder(a, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0) < 0.25).astype(np.uint8); soto = cv2.morphologyEx(soto, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); dd = cv2.distanceTransform(1 - soto, cv2.DIST_L2, 5)[1:-1, 1:-1]; uchi = dd > 4.0
    a = np.where(uchi, 1.0, a).astype(np.float32); core = (cv2.erode(((a > 0.97) & (dd > 2.5)).astype(np.uint8), np.ones((2, 2), np.uint8)) == 0).astype(np.uint8)
    if core.all(): return o, a
    _, lab = cv2.distanceTransformWithLabels(core, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.where(core == 0); tab = np.zeros((lab.max() + 1, 3), np.uint8); tab[lab[ys, xs]] = o[ys, xs]
    d = cv2.distanceTransform(core, cv2.DIST_L2, 5); out = np.where(((core > 0) & (d < 5) & (dd < 3.2))[..., None], tab[lab], o); return out.astype(np.uint8), np.clip((a - 0.12) / 0.88, 0, 1)
def masu(fn, rows, cols):                                               # マス目のまま切り出す（どのコマもマスの中の位置で合わせられる）
    t_ = cv2.imread(AI + fn).astype(np.float32); al = np.clip(1 - (np.minimum(t_[..., 0], t_[..., 2]) - t_[..., 1]) / 110.0, 0, 1); col = np.clip((t_ - (1 - al[..., None]) * np.array((255, 0, 255), np.float32)) / np.maximum(al[..., None], 0.3), 0, 255).astype(np.uint8); hh, ww = al.shape; out = []
    for i in range(rows * cols):
        r, c = divmod(i, cols); y0, y1, x0, x1 = [int(round(v)) for v in (r * hh / rows, (r + 1) * hh / rows, c * ww / cols, (c + 1) * ww / cols)]; a = al[y0:y1, x0:x1].copy(); a[:2] = 0; a[-2:] = 0; a[:, :2] = 0; a[:, -2:] = 0
        out.append(fuchi((col[y0:y1, x0:x1].copy(), cv2.GaussianBlur(a, (0, 0), 0.7))))
    return out
def kesu_mg(o):                                                         # 透けた羽などに残ったマゼンタや緑のにじみを、灰色へ寄せる
    b, g, r_ = [o[..., i].astype(np.int16) for i in range(3)]; m = ((g > np.maximum(b, r_) + 22) | (np.minimum(b, r_) > g + 40)).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), 0.8)[..., None]; y = o.max(-1, keepdims=True).astype(np.float32); return np.clip(o * (1 - m) + (y * 0.92 + 10) * m, 0, 255).astype(np.uint8)
