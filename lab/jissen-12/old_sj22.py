# sj22「浜がこわれかけた」（4-10）
# カブトガニが漁で大量にとられ卵が減った → 色のあせた浜。鳥はまばらで、やせている／体重が足りないまま北へ発つ → やせたまま飛び立つ
# 1980年代の6万7千羽から2006年には1万7千羽 → 鳥の印の列が 67 → 17 に減る（1つ＝千羽）／この湾には…5割から8割が立ち寄ります → 地図：何本もの線が1つの湾に集まる
# いまは…管理されています → 色の戻った浜と群れ
# 要確認：線の束は絵としての形
from dougu import *
from kooba import *
M, T_END = narr('sj22')
HAMA = bg('sj21_hama_asa.png'); AKASE = cv2.addWeighted(HAMA, 0.45, cv2.cvtColor(cv2.cvtColor(HAMA, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR), 0.55, 0)
T_KAZU, T_WAN, T_IMA = M['南アメリカ'] - 0.2, M['この湾'] - 0.2, M['いまは'] - 0.2
RS = [C.michi([p0, p1, BAY], n=120) for p0, p1 in (((-56, 5), (-64, 22)), ((-40, -5), (-58, 20)), ((-64, -8), (-70, 18)), ((-80, 8), (-78, 25)), ((-50, 0), (-66, 30)), ((-70, 10), (-74, 26)))]
RN = C.michi([BAY, (-80, 52), (-88, 66)], n=120); _mk = cv2.resize(TOBU[2][0], None, fx=0.26, fy=0.26, interpolation=cv2.INTER_AREA), cv2.resize(TOBU[2][1], None, fx=0.26, fy=0.26, interpolation=cv2.INTER_AREA)
def hama0(t): im = AKASE.copy(); mure(im, t, n=6, futo=0.0, tatsu=M['体重が'] + 1.2); return im
def kazu(t):
    im = np.full((H, W, 3), (74, 52, 44), np.uint8); n = int(round(67 - 50 * smooth(seg(t, M['2006年'] - 0.4, M['1万7千羽'] + 0.4))))
    for i in range(67):
        x, y = 330 + (i % 12) * 108, 250 + (i // 12) * 105; a = 1.0 if i < n else 0.13; lay = im.copy(); put(lay, _mk, x, y, 1.0); im = cv2.addWeighted(im, 1 - a, lay, a, 0) if a < 1 else lay
    return im
def wan(t):
    cx, cy = C.XY(-70, 30); im, P = C.view(cx, cy, 0.95)
    for i, r in enumerate(RS): sen(im, P, r, smooth(seg(t, T_WAN + 0.2 + 0.12 * i, M['5割'] + 0.6 + 0.12 * i)), w=6, dot=False)
    sen(im, P, RN, smooth(seg(t, M['5割'] + 0.6, M['1つの浜'] + 0.5)), w=6, dot=False); x, y = P(C.XY(*BAY)); SH.hamon(im, x, y, seg(t, M['1つの浜'], T_IMA)); SH.ten(im, x, y, 15); return im
def ima(t): im = HAMA.copy(); mure(im, t, futo=0.5); return im
def frame(t):
    if t < T_KAZU + 0.35: return toke(hama0(t), kazu(t), smooth(seg(t, T_KAZU, T_KAZU + 0.35)))
    if t < T_WAN + 0.35: return toke(kazu(t), wan(t), smooth(seg(t, T_WAN, T_WAN + 0.35)))
    return toke(wan(t), ima(t), smooth(seg(t, T_IMA, T_IMA + 0.4)))
if __name__ == '__main__': run(frame, T_END, 'sj22')
