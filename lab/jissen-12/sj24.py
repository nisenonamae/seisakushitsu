# sj24「ハシグロヒタキ」（4-12）— 12月24日に作り直し
#   ① 4-11 と同じ北極の岩場の絵。岩の上の小鳥：ちょこちょこ走っては止まり、体を起こして、おじぎのように体をふる（作り手「歩き方がおかしい」→ 調べた：地面や岩の上を走っては止まる鳥。立つときは体を起こし、体と尾を上下にふる）
#   ② 飛び立つのをカメラが追って空へ → 海の上を飛ぶ。大きめの地球に、カナダからの道（赤）と日数の点26個 → 地球が回って、アラスカからの道（黄）→ 2本がアフリカで出会う
#   ③ 下りると西アフリカの乾いた草原（4-13 と同じ絵・同じ場所）。岩にとまる。背中に小さな記録計 → カメラが引くと、奥を白い鳥が歩いている（4-13 の頭にぴったり続く）
#   近づいて見せる（12月24日・作り手の指示）：場面の頭で岩の上の小鳥にカメラが寄る（虫をつかまえる。yori.py の絵）→ 引いて、飛び立つ
#   前の版は 4-4 のツンドラの絵を使いまわしていた → やめた。画面に数字は出さない。要確認：道すじはおおよそ。記録計の形と大きさは絵としての形
from dougu import *
import sj14 as E, tsunagi as TS, chikyu as CK, hama as HA, ryo_b as RB, yori as YR, yoria as YA
M, T_END = narr('sj24')
HK = cv2.imread(AI + 'sj23_hokkyoku.png')[:, :-10]; HT = RB.tori('sj24_hitaki.png'); SOU = RB.art('sj24_sougen.png')
T_TOBU, T_ORI, T_K = M['カナダの'] - 0.4, M['この道'] - 0.5, M['草原の向こう'] - 0.3; IY = 664.0
# 岩の上のしぐさ：(始まり, 長さ, 種類, x0, x1)。走る＝1秒に体10こぶんほど。止まる＝体を起こして2回おじぎ
_r = np.random.RandomState(4); EV = []; _t = -6.0; _x = 1300.0
while _t < 0.15:
    k = _r.choice(['hashiru', 'tomaru', 'tomaru', 'tsutsuku']) if EV and EV[-1][2] != 'hashiru' else 'tomaru'
    if not EV: k = 'tomaru'
    if k == 'hashiru': x1 = min(max(_x + _r.choice([-1, 1]) * _r.uniform(70, 170), 1120), 1540); d = abs(x1 - _x) / 330.0 + 0.05; EV.append((_t, d, k, _x, x1)); _x = x1
    else: d = _r.uniform(0.7, 1.5) if k == 'tomaru' else 0.28; EV.append((_t, d, k, _x, _x))
    _t += d
EV.append((_t, T_TOBU - _t + 2.0, 'tomaru', _x, _x)); _MK = 1                # 4-12 の頭：1か所に止まる（ここでカメラが寄る）→ 飛び立つ
for _e in EV:
    if _e[2] == 'hashiru': _MK = 1 if _e[4] < _e[3] else -1
YH = YR.Yori('hitaki'); T_Y0, T_Y1 = 0.25, T_TOBU - 0.15; SHX = _x
def iwa_tori(im, P, s, u, tobu=True, c=0.0, oeru=False):
    sc = 0.36 * s / HA.SB; muki = 1; cur = EV[0]
    for e in EV:
        if e[0] <= u: 
            cur = e
            if e[2] == 'hashiru': muki = 1 if e[4] < e[3] else -1
        else: break
    t0, d, k, x0, x1 = cur; v = min((u - t0) / d, 1.0)
    if tobu and u > T_TOBU:                                         # 身をかがめて、はじけるように飛び立つ
        q = u - T_TOBU; X, Y = P(x1 - 700 * q - 2600 * q * q, IY - 90 - 500 * q - 900 * q * q)
        if q < 0.12: X, Y = P(x1, IY); HT.tatsu(im, X, Y, sc, 0, 1, sy=1 - 0.13 * q / 0.12, rot=7 * q / 0.12)
        elif not oeru: HT.tobu(im, X, Y, sc, u, hz=6, rot=22)
        return
    X, Y = P(x0 + (x1 - x0) * v, IY)
    if c > 0.5: YH.kaku(im, X, Y - 92 * sc * 0.95, sc * 0.95, u - T_Y0 - 0.35, u, muki=muki); return                                  # 近くの絵：身をかがめ、虫をつかまえて、背をのばす
    if k == 'hashiru': HT.tatsu(im, X, Y - 3 * sc * abs(math.sin(u * 44)), sc, 1 + int(u * 15) % 2, muki, sy=0.95, rot=-4 * muki)
    elif k == 'tsutsuku': HT.tatsu(im, X, Y, sc, 3, muki)
    else: b = math.exp(-((v * d - 0.22) / 0.07) ** 2) + math.exp(-((v * d - 0.5) / 0.07) ** 2); HT.tatsu(im, X, Y, sc, 0, muki, sy=1 + 0.012 * math.sin(u * 5), rot=10 * b * muki)
