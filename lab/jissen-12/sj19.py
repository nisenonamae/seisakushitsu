# sj19「ズグロアメリカムシクイ」（4-7）— 12月24日に作り直し（下絵の一覧を作り手が見て「この流れで」）
#   ① 4-6 の空からカメラが下りる → 同じアラスカの岸の絵（sj18_alaska.png）の右、低い林の枝に小鳥。1円玉12枚がその場に出る
#   ② 枝から飛び立つ鳥にカメラがついていく → 夜の森の上を東へ（手前の森は速く、遠くはゆっくり流れる）。小さな地球に大陸横断の道すじ・日数の点18個
#   ③ 本物のカメラのように下りる → 東海岸のやぶ（朝）。食べて体が丸く太る ④ 飛び立つ → 海の上を2日半 → 下りる → 南アメリカの岸（朝）。次の 4-8 へ続く
#   作り手の指摘（12月24日・前の版）と直し方：
#     7秒「右足が浮いてる」→ 足の先（絵のいちばん下）を、枝の上の線にぴったり置く（枝の上の線は絵から測った）
#     11秒「動きが周期的で人工」→ 見上げる・つつく・ちょんと動く・向きを変えるを、ばらばらの間で（決まった周期をやめた）
#     17秒「点滅することで飽きなくするんじゃなく」→ 昼夜の点滅をやめた。夜の森の上を飛ぶ1つの長い場面にして、日数は点で数える
#     19秒「場面を使い回してる」→ 太る場所は新しい絵（東海岸のやぶ）。どの場所も別の絵
#     23秒「移動が全部手抜き」→ 地図の上の移動をやめ、鳥が飛んでいる所を映す。道すじは隅の小さな地球
#   要確認：1円玉は見やすいよう実際より大きい。秋のこの鳥は主に虫を食べ、実も食べる（実を食べる絵にした）。道すじはおおよそ。小鳥の羽ばたきは実際はもっと速い
from dougu import *
import sj14 as E, sj18 as S18, tsunagi as TS, chikyu as CK, tori as TR, yori as YR, yoria as YA, furi as FR
M, T_END = narr('sj19'); view, key = S18.view, S18.key
MK = dan('sj19_mushikui.png'); assert len(MK) == 8, len(MK); FT = [TR.ashi(x) for x in MK[:4]]
def _mid(s): ys, xs = np.nonzero(s[1] > 0.5); return (float(xs.min() + xs.max()) / 2, float(np.median(ys)))
FM = [(66 + 82.0, 211 + 28.0), (66 + 82.0, 155 + 28.0), (80 + 82.0, 60 + 28.0), (67 + 82.0, 46 + 28.0)]; _rs = np.random.RandomState(11)   # 飛ぶコマを置く基準は「目」から一定の所（12月25日・メモ「飛び方が変」：前は絵のまん中で置いていて、翼の形が変わるたびに体が上下に飛んでいた）
AL, YB, MN, NM = S18.AL, cv2.imread(AI + 'sj19_yabu.png')[:, :-10], cv2.imread(AI + 'sj19_minami.png')[:, :-10], cv2.imread(AI + 'sj19_yoru_mori.png')[:, :-10]   # 取り込みのとき右の端に白い線が入るので、端を落とす
T_T1, T_O1, T_T2, T_O2 = M['北アメリカ'] - 0.3, M['そこで'] - 0.75, M['そして海'] - 0.1, M['南アメリカ'] + 0.55; TS_ = 0.75
def yotei(t0, t1, seed):                                          # ばらばらの間のしぐさ：(始まり, 長さ, 種類)
    r = np.random.RandomState(seed); out = []; t = t0 + r.uniform(0.3, 0.9)
    while t < t1 - 0.4:
        k = r.choice(['miru', 'tsutsuku', 'hop', 'hop', 'muki', 'miru']); d = {'miru': r.uniform(0.3, 0.7), 'tsutsuku': 0.22, 'hop': 0.16, 'muki': 0.1}[k]; out.append((t, d, k, r.uniform(-1, 1))); t += d + r.uniform(0.35, 1.7)
    return out
