# sj20「コオバシギ（着いても食べられない）」（4-8）
# 南アメリカからは…乗りかえましょう → 地図：南アメリカの北の岸から、北アメリカの東の浜へ線／この鳥が…浜に降りるとき → 朝の浜に、やせた鳥が降りる
# さっきの鳥と同じ手…胃も腸も縮めてきた → 体の図（脂肪はほとんどなく、内臓が小さい）／だから…元の大きさに戻す → 内臓がゆっくりふくらむ
# 要確認：道すじはおおよそ（本当はもっと南から来る）。体の図は説明のための形
from dougu import *
from kooba import *
M, T_END = narr('sj20')
HAMA = bg('sj21_hama_asa.png'); R = C.michi([(-56, 5), (-62, 18), (-70, 30), BAY]); LAND = (1300.0, 900.0)
T_HAMA, T_ZU = M['この鳥が'] - 0.3, M['さっきの'] - 0.2
def chizu(t): g = smooth(seg(t, 0.4, T_HAMA - 0.1)); cx, cy = ou(R, g); im, P = C.view(cx, cy, 1.0); sen(im, P, R, g); return im
def hama(t):
    im = HAMA.copy(); u = seg(t, T_HAMA + 0.3, T_HAMA + 2.2)
    if u < 1: e = 1 - (1 - u) ** 2; tobu(im, 2000 + (LAND[0] - 60 - 2000) * e, 200 + (LAND[1] - 200 - 200) * e ** 1.2 - 40 * math.sin(math.pi * u) * u, 0.8, t, hz=8 - 2 * u, rot=18 * smooth(seg(u, 0.55, 1)))
    else: w = t - T_HAMA - 2.2; sq = 1 - 0.2 * math.exp(-w * 8) * math.cos(w * 20); put(im, YASE, LAND[0], LAND[1], 0.8, anchor=FT[0], sy=sq, sx=2 - sq)
    return im
def zu(t): return K.zu(0.12, 0.45 + 0.55 * smooth(seg(t, M['だから'] + 0.3, M['作り直す'] + 0.5)), cy=540 + 6 * math.sin(t * 1.4))
def frame(t):
    if t < T_HAMA + 0.35: return toke(chizu(t), hama(t), smooth(seg(t, T_HAMA, T_HAMA + 0.35)))
    return toke(hama(t), zu(t), smooth(seg(t, T_ZU, T_ZU + 0.4)))
if __name__ == '__main__': run(frame, T_END, 'sj20')