CAMH = (1240.0, 640.0, 1.9)
# 空へ：作り手・12月25日「画面が上下に引き伸ばされるのをやめて」→ 地面を引きのばすつなぎ（tsuri）をやめた。カメラが鳥を追って上を向き、空だけになる → そのまま下を向くと海
T_A1, T_A2 = T_TOBU + 1.15, T_TOBU + 2.05; SORA_Y = 181.0
def hokkyoku(t):
    c = YA.chika(t, T_Y0, T_Y1, 0.8, 0.7); k = smooth(seg(t, T_TOBU + 0.2, T_A1)); cam = YA.yoseru(CAMH, c, (SHX, IY - 50), 5.6) if c > 0 else (CAMH[0], CAMH[1] + (SORA_Y - CAMH[1]) * k, CAMH[2] + (2.6 - CAMH[2]) * k)
    im, P, s = HA.view(*cam, HK); iwa_tori(im, P, s, t, c=c, oeru=True)
    if t > T_TOBU + 0.12: e = smooth(seg(t, T_TOBU + 0.12, T_A1)); X, Y = P(SHX, IY - 60); sc0 = 0.36 * s / HA.SB; tobu_s(im, t, X + (620 - X) * e, Y + (520 - Y) * e, sc0 + (0.72 - sc0) * e, rot=20 * (1 - e))   # 飛び立つ鳥をカメラが追う
    return im
