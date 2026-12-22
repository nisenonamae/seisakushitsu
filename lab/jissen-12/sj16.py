# sj16「黄海で食べて、アラスカへ」（4-4。駅1：オオソリハシシギ（北へ）の後ろ半分）
# まず…黄海の干潟へ → 地図：オーストラリア東部から黄海へ線／ニュージーランドを発つ仲間は… → もう1本、ニュージーランドから
# ここで40日ほどひたすら食べつづけます → 干潟で食べる鳥。体がだんだん太る／そしてもう一度飛び立ち…アラスカのツンドラへ → 地図：黄海からアラスカへ
# 雪がとけたばかりの短い夏に子を育てるためです → ツンドラの巣（卵4つ）と親鳥
# 要確認：道すじはおおよそ。黄海の干潟の絵はオーストラリアの干潟の絵の色を変えた物
from dougu import *
import sj15 as F, sj14 as E, tsunagi as TS
M, T_END = narr('sj16')
C = Chizu(100.0, 240.0, -52.0, 72.0, 16.0)
R1 = C.michi([(152, -27), (140, -8), (130, 12), (124, 28), (122.5, 37.5)]); R2 = C.michi([(174, -37), (158, -15), (140, 10), (128, 28), (122.5, 37.5)]); R3 = C.michi([(122.5, 37.5), (140, 48), (165, 56), (185, 60), (196, 61)])
HG = cv2.resize(cv2.imread(F.D.AI + 'sj16_koukai.png'), (W, H), interpolation=cv2.INTER_AREA); TD = bg('sj16_tundra.png')   # 黄海の干潟は新しい絵（作り手・12月22日（夜）「ここ使いまわし。使いまわしはなし」。前はオーストラリアの干潟の色ちがい）
_rk = np.random.RandomState(21); KMURE = sorted([(_rk.uniform(60, 1860), _rk.uniform(y0, y1), _rk.uniform(0, 6.28), _rk.choice([0, 2, 2, 2]), _rk.rand() < 0.5) for y0, y1, n in ((500, 570, 34), (575, 720, 14), (760, 1000, 5)) for _ in range(n)], key=lambda b: b[1]); NEST = (690.0, 830.0)
T_EAT, T_GO, T_TD = M['ここで'] - 0.2, M['そして'] - 0.15, M['雪が'] - 0.25
def map1(t):
    g1 = smooth(seg(t, 0.2, M['ニュージーランド'] - 0.3)); g2 = smooth(seg(t, M['ニュージーランド'], T_EAT - 0.2)); cx, cy = ou(R1, g1); im, P = C.view(cx, cy, 0.95)
    if g2 > 0: sen(im, P, R2, g2, w=7)
    sen(im, P, R1, g1, hamon_u=seg(t, M['ニュージーランド'] - 0.3, M['ニュージーランド'] + 0.8) if g1 >= 1 else None); return im
def eat(t):
    im = HG.copy(); u = seg(t, T_EAT, T_GO)
    for x, y, ph, kind, gy in KMURE:                                                      # 黄海の大きな群れ（奥ほど多い・もやでうすい）。泥は乾きぎみなので映りこみは無し、影だけ
        f = min(max((y - 500) / 510.0, 0), 1); sc = 0.07 + 0.5 * f ** 1.3
        if abs(x - 1010) < 170 and y > 800: continue
        cv2.ellipse(im, (int(x), int(y + 2 * sc)), (int(60 * sc), max(int(7 * sc), 1)), 0, 0, 360, (128, 124, 132), -1, cv2.LINE_AA); F.tori(im, x, y, sc, t * 1.3, ph, kind, -1, d=1 - f, gyaku=gy, utsuri=False)
    fat = 1 + 0.38 * smooth(u); sp = F.TSUTSUKU if int(t * 2.2) % 3 else F.TATSU; an = F.FT[3] if int(t * 2.2) % 3 else F.FT[0]   # 主役：つついては顔を上げる。体が太っていく
    put(im, sp, 1010, 940, 0.78, anchor=an, sx=fat, sy=1 + 0.12 * smooth(u), rot=2.5 * math.sin(t * 11) if sp is F.TSUTSUKU else 0); return im
def map2(t):
    g = smooth(seg(t, T_GO + 0.3, T_TD - 0.1)); cx, cy = C.XY(160, 45); im, P = C.view(cx, cy, 1.25); sen(im, P, R3, g); return im
def tundra(t):
    im = TD.copy(); u = t - T_TD; k = 0 if u < 1.2 else (3 if int(u * 1.5) % 2 else 0)
    put(im, F.SP[k], NEST[0] + 190, NEST[1] + 40, 0.8, anchor=F.FT[k], sy=1 + 0.012 * math.sin(t * 5)); return im
