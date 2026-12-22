# sj19「ズグロアメリカムシクイ」（4-7。渡り2）
# 同じ秋、同じアラスカ…低い林にも → 秋の林の枝。小鳥が飛んできて止まる／12グラム。1円玉12枚ぶん → 小鳥の横に1円玉が12枚つみ上がる
# 北アメリカ大陸を西から東へ → 地図：アラスカ → 東海岸（18日ぶん昼夜）／体重を2倍に → 枝の小鳥がまん丸に太る
# そして海へ飛び出す…2日半 → 地図：東海岸 → 南アメリカの北の岸。海の上を昼夜2回半／1年で2万キロ → 行きの線が光る
# 要確認：1円玉の絵は 3-1 の物。道すじはおおよそ
from dougu import *
M, T_END = narr('sj19')
SP = dan('sj19_mushikui.png'); assert len(SP) == 8, len(SP); TOMARU, FUTO, TOBU = SP[:3], SP[3], SP[4:]; FT = [TR.ashi(x) for x in SP[:4]]; HB = [TR.hashi(x) for x in TOBU]; HORD = [0, 1, 2, 3, 2, 1]
HY = bg('sj19_hayashi.png'); EDA = (980.0, 800.0); SC = 0.8
_e = cv2.imread(AI + 'sj10_1en.png'); _g = ((_e[..., 1] > 170) & (_e[..., 2] < 110) & (_e[..., 0] < 110)).astype(np.uint8); _a = cv2.GaussianBlur(cv2.erode(1 - _g, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.0)
_ys, _xs = np.where(_a > 0.3); EN = (_e[_ys.min():_ys.max(), _xs.min():_xs.max()], _a[_ys.min():_ys.max(), _xs.min():_xs.max()])
C = Chizu(-172.0, -30.0, -12.0, 74.0, 17.0)
R1 = C.michi([(-150, 64), (-125, 58), (-100, 52), (-80, 47), (-66, 44.5)]); R2 = C.michi([(-66, 44.5), (-62, 32), (-60, 20), (-60, 10)])
T_M1, T_FUTO, T_M2 = M['北アメリカ'] - 0.9, M['そこで'] - 0.2, M['そして海'] - 0.2
def eda(t, futo=0.0):
    im = HY.copy(); u = seg(t, 0.2, M['ツンドラ'] + 0.6)
    if futo <= 0 and u < 1:                                           # 飛んできて、枝に止まる
        e = 1 - (1 - u) ** 2; p = (t * 11) % 1.0; k = HORD[int(p * 6)]; put(im, TOBU[k], 2100 + (EDA[0] - 150 - 2100) * e, 300 + (EDA[1] - 200 - 300) * e - 60 * math.sin(math.pi * u), SC, anchor=HB[k]); return im
    w = t - (M['ツンドラ'] + 0.6); k = 0 if w < 1.2 else (1 if w < 2.6 else (2 if w < 3.6 else (int(w * 0.8) % 3)))
    if futo > 0:
        sp = FUTO if futo > 0.5 else TOMARU[0]; f = futo * 2 if futo <= 0.5 else 1; put(im, sp, EDA[0], EDA[1], SC, anchor=FT[3] if futo > 0.5 else FT[0], sx=1 + (0.22 * f if futo <= 0.5 else 0.04 * math.sin(t * 5)), sy=1 + (0.16 * f if futo <= 0.5 else 0))
    else: put(im, TOMARU[k], EDA[0], EDA[1], SC, anchor=FT[k], sy=1 + 0.015 * math.sin(t * 6), rot=1.5 * math.sin(t * 2.2))
    n = int(12 * seg(t, M['1円玉'] - 0.2, M['1円玉'] + 1.3) + 0.999) if t > M['1円玉'] - 0.2 and futo <= 0 else 0   # 1円玉が12枚つみ上がる
    for i in range(n):
        a = seg(t, M['1円玉'] - 0.2 + 0.125 * i, M['1円玉'] - 0.2 + 0.125 * i + 0.18); cw = 150; ch = 30; x = 1330; y = EDA[1] + 20 - i * 17 - 40 * (1 - a)
        c2 = cv2.resize(EN[0], (cw, ch), interpolation=cv2.INTER_AREA); a2 = cv2.resize(EN[1], (cw, ch), interpolation=cv2.INTER_AREA)[..., None] * a
        cv2.ellipse(im, (x + cw // 2, int(y + ch / 2 + 9)), (cw // 2, ch // 2), 0, 0, 180, (150, 150, 156), -1, cv2.LINE_AA)
        reg = im[int(y):int(y) + ch, x:x + cw].astype(np.float32); im[int(y):int(y) + ch, x:x + cw] = (reg * (1 - a2) + c2 * a2).astype(np.uint8)
    return im
def map1(t):
    g = smooth(seg(t, T_M1 + 0.3, T_FUTO - 0.2)); cx, cy = ou(R1, g); im, P = C.view(cx, cy, 1.0, night=chuuya(g, 6) * 0.9 if 0 < g < 1 else 0); sen(im, P, R1, g, hamon_u=seg(t, T_FUTO - 0.2, T_FUTO + 0.3) if g >= 1 else None); return im
def map2(t):
    g = smooth(seg(t, T_M2 + 0.5, M['南アメリカ'] + 0.8)); cx, cy = ou(R2, g); z = 1.0 - 0.45 * smooth(seg(t, M['行きと'], M['行きと'] + 1.0)); im, P = C.view(cx, cy - 200 * (1 - z) * 2, z, night=chuuya(g, 2.5) if 0 < g < 1 else 0)
    sen(im, P, R1, 1.0, w=7, dot=False); sen(im, P, R2, g, hamon_u=seg(t, M['南アメリカ'] + 0.8, M['行きと']) if g >= 1 else None); return im
def frame(t):
    if t < T_M1 + 0.35: return toke(eda(t), map1(t), smooth(seg(t, T_M1, T_M1 + 0.35)))
    if t < T_FUTO + 0.35: return toke(map1(t), eda(t, 0.01), smooth(seg(t, T_FUTO, T_FUTO + 0.35)))
    if t < T_M2 + 0.35: return toke(eda(t, max(seg(t, T_FUTO + 0.5, M['2倍'] + 0.4), 0.01)), map2(t), smooth(seg(t, T_M2, T_M2 + 0.35)))
    return map2(t)
if __name__ == '__main__': run(frame, T_END, 'sj19')