def shita(t, k):                                                   # 空だけの画面から、カメラが下を向く：海が下から見えてくる（k 0→1）。空の色は前の絵から海の上の空へ
    dy = 440 * (1 - smooth(k)); im = cv2.warpAffine(sora(t, False), np.float32([[1, 0, 0], [0, 1, dy]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return im
G1 = [(-72, 68), (-52, 62), (-30, 58), (-6, 54), (0, 46), (2, 38), (0, 26), (-8, 15)]; G2 = [(-150, 65), (-178, 66), (150, 62), (110, 58), (75, 48), (50, 30), (40, 8)]; GC = (1450, 470); GR = 270
def tobu_s(im, t, x=None, y=None, sc=0.72, rot=0.0): HT.tobu(im, (620 if x is None else x) + 14 * math.sin(t * 0.8), (520 if y is None else y) + 12 * math.sin(t * 1.1), sc, t, hz=5.0, rot=rot); return im   # 羽ばたきは1秒5回（作り手・12月25日「動きがぶれぶれしてる」：1秒11回だと、1コマごとに翼の形が飛んでいた）
def sora(t, tori=True):
    im, lv, col = E.umi(t, float(np.interp(t, [0, T_ORI - 6, T_ORI], [0.04, 0.10, 0.20]))); return im if not tori else tobu_s(im, t)
def chikyu(im, t):
    a = smooth(seg(t, T_TOBU + 1.5, T_TOBU + 1.9)) * (1 - smooth(seg(t, T_ORI - 0.1, T_ORI + 0.25)))
    if a <= 0.02: return im
    lo0 = float(np.interp(t, [0, M['同じ種'], M['シベリア'] + 1.0, M['同じ鳥が'], M['同じ鳥が'] + 1.6], [-25, -25, 75, 75, 22])); la0 = float(np.interp(t, [0, M['同じ種'], M['シベリア'] + 1.0, M['同じ鳥が'], M['同じ鳥が'] + 1.6], [42, 42, 46, 46, 22]))
    G = CK.make(lo0, la0, GR); lay = im.copy(); CK.oku(lay, G, GC[0], GC[1], [], 0)
    g1 = float(np.interp(t, [M['あいだ'], M['イギリス'], M['ヨーロッパを'], M['地中海'], M['サハラ'], M['西アフリカ']], [0, 0.45, 0.58, 0.7, 0.83, 1.0])); g2 = smooth(seg(t, M['そちらは'], M['東アフリカ'] + 0.8))
    CK.michi(lay, G, GC[0], GC[1], G1, g1, lo0, la0, w=8); CK.michi(lay, G, GC[0], GC[1], G2, g2, lo0, la0, iro=(60, 196, 252), w=8)
    hi = smooth(seg(t, M['あいだ'] - 0.3, M['あいだ'])) * (1 - smooth(seg(t, M['同じ種'] - 0.4, M['同じ種'])))
    if hi > 0.5: CK.hi(lay, GC[0], GC[1] + GR + 44, 560, 26, (g1 * 26 + 0.5) / 26)                                     # 26日ぶんの点
    return TS.pon(im, lay, (GC[0] - GR - 14, GC[1] - GR - 14, GC[0] + GR + 14, GC[1] + GR + 70), a)
CAMS = [(T_ORI, (960.0, 245.0, 2.2)), (T_ORI + 0.7, (960.0, 245.0, 2.2)), (T_ORI + 1.9, (960.0, 540.0, 1.0)), (M['記録計'] + 0.2, (900.0, 800.0, 2.7)), (T_K + 0.2, (900.0, 800.0, 2.7)), (T_K + 2.0, (960.0, 540.0, 1.0)), (T_END, (960.0, 540.0, 1.0))]
def key(t, ks):
    for (t0, a), (t1, b) in zip(ks, ks[1:]):
        if t <= t1: u = smooth(seg(t, t0, t1)); return tuple(p + (q - p) * u for p, q in zip(a, b))
    return ks[-1][1]
def sougen(t, tori=True):
    cx, cy, z = key(t, CAMS); im, P, z = RB.cam(SOU, cx, cy, z)
    if t >= T_K - 0.5: RB.aruku(im, *P(1500 - 40 * (t - T_K), 760.0), 0.42 * z, 40 * (t - T_END) + 4000.0)              # 奥を歩く白い鳥（4-13 の頭と同じ場所・同じ速さ）
    if not tori: return im
    X, Y = P(900, 905); sc = 0.75 * z; v = (t - T_ORI - 0.7) / 1.3
    if v < 1: e = smooth(v); tobu_s(im, t, 620 + (X - 30 * sc - 620) * e, 520 + (Y - 120 * sc * (1 - v) - 520) * e ** 1.3, 0.72 + (sc - 0.72) * e, rot=-8 * math.sin(math.pi * v)); return im   # 空を飛んでいた鳥が、そのまま岩へ降りる
    b = math.exp(-((t - T_ORI - 2.5) / 0.07) ** 2) + math.exp(-((t - T_ORI - 2.8) / 0.07) ** 2); HT.tatsu(im, X, Y, sc, 0, -1, sy=1 + 0.012 * math.sin((t - T_END) * 5), rot=-9 * b)
    kx, ky = X - 52 * sc, Y - 196 * sc; cv2.line(im, (int(kx), int(ky)), (int(kx - 34 * sc), int(ky - 30 * sc)), (40, 40, 44), max(int(2.2 * sc), 1), cv2.LINE_AA)   # 背中の記録計（小さな箱と細い線）
    cv2.ellipse(im, (int(kx), int(ky)), (max(int(17 * sc), 2), max(int(10 * sc), 1)), 28, 0, 360, (46, 44, 50), -1, cv2.LINE_AA); cv2.ellipse(im, (int(kx), int(ky)), (max(int(13 * sc), 1), max(int(6.5 * sc), 1)), 28, 0, 360, (206, 208, 214), -1, cv2.LINE_AA); return im
_HS = None
def frame(t):
    global _HS
    if t < T_A1: return hokkyoku(t)
    if t < T_A2:
        if _HS is None: _HS = HA.view(CAMH[0], SORA_Y, 2.6, HK)[0]
        k = seg(t, T_A1, T_A2); c = smooth(seg(k, 0.0, 0.5)); return tobu_s(cv2.addWeighted(_HS, 1 - c, shita(t, k), c, 0), t)
    if t < T_ORI: return chikyu(sora(t), t)
    if t < T_ORI + 0.7:                                                                                          # 下りる：カメラが上を向いて海が下へ出ていく → 空だけ → 草原の空へ
        k = seg(t, T_ORI, T_ORI + 0.7); c = smooth(seg(k, 0.45, 1.0)); return chikyu(tobu_s(cv2.addWeighted(shita(t, 1 - k), 1 - c, sougen(T_ORI + 0.7, False), c, 0), t), t)
    return sougen(t)
if __name__ == '__main__': run(frame, T_END, 'sj24')
