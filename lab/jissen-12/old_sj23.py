# sj23「北極へ」（4-11）
# 太ったコオバシギは北極のカナダへ → 浜から群れが飛び立つ → 地図：湾から北へ／雪がとけている夏はほんのわずか…卵を温める → ツンドラの巣と親鳥
# その北極の岩場でスズメほどの小鳥が… → ツンドラのまま（次の鳥の絵はまだない）
# 要確認：ツンドラの絵はアラスカの場面と同じ物
from dougu import *
from kooba import *
M, T_END = narr('sj23')
HAMA, TD = bg('sj21_hama_asa.png'), bg('sj16_tundra.png'); RN = C.michi([BAY, (-80, 50), (-86, 62), (-90, 70)])
T_MAP, T_TD = M['北極のカナダ'] - 0.2, M['雪が'] - 0.2
def hama(t): im = HAMA.copy(); mure(im, t, futo=1.0, tatsu=0.3); return im
def chizu(t): g = smooth(seg(t, T_MAP + 0.2, T_TD - 0.1)); cx, cy = ou(RN, g); im, P = C.view(cx, cy, 1.0); sen(im, P, RN, g); return im
def tundra(t):
    im = TD.copy(); u = t - T_TD; sit = u > 1.0
    put(im, TATSU if not sit else TSUIBAMU if int(u * 1.2) % 3 == 0 else TATSU, 690 + (150 if not sit else 20), 830 + (60 if not sit else 6), 0.95, anchor=FT[1], sy=1 + 0.012 * math.sin(t * 5)); return im
def frame(t):
    if t < T_MAP + 0.35: return toke(hama(t), chizu(t), smooth(seg(t, T_MAP, T_MAP + 0.35)))
    return toke(chizu(t), tundra(t), smooth(seg(t, T_TD, T_TD + 0.4)))
if __name__ == '__main__': run(frame, T_END, 'sj23')