# ---- 飛びながら話す（作り手・12月22日（夜）「前の鳥のときみたいに飛行中に喋る感じにして。地図上で手抜きするんじゃなくてさ」）----
#   地図だけの画面をやめ、海の上を飛ぶ群れを横から追う（4-2 と同じ見せ方：空は昼と夜がめぐる・雲と波が流れる）。道すじは右上の小さな地図に出す。
#   着くときは水平線に陸が見えてきて、降りる群れを追ってカメラが下がると、次の場所（干潟／ツンドラ）
MURE_T = [(0, 0, 0.0), (150, -46, 0.31), (290, -92, 0.62), (160, 52, 0.17), (310, 100, 0.48), (450, -130, 0.8), (470, 150, 0.9)]           # くの字の列：先頭からのずれと、羽ばたきのずれ
def tobi(t, ph, ko, mini, riku=0.0, sagari=0.0):
    im, lv, col = E.umi(t, ph)
    if riku > 0:                                                                        # 水平線に陸（左から）
        c = tuple(int(v) for v in np.clip(col[E.HZ - 1].astype(np.float32) * 0.45 + np.array(ko, np.float32) * 0.5, 0, 255)); xr = (W + 300) * riku - 150
        pts = [(x + xr - 2340, E.HZ - hh * min(1.0, (2340 - x) / 500.0)) for x, hh in E.RIKU]; cv2.fillPoly(im, [np.array([(pts[0][0], E.HZ)] + pts + [(pts[-1][0], E.HZ)], np.int32)], c, cv2.LINE_AA)
    for dx, dy, dp in sorted(MURE_T, key=lambda m: m[1]):
        p = (t * 5.0 + dp) % 1.0; k = F.HORD[int(p * 6)]; sc = 0.5 * (1 + dy / 900.0)
        put(im, E.hikari(F.TOBU[k], lv), 760 + dx, 430 + dy + 150 * sagari - 10 * sc * math.sin(2 * math.pi * (p - 0.3)) + 8 * math.sin(t * 0.9 + dp * 6), sc, anchor=F.HB[k], rot=-9 * sagari)
    m, P = C.view(*C.XY(*mini[0]), mini[1]); mini[2](m, P); mw, mh = 520, 292; sm = cv2.resize(m, (mw, mh), interpolation=cv2.INTER_AREA); a = smooth(seg(t, mini[3], mini[3] + 0.4)) * (1 - sagari)
    if a > 0:
        x0, y0 = int(W - mw - 70 + 60 * (1 - a)), 80; lay = im.copy(); cv2.rectangle(lay, (x0 - 7, y0 - 7), (x0 + mw + 7, y0 + mh + 7), (250, 246, 240), -1, cv2.LINE_AA); lay[y0:y0 + mh, x0:x0 + mw] = sm; im = cv2.addWeighted(im, 1 - a, lay, a, 0)
    return im
def tobi1(t):
    g1 = smooth(seg(t, 0.5, M['ニュージーランド'] - 0.3)); g2 = smooth(seg(t, M['ニュージーランド'], T_EAT - 0.4))
    def e(m, P):
        if g2 > 0: sen(m, P, R2, g2, w=20, dot=False)
        sen(m, P, R1, g1, w=24)
    return tobi(t, 0.78 + 2.4 * seg(t, 0, T_EAT), (70, 96, 120), ((140, 8), 0.62, e, 0.6), riku=smooth(seg(t, T_EAT - 1.3, T_EAT + 0.2)), sagari=smooth(seg(t, T_EAT - 0.6, T_EAT + 0.3)))
def tobi2(t):
    g = smooth(seg(t, T_GO + 0.5, T_TD - 0.3))
    return tobi(t, 0.8 + 2.0 * seg(t, T_GO, T_TD), (150, 150, 136), ((160, 48), 0.9, lambda m, P: sen(m, P, R3, g, w=22), T_GO + 0.6), riku=smooth(seg(t, T_TD - 1.2, T_TD + 0.2)), sagari=smooth(seg(t, T_TD - 0.6, T_TD + 0.3)))
_F_END = F.frame(F.T_END - 0.04)
def frame(t):
    if t < 0.7: return TS.tsuri(_F_END, tobi1(t), seg(t, 0, 0.7), 470)                                           # 飛び立った群れを追ってカメラが上がる（手前の泥は下へ出ていく）
    if t < T_EAT: return tobi1(t)
    if t < T_EAT + 0.7: return TS.tsuri(eat(t), tobi1(t), 1 - seg(t, T_EAT, T_EAT + 0.7), 440)                    # 降りる群れを追ってカメラが下がる：黄海の干潟が下から上がってくる
    if t < T_GO: return eat(t)
    if t < T_GO + 0.7: return TS.tsuri(eat(t), tobi2(t), seg(t, T_GO, T_GO + 0.7), 440)                           # もう一度飛び立つ
    if t < T_TD: return tobi2(t)
    return TS.tsuri(tundra(t), tobi2(t), 1 - seg(t, T_TD, T_TD + 0.7), 560)                                       # アラスカのツンドラへ降りる
if __name__ == '__main__': run(frame, T_END, 'sj16')
