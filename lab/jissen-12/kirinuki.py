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

def masu_murasaki(name, r, c, iro=0.0):
    """紫の羽の絵（ツバメ）用。紫は地のマゼンタと色が近く、ふつうの抜き方だと緑に転ぶので、混ざった色を計算せず、ふちだけ「いちばん近い内がわの色」で塗る。iro：色のくすませ方（0〜1）"""
    im = cv2.imread(AI + name); H_, W_ = im.shape[0] // r, im.shape[1] // c; out = []
    for i in range(r * c):
        y, x = divmod(i, c); q = im[y * H_:(y + 1) * H_, x * W_:(x + 1) * W_].copy(); f = q.astype(np.float32); d = np.minimum(f[..., 0], f[..., 2]) - f[..., 1]
        a = np.clip((190 - d) / 80, 0, 1); a[:2] = a[-2:] = 0; a[:, :2] = a[:, -2:] = 0; n, lb, st, _ = cv2.connectedComponentsWithStats((a > 0.05).astype(np.uint8)); a[(st[:, 4] < 40)[lb]] = 0
        inn = cv2.erode((d < 105).astype(np.uint8), np.ones((3, 3), np.uint8)); _, lb = cv2.distanceTransformWithLabels(1 - inn, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); tb = np.zeros((lb.max() + 1, 3), np.uint8); tb[lb[inn > 0]] = q[inn > 0]; o = np.where((inn > 0)[..., None], q, tb[lb])
        if iro: g = o.astype(np.float32); m = g.mean(2, keepdims=True); pu = (g[..., 0] > g[..., 2] - 25)[..., None]; o = np.where(pu, g + (m - g) * iro, g).astype(np.uint8)
        out.append((o, cv2.GaussianBlur(a.astype(np.float32), (0, 0), 0.5)))
    return out