def tomaru(im, P, s, t, x0, eda, sc, ev, muki0=1, futo=0.0, saigo=None):   # saigo：この時刻から先は、飛んでいく向き（右）を向いている       # 枝にとまる鳥。eda(x)＝枝の上の線。足の先を枝の線にぴったり置く
    x, muki, k, dy, rot = x0, muki0, 0, 0.0, 0.0
    for (t0, d, kind, a) in ev:
        if t < t0: break
        u = min((t - t0) / d, 1.0)
        if kind == 'hop': x += 13 * a * (u * u * (3 - 2 * u)) if abs(a) > 0.3 else 0; dy = -7 * math.sin(math.pi * u) if u < 1 and abs(a) > 0.3 else dy
        elif kind == 'muki': muki = -muki if u >= 0.5 else muki
        elif u < 1: k = 1 if kind == 'miru' else 2
    if futo > 0.75: k = 3
    if saigo is not None and t >= saigo: muki = -1
    sp = MK[k]; an = FT[k]; fx = 1 + 0.2 * min(futo / 0.75, 1.0) if k != 3 else 1.0; fy = 1 + 0.1 * min(futo / 0.75, 1.0) if k != 3 else 1.0
    if muki < 0: sp = flip(sp); an = (sp[0].shape[1] - an[0], an[1])
    X, Y = P(x, eda(x) + dy); put(im, sp, X, Y + 2, sc * s, anchor=an, sx=fx, sy=fy * (1 + 0.012 * math.sin(t * 4.3 + 1)))
    return x
def tobu(im, X, Y, sc, t, muki=-1, iro=None, rot=0.0):             # 小鳥の飛び方：ぱたぱたと羽ばたいては、翼をたたんで少し沈む（長さはばらばら）
    k = [0, 1, 2, 3, 2, 1][int(round(t * 30)) % 6]; dy = (-7 * math.sin(2 * math.pi * (t * 5.0 - 0.3)) + 9 * math.sin(t * 2.3) + 5 * math.sin(t * 3.7 + 1)) * sc   # 羽ばたきつづける（翼を広げたまま止まるコマをやめた）。打ちおろしで少し上がり、全体はゆるく波うつ
    sp = MK[4 + k]; an = FM[k]
    if iro is not None: sp = (np.clip(sp[0].astype(np.float32) * np.array(iro, np.float32), 0, 255).astype(np.uint8), sp[1])
    if muki < 0: sp = flip(sp); an = (sp[0].shape[1] - an[0], an[1])
    put(im, sp, X, Y + dy, sc, anchor=an, rot=rot)
def wataru(im, t, t0, p0, p1, s0, s1, iro=None, ashi=None):        # とまり木と空のあいだ（飛び立つ）。地面の絵と空の絵の入れかわりの上に描く。はじめの 0.1 秒はかがみ、けって速く出る（飛び立ちの決まり）
    if t < t0 + 0.1 and ashi is not None: sp = flip(MK[0]); put(im, sp, ashi[0], ashi[1] + 2, s0, anchor=(sp[0].shape[1] - FT[0][0], FT[0][1]), sy=1 - 0.14 * math.sin(math.pi * (t - t0) / 0.2)); return im
    u = seg(t, t0 + 0.1, t0 + TS_ + 0.35); e = 1 - (1 - u) ** 2.3; tobu(im, p0[0] + (p1[0] - p0[0]) * e, p0[1] + (p1[1] - p0[1]) * (1 - (1 - u) ** 2 if p1[1] < p0[1] else u * u), s0 + (s1 - s0) * e, t, iro=iro, rot=-10 * math.sin(math.pi * u)); return im
