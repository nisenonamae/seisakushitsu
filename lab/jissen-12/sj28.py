# sj28「道が2つ」（4-16）
# そのドイツで…子を育てたコウノトリは秋、また南へ → 屋根の巣から飛び立つ／西へ飛ぶ群れと東へ飛ぶ群れ → 地図：ドイツに境目の線。西へ出る線と東へ出る線
# 西の群れはスペインの海峡へ／東の群れはトルコの海峡…アフリカ大陸を縦に南の端まで → 東の線がのびる（画面が追う）
# 200年前、アフリカのやりを持ち帰った鳥 → 2-6 のはく製の写真を一瞬／東の群れについて行きましょう → 地図（東の線の先）
# 要確認：境目の場所・道すじはおおよそ
from dougu import *
import sj09b as S9B
M, T_END = narr('sj28')
KOU = Tori('sj25_kou.png'); YANE = bg('sj27_yane.png'); NEST = (648.0, 640.0)
C = Chizu(-20.0, 55.0, -36.0, 60.0, 26.0); DE = (10.5, 51.0)
RW = C.michi([DE, (4, 46), (-2, 41), (-5.6, 36), (-8, 25), (-10, 14)]); RE = C.michi([DE, (20, 46), (29, 41), (35, 34), (32, 25), (33, 10), (32, -8), (29, -22), (26, -30)])
T_MAP, T_HAKU, T_MATA = M['ここで'] - 0.2, M['200年前'] - 0.2, M['やりや矢'] + 1.5
def yane(t): im = YANE.copy(); KOU.tatsu_tobu(im, t, M['秋、'] + 0.2, (NEST[0], NEST[1]), 0.62, muki=1, v=0.7); return im
def chizu(t):
    gw = smooth(seg(t, M['西へ飛ぶ'], M['西の群れは'] + 1.2)); ge = smooth(seg(t, M['東へ飛ぶ'], M['アフリカ大陸'] + 1.6)); cx, cy = ou(RE, ge, C.XY(8, 46), smooth(seg(t, M['東の群れは'], M['東の群れは'] + 1.0))); im, P = C.view(cx, cy, 1.0)
    a = smooth(seg(t, M['同じ種'], M['同じ種'] + 0.5))
    if a > 0: p0, p1 = P(C.XY(11.5, 55)), P(C.XY(9.5, 46)); lay = im.copy(); cv2.line(lay, p0, p1, (255, 255, 255), 6, cv2.LINE_AA); im = cv2.addWeighted(im, 1 - 0.8 * a, lay, 0.8 * a, 0)   # 境目
    sen(im, P, RW, gw, w=8); sen(im, P, RE, ge, w=8); x, y = P(C.XY(*DE)); SH.ten(im, x, y, 13); return im
def haku(t): return S9B.frame(S9B.T_END - 0.1)
def frame(t):
    if t < T_MAP + 0.35: return toke(yane(t), chizu(t), smooth(seg(t, T_MAP, T_MAP + 0.35)))
    if t < T_HAKU + 0.3: return toke(chizu(t), haku(t), smooth(seg(t, T_HAKU, T_HAKU + 0.3)))
    return toke(haku(t), chizu(t), smooth(seg(t, T_MATA, T_MATA + 0.35)))
if __name__ == '__main__': run(frame, T_END, 'sj28')
