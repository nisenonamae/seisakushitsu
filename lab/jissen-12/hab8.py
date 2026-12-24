# オオソリハシシギの羽ばたき8コマ（ChatGPT・12月24日）。作り手「羽ばたきをもっと細かく」→ 前の4コマ（行って戻るだけ）をやめ、打ち下ろし4コマ＋打ち上げ4コマ（翼をたたんで上げる）にした
#   oku(im, x, y, sc, p, lv=1.0, rot=0.0, sp=None)：体のまん中を (x, y) に。p＝羽ばたきの位相（0〜1）。sp に別の色のコマ一式（wakai() など）を渡せる
#   体のまん中は、体の赤茶色の重心で合わせている（くちばしの先で合わせると、翼の先がくちばしより前に出るコマでずれる）。4・8コマめは元の絵で尾と足が切れていたので、1コマめから足している
import cv2, numpy as np, math
from dougu import dan, put
import sj14 as E
def _jushin(s):                                                    # 頭（翼にかくれない）の赤茶色の重心から、体のまん中を決める
    h = cv2.cvtColor(s[0], cv2.COLOR_BGR2HSV); m = (h[..., 0] > 3) & (h[..., 0] < 16) & (h[..., 1] > 120) & (h[..., 2] > 150) & (s[1] > 0.5); ys, xs = np.nonzero(m); k = xs < xs.min() + 60; return (float(xs[k].mean()) + 100.0, float(ys[k].mean()) + 22.0)
def _ashi(s):                                                      # マゼンタを抜いたときに緑がかった足を、灰色に戻す
    im = s[0].astype(np.int32); g = (im[..., 1] > im[..., 2] + 12) & (im[..., 1] > im[..., 0] + 12); o = s[0].copy(); lum = (im.sum(2) // 3)[g]; o[g] = np.stack([lum * 0.95 + 18, lum * 0.9 + 14, lum * 0.95 + 20], 1).clip(0, 255).astype(np.uint8); return (o, s[1])
SP = [_ashi(s) for s in dan('sj17_habataki8.png')]; assert len(SP) == 8, len(SP); AN = [_jushin(s) for s in SP]
for k in (3, 7):                                                    # 尾と足を足す
    a, b = SP[k], SP[0]; dx = int(round(AN[0][0] - AN[k][0])); dy = int(round(AN[0][1] - AN[k][1])); w0 = a[0].shape[1]; W2 = b[0].shape[1] - dx; H2 = a[0].shape[0]
    if W2 > w0:
        im = np.zeros((H2, W2, 3), np.uint8); al = np.zeros((H2, W2), np.float32); im[:, :w0] = a[0]; al[:, :w0] = a[1]
        for y in range(H2):
            yy = y + dy
            if 0 <= yy < b[0].shape[0]: im[y, w0 - 6:] = b[0][yy, w0 - 6 + dx:w0 - 6 + dx + W2 - w0 + 6]; al[y, w0 - 6:] = np.maximum(al[y, w0 - 6:], b[1][yy, w0 - 6 + dx:w0 - 6 + dx + W2 - w0 + 6]) * (yy > AN[0][1] - 40)
        SP[k] = (im, al)
def wakai(sps=None):                                                # 若鳥：赤茶をうすく
    out = []
    for s in (sps or SP):
        h = cv2.cvtColor(s[0], cv2.COLOR_BGR2HSV).astype(np.float32); h[..., 1] *= 0.5; h[..., 2] = np.clip(h[..., 2] * 1.06, 0, 255); out.append((cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2BGR), s[1]))
    return out
def oku(im, x, y, sc, p, lv=1.0, rot=0.0, sp=None):
    k = int((p % 1.0) * 8) % 8; s = (sp or SP)[k]; put(im, E.hikari(s, lv) if lv is not None else s, x, y - 9 * sc * math.sin(2 * math.pi * (p - 0.25)), sc, anchor=AN[k], rot=rot)