# ---- ① アラスカの低い林の枝 ----
def eda1(x): return float(np.interp(x, [1000, 1100, 1200, 1300, 1400, 1500], [849, 863, 857, 861, 870, 858]))
CAM1 = [(0.0, (1300.0, 640.0, 1.12)), (M['ツンドラ'] + 0.2, (1330.0, 690.0, 1.22)), (M['ズグロ'] - 0.2, (1290.0, 792.0, 4.0)), (M['海鳥'] + 0.4, (1290.0, 792.0, 4.0)), (M['北の森'] + 1.6, (1400.0, 720.0, 2.0)), (T_T1 + 0.45, (1400.0, 720.0, 2.0))]   # 飛び立つ前は、鳥を画面の左寄りに置く（飛んでいく右がわを空ける。前は鳥が右向きのまま左へ下がって見えた）
EV1 = yotei(2.2, T_T1 - 0.5, 5); BX1, SC1 = 1238.0, 0.17
_e = cv2.imread(AI + 'sj10_1en.png'); _g = ((_e[..., 1] > 170) & (_e[..., 2] < 110) & (_e[..., 0] < 110)).astype(np.uint8); _a = cv2.GaussianBlur(cv2.erode(1 - _g, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.0)   # 1円玉（3-1 の絵。緑の地を抜く）
_cw = 150; _ch = int(_cw * 0.3); COIN = (cv2.resize(_e, (_cw, _ch), interpolation=cv2.INTER_AREA), cv2.resize(_a, (_cw, _ch), interpolation=cv2.INTER_AREA))                                       # 斜めから見た形につぶして積む
def hayashi(t, tori=True):
    cx, cy, z = key(t, CAM1); im, P, s = view(AL, cx, cy, z)
    n1 = seg(t, M['1円玉'] - 0.25, M['1円玉'] + 1.1) * 12; out = smooth(seg(t, M['海鳥'] - 0.3, M['海鳥'] + 0.05))                        # 1円玉12枚：1枚ずつその場にぽんと出て、積み上がる
    if n1 > 0 and out < 1:
        for i in range(12):
            a = min(max(n1 - i, 0.0), 1.0) * (1 - out)
            if a > 0.02: X, Y = P(1352, eda1(1352) - 2 - i * 5.6); put(im, COIN, X, Y, 0.25 * s * a * (1 + 0.25 * math.sin(math.pi * a)), anchor=(_cw / 2, _ch))
    if tori and t < T_T1: tomaru(im, P, s, t, BX1, eda1, SC1, EV1, muki0=1, saigo=T_T1 - 0.45)
    return im, P, s
# ---- ② 夜の森の上を東へ ----
_k = W / NM.shape[1]; NMs = cv2.resize(NM, (W, int(NM.shape[0] * _k)), interpolation=cv2.INTER_AREA)[150:150 + H]; NM2 = np.hstack([NMs, NMs[:, ::-1]]); HZN = int(812 * _k) - 150
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32); _sp = np.select([_yy < HZN + 8, _yy < HZN + 62, _yy < HZN + 150], [0.0, 22.0, 70.0], 200.0).astype(np.float32)   # 流れる速さ（px/秒）：空は止まる・遠い森はゆっくり・手前の木は速い。帯ごとに一定（行ごとに変えると木がゆがむ）
GL1 = CK.make(-108.0, 52.0, 185); MICHI1 = [(-150, 64), (-128, 60), (-100, 54), (-78, 48), (-66, 44)]; G1 = (1560, 310); YORU = (0.82, 0.62, 0.52); FLY = (840.0, 450.0, 0.5)
def mori(t, tori=True):
    mx = (_xx + _sp * (t - T_T1 + 20)) % (2 * W); im = cv2.remap(NM2, mx, _yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    cv2.circle(im, (430, 190), 46, (236, 240, 244), -1, cv2.LINE_AA)                                                                                    # 月
    if tori: tobu(im, FLY[0], FLY[1] + 10 * math.sin(t * 0.7), FLY[2], t, iro=YORU)
    a = smooth(seg(t, M['北アメリカ'] + 0.9, M['北アメリカ'] + 1.3)) * (1 - smooth(seg(t, T_O1 - 0.15, T_O1 + 0.2)))
    if a > 0:
        lay = im.copy(); CK.oku(lay, GL1, G1[0], G1[1], MICHI1, smooth(seg(t, M['北アメリカ'] + 1.3, T_O1 - 0.35))); CK.hi(lay, G1[0], G1[1] + 240, 390, 18, seg(t, M['北アメリカ'] + 1.4, T_O1 - 0.35) * 1.001)
        im = TS.pon(im, lay, (G1[0] - 215, G1[1] - 205, G1[0] + 215, G1[1] + 270), a)
    return im
# ---- ③ 東海岸のやぶ ----
def eda2(x): return float(np.interp(x, [560, 640, 720, 800, 880], [589, 616, 623, 630, 646]))
CAM2 = [(T_O1, (800.0, 640.0, 1.25)), (T_O1 + 1.6, (760.0, 640.0, 1.7)), (T_T2, (850.0, 625.0, 2.05)), (T_T2 + 1.2, (880.0, 620.0, 1.6))]; BX2, SC2 = 742.0, 0.2; EV2 = yotei(T_O1 + TS_ + 0.5, T_T2 - 0.3, 9)
YZ = YR.Yori('zuguro'); T_Y0, T_Y1 = M['そこで'] + 0.15, min(M['そして海'] - 0.05, T_T2 - 0.2)        # 近づいて見せる（12月24日・作り手の指示）：やぶの実をくわえて飲みこむ
def yabu(t, tori=True):
    c = YA.chika(t, T_Y0, T_Y1, 0.8, 0.65) if tori else 0.0; cam = key(t, CAM2); cx, cy, z = YA.yoseru(cam, c, (BX2, eda2(BX2) - 30), 9.0) if c > 0 else cam; im, P, s = view(YB, cx, cy, z)
    if tori and T_O1 + TS_ + 0.3 <= t < T_T2:
        if c > 0.5: X, Y = P(BX2, eda2(BX2)); sy_ = SC2 * s * MK[0][0].shape[1] / 505.0; YZ.kaku(im, X + 6 * sy_, Y - 150 * sy_, sy_, t - T_Y0 - 0.4, t, kurikaesu=False, muki=-1)
        else: tomaru(im, P, s, t, BX2, eda2, SC2, [e for e in EV2 if e[0] + e[1] < T_Y0 - 0.1], muki0=-1, futo=smooth(seg(t, M['そこで'] + 0.5, M['2倍'] + 0.7)))
    return im, P, s
# ---- ④ 海の上 → 南アメリカの岸 ----
GL2 = CK.make(-62.0, 25.0, 185); MICHI2 = [(-66, 44), (-63, 30), (-59, 16), (-55, 6)]
def hiru(t): return float(np.interp(t, [T_T2, T_O2 + TS_], [0.84, 3.84]))                                                                               # 朝に飛び立ち、昼と夜が3回めぐって、朝に着く（語りは「およそ2日半」）
def umi(t, tori=True):
    im, lv, col = E.umi(t, hiru(t)); l = float(np.asarray(lv, np.float32).mean())
    if tori: tobu(im, FLY[0], FLY[1] + 10 * math.sin(t * 0.7), FLY[2], t, iro=(l, l, l))
    a = smooth(seg(t, M['降りる所'] - 0.1, M['降りる所'] + 0.3)) * (1 - smooth(seg(t, T_O2 - 0.15, T_O2 + 0.2)))
    if a > 0: lay = im.copy(); CK.oku(lay, GL2, G1[0], G1[1], MICHI2, smooth(seg(t, M['降りる所'] + 0.3, M['南アメリカ'] + 0.4))); im = TS.pon(im, lay, (G1[0] - 215, G1[1] - 205, G1[0] + 215, G1[1] + 215), a)
    return im, l
def eda3(x): return float(np.interp(x, [1000, 1100, 1196, 1300, 1400], [621, 638, 637, 650, 674]))
CAM3 = [(T_O2, (1080.0, 640.0, 1.2)), (T_O2 + 1.8, (1150.0, 630.0, 1.55)), (T_END, (1196.0, 610.0, 2.5))]; BX3, SC3 = 1196.0, 0.18; EV3 = yotei(T_O2 + TS_ + 0.5, T_END + 1, 3)
def minami(t, tori=True):
    cx, cy, z = key(t, CAM3); im, P, s = view(MN, cx, cy, z)
    if tori and t >= T_O2 + TS_ + 0.3: tomaru(im, P, s, t, BX3, eda3, SC3, EV3, muki0=-1, futo=0.0)
    return im, P, s
def x1_(t): return tomaru(np.zeros((8, 8, 3), np.uint8), lambda x, y: (0, 0), 1.0, T_T1 - 0.01, BX1, eda1, SC1, EV1)   # 飛び立つ直前に、枝のどこにいるか
def frame(t):
    if t < 1.1: return S18.ato(t)                                                                               # 4-6 の空がそのまま続く。空の色が夕方へ移る（作り手・12月24日「急な場面移転」→ 色を合わせてからカメラを下ろす）
    if t < 2.0: return FR.miage(S18.ato(t), hayashi(t)[0], seg(t, 1.1, 2.0))                                    # 4-6 の空からカメラが下りると、同じ岸の奥の低い林
    if t < T_T1: return hayashi(t)[0]
    if t < T_T1 + 0.45 + TS_:                                                                                    # 飛び立つ → カメラが一緒に上がる → 夜の森の上
        im, P, s = hayashi(t, False); p0 = P(BX1, eda1(BX1) - 20); k = seg(t, T_T1 + 0.45, T_T1 + 0.45 + TS_)
        fr = FR.miage(im, mori(t, False), k) if k > 0 else im; c = tuple(1 + (v - 1) * k for v in YORU); return wataru(fr, t, T_T1, p0, FLY[:2], SC1 * s, FLY[2], iro=c, ashi=P(x1_(t), eda1(x1_(t))))
    if t < T_O1: return mori(t)
    if t < T_O1 + TS_ + 0.3:                                                                                    # 下りる → 東海岸のやぶ（朝）
        im, P, s = yabu(t, False); p1 = P(BX2, eda2(BX2) - 22); k = seg(t, T_O1, T_O1 + TS_); fr = FR.miage(mori(t, False), im, k); c = tuple(v + (1 - v) * k for v in YORU)
        u = seg(t, T_O1, T_O1 + TS_ + 0.3); e = smooth(u); tobu(fr, FLY[0] + (p1[0] - FLY[0]) * e, FLY[1] + (p1[1] - FLY[1]) * u * u, FLY[2] + (SC2 * s - FLY[2]) * e, t, iro=c, rot=8 * math.sin(math.pi * u)); return fr
    if t < T_T2: return yabu(t)[0]
    if t < T_T2 + 0.45 + TS_:                                                                                    # 飛び立つ → 海の上
        im, P, s = yabu(t, False); p0 = P(BX2, eda2(BX2) - 22); k = seg(t, T_T2 + 0.45, T_T2 + 0.45 + TS_); um, l = umi(t, False)
        fr = FR.miage(im, um, k) if k > 0 else im; return wataru(fr, t, T_T2, p0, FLY[:2], SC2 * s, FLY[2], iro=tuple(1 + (l - 1) * k for _ in range(3)), ashi=P(BX2, eda2(BX2)))
    if t < T_O2: return umi(t)[0]
    if t < T_O2 + TS_ + 0.3:                                                                                    # 下りる → 南アメリカの岸（朝）
        im, P, s = minami(t, False); p1 = P(BX3, eda3(BX3) - 20); k = seg(t, T_O2, T_O2 + TS_); um, l = umi(t, False); fr = FR.miage(um, im, k)
        u = seg(t, T_O2, T_O2 + TS_ + 0.3); e = smooth(u); c = l + (1 - l) * k; tobu(fr, FLY[0] + (p1[0] - FLY[0]) * e, FLY[1] + (p1[1] - FLY[1]) * u * u, FLY[2] + (SC3 * s - FLY[2]) * e, t, iro=(c, c, c), rot=8 * math.sin(math.pi * u)); return fr
    return minami(t)[0]
if __name__ == '__main__': run(frame, T_END, 'sj19')
