# sj17「体を作り変える」（4-5）
# 来た道を戻りません／アラスカから太平洋のまん中をまっすぐ南へ → 地図：アラスカ → ニュージーランドの1本の線。10日ぶん昼と夜がめぐる
# 自分の体を作り変えます → 体の図。脂肪（黄色）が広がる／人でいえば… → 下に棒（6つに区切った棒の半分強が黄色）
# 胃も腸も肝臓も小さく縮めて → 内臓がしぼむ／荷物を減らして燃料を積む → 脂肪が光る／「内臓は飛ばない」→ 図のまま（題名の文字は出していない）
# 要確認：体の図は説明のための形（本物の配置ではない）。道すじはおおよそ
from dougu import *
import karada as K
M, T_END = narr('sj17')
C = Chizu(100.0, 240.0, -52.0, 72.0, 16.0)
UP = C.michi([(174, -37), (160, 0), (135, 30), (122.5, 37.5), (150, 52), (180, 59), (196, 61)]); DN = C.michi([(196, 61), (192, 40), (188, 15), (183, -10), (176, -37)])
T_ZU = M['それを'] - 0.2
def chizu(t):
    g = smooth(seg(t, M['アラスカから'] - 0.1, M['途中で'] + 2.2)); u = seg(t, M['アラスカから'], T_ZU); g0 = smooth(seg(t, 0.2, M['来た道']))
    cx, cy = ou(DN, g, ou(UP, g0), smooth(seg(t, M['アラスカから'] - 0.4, M['アラスカから'] + 0.5)))
    im, P = C.view(cx, cy, 0.95, night=chuuya(u, 5) if 0 < u < 1 else 0)
    a = 1 - 0.65 * seg(t, M['来た道'] + 0.5, M['来た道'] + 1.3); lay = im.copy(); sen(lay, P, UP, g0, w=7, dot=g <= 0); im = cv2.addWeighted(im, 1 - a, lay, a, 0)   # 来た道（うすくなる）
    if g > 0: sen(im, P, DN, g, hamon_u=seg(t, M['途中で'] + 2.2, M['途中で'] + 3.2) if g >= 1 else None)
    return im
def zu(t):
    fat = 0.15 + 0.85 * smooth(seg(t, M['まず体'] - 0.2, M['まず体'] + 1.6)); nai = 1 - 0.55 * smooth(seg(t, M['さらに'] + 0.2, M['縮めて'] + 0.6))
    hk = 0.5 + 0.5 * math.sin(t * 6) if M['燃料'] - 0.2 < t < M['研究者'] else 0
    im = K.zu(fat, nai, hikaru=hk, cy=520 + 6 * math.sin(t * 1.4)); return K.bou(im, smooth(seg(t, M['人でいえば'], M['人でいえば'] + 0.4)) * (1 - seg(t, M['さらに'] - 0.3, M['さらに'])), 0.55 * smooth(seg(t, M['人でいえば'] + 0.3, M['33キロ'] + 0.3)))
def frame(t): return toke(chizu(t), zu(t), smooth(seg(t, T_ZU, T_ZU + 0.4)))
if __name__ == '__main__': run(frame, T_END, 'sj17')
