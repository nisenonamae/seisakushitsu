# sj21「カブトガニの浜」（4-9）— 12月25日に作り直し（ログ F）。作り手のメモ「カブトガニもっと自然にしてよ。なんでこんな向きもおかしいままたくさん出てくるの。場面をふやしてもいいからカブトガニをもっと自然に、そしていい感じに描写してほしい」→ 下絵 `shitae_f2.py`「それで進めてみていいよ」
#   前の版：斜めから見た昼の浜の絵に夜の色をかけ、真上から見たカブトガニの絵2種類を並べていた（向きが合わない）。卵は板の中
#   ① 夕方の浜（4-8 の続き）→ 空を見上げると夜、下を向くと満月の浜（夜の浜の絵 sj21_nagisa_yoru）
#   ② 波のそばへ寄る：水から丸い甲羅が次々に出てくる（kabu.py：浜と同じ角度の絵・水の中は甲羅の上だけ）→ 1匹のメスを追う。砂へ上がり、後ろにオスがつかまる
#   ③ 引くと、月の下の浜に甲羅が並ぶ → そのメスへ寄って、カメラがそのまま砂の中へ下りる：足もとの砂の断面に卵のかたまり（断面は sj21_suna の地面から下だけを、夜の砂の色にして下につないだ1枚の続いた絵。絵は入れかえない）
#   ④ 砂の上へ戻って引き、空を見上げると夜明け。下を向くと朝の浜（4-8 と同じ絵）：カブトガニは海へ帰り、鳥が降りて卵をついばむ（ここから先は前の版と同じ）
#   画面に数字は出さない。要確認：卵のつぶ・カブトガニの数は絵としての形／上がってくる速さは実物より速い（1匹が砂へ上がるまで約4秒）
from dougu import *
import tsunagi as TS, chikyu as CK, hama as HA, kooba as KB, yori as YR, yoria as YA, kabu as KA, furi as FR
M, T_END = narr('sj21')
NB = cv2.imread(AI + 'sj21_nagisa_yoru.png'); SUN = cv2.imread(AI + 'sj21_suna.png')[:, :-10]
T_K0, T_K1, T_AGARU, T_SU, T_AGE, T_A0, T_A1, T_HIKI = M['5月'] - 0.3, M['満ち潮'] - 0.35, M['満ち潮'] - 0.3, M['メスは'] + 0.2, M['内臓を'] - 0.3, M['内臓を'] + 0.15, M['これを食べる'] - 0.2, M['地球を'] - 0.2
T_ASA = T_A1 - 0.7                                                  # 朝の鳥が降りはじめる
CAM = [(0, (760.0, 660.0, 1.3)), (M['飼って'], (700.0, 740.0, 1.6)), (M['2週間で体重'], (700.0, 740.0, 1.6)), (M['人なら'], (600.0, 720.0, 2.3)), (T_HIKI, (600.0, 720.0, 2.3)), (T_HIKI + 2.2, (760.0, 660.0, 1.2)), (T_END, (760.0, 660.0, 1.2))]
def key(t, ks):
    for (t0, a), (t1, b) in zip(ks, ks[1:]):
        if t <= t1: u = smooth(seg(t, t0, t1)); return tuple(p + (q - p) * u for p, q in zip(a, b))
    return ks[-1][1]
def jikoku(t): return float(np.interp(t, [0, T_K0, T_K1, T_A0, T_A1 + 1.2, M['2週間で体重'], T_END], [1, 1.25, 1.6, 3, 3, 4, 4]))
# ---- 夜の浜 ----
KY = KA.Mure(KA.YORU, 110, 5, aki=(752.0, 105.0), yoko=0.82); KH = KA.Mure(KA.HIRU, 30, 9)           # 夜の浜の群れ・朝の浜に残っている群れ
HQ = dict(y=705.0, off=330.0, fuka=330.0, ph=1.3)                   # 追いかける1匹（メス）
_hk = KA.YORU.oku(HQ['y']); HX0 = KA.YORU.nagisa(HQ['y']) - HQ['fuka'] * _hk; HX1 = KA.YORU.nagisa(HQ['y']) + HQ['off'] * _hk; T_H0, T_H1 = T_AGARU + 0.5, M['カニでは'] + 0.3; T_TSUKU = M['カニでは'] + 1.3
DM_Y, DT_Y, OS_Y = KA.yoru_iro(KA.DMESU), KA.yoru_iro(KA.DTSUGAI), KA.yoru_iro(KA.OSU); DK = KA.MESU[0].shape[1] / float(KA.DMESU[0].shape[1])   # 大きい絵は、シートのメスと同じ大きさに合わせて使う
def hx(t): return HX0 + (HX1 - HX0) * seg(t, T_H0, T_H1) ** 0.9
CAMN = [(0, (836.0, 475.0, 1.0)), (T_AGARU + 0.3, (836.0, 475.0, 1.0)), (M['甲羅'] + 0.4, (420.0, 650.0, 2.1)), (M['カブトガニ'] + 0.3, (420.0, 655.0, 3.0)), (M['祖先'] - 0.2, (470.0, 655.0, 3.3)), (M['恐竜'] + 0.4, (836.0, 475.0, 1.0)), (M['メスは'] - 0.6, (836.0, 475.0, 1.0)), (T_SU, (HX1 - 30.0, HQ['y'] - 50.0, 4.2)), (T_AGE + 0.1, (HX1 - 30.0, HQ['y'] - 50.0, 4.2)), (T_AGE + 0.95, (836.0, 475.0, 1.0)), (T_END, (836.0, 475.0, 1.0))]
def cam_n(t):
    cx, cy, z = key(t, CAMN); f = smooth(seg(t, M['甲羅'] + 0.2, M['カブトガニ'] + 0.3)) * (1 - smooth(seg(t, M['祖先'] - 0.2, M['恐竜'])))
    return cx + (hx(t) + 40.0 - cx) * f, cy + (HQ['y'] - 45.0 - cy) * f, z
def yoru(t):                                                        # ①〜③ 満月の浜
    cx, cy, z = cam_n(t); im, P, s = HA.view(cx, cy, z, img=NB); KA.nami(im, P, s, t, KA.YORU, a=0.42)
    ryo = seg(t, T_K1 - 1.0, M['メスは'] - 0.3) ** 0.62;   # 引いた画面でも、まだ上がってくる（止まった絵にしない）
    x = hx(t); k = _hk; sc = 0.8 * k * s / HA.SB; fuka = min(max((KA.YORU.nagisa(HQ['y']) - x) / (150.0 * k), 0.0), 1.0); ugoku = T_H0 < t < T_H1
    ue = [i for i, q in enumerate(KY.L) if q['y'] > HQ['y']]; KY.kaku(im, P, s, t, ryo, 0.0, yoru=True, nozoku=ue)                      # 主役より奥の群れ
    X, Y = P(x, HQ['y'])
    if fuka <= 0:                                                   # 主役の尾の線
        lay = im.copy(); X0, Y0 = P(KA.YORU.nagisa(HQ['y']) + 14 * k, HQ['y'] + 5 * k); cv2.line(lay, (int(X0), int(Y0)), (int(X - 40 * sc), int(Y + 3 * sc)), (40, 30, 40), max(int(4 * sc), 1), cv2.LINE_AA); cv2.addWeighted(lay, 0.16, im, 0.84, 0, im)
    if t < T_TSUKU:
        em = seg(t, T_H0 + 1.5, T_TSUKU) ** 0.9; mx = HX0 - 90 * k + (HX1 - 205 * k - (HX0 - 90 * k)) * em; mf = min(max((KA.YORU.nagisa(HQ['y']) - mx) / (150.0 * k), 0.0), 1.0)
        if em > 0: Xm, Ym = P(mx, HQ['y'] - 3); KA.kaku1(im, OS_Y, Xm, Ym, sc, t, 4.1, True, mf, True)                                  # オスがあとを追ってくる
        KA.kaku1(im, DM_Y, X, Y, sc * DK, t, HQ['ph'], ugoku, fuka, True)
    else: KA.kaku1(im, DT_Y, X, Y, sc * DK, t, HQ['ph'], False, 0.0, True, ax=1 - (1 - 0.62) * KA.DMESU[0].shape[1] / float(KA.DTSUGAI[0].shape[1]))   # つかまった組（メスの場所はそのまま）
    KY.kaku(im, P, s, t, ryo, 0.0, yoru=True, nozoku=[i for i in range(len(KY.L)) if i not in ue], ato=True)                            # 主役より手前の群れ
    return im, P, s
# ---- 砂の中（カメラがそのまま下りる）----
USC, UGY, UCX = 1.59, 575.0, 1090.0                                 # 砂の絵の倍率・地面の行・卵のかたまり2つのまん中の x
def _chika():
    Mx = np.float32([[USC, 0, 900.0 - UCX * USC], [0, USC, -UGY * USC]]); u = cv2.warpAffine(SUN, Mx, (W, int((SUN.shape[0] - UGY) * USC)), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    tm = ((u[..., 2] - u[..., 1] < 26) & (u[..., 1] > 135)).astype(np.float32); tm = cv2.GaussianBlur(cv2.dilate(tm, np.ones((3, 3), np.uint8)), (0, 0), 1.2)[..., None]                                  # 卵（緑）はそのまま
    ss = np.median(u[30:80, 40:400].reshape(-1, 3), axis=0); ns = np.median(NB[880:930, 900:1500].reshape(-1, 3), axis=0); suna_ = np.clip(u * (ns / ss) * 0.9, 0, 255)                # 砂は夜の浜の砂の色に（断面は少し暗く）
    g = np.linspace(0, 1, 46, dtype=np.float32)[:, None, None]; out = suna_ * (1 - tm) + u * np.float32((0.95, 1.0, 0.74)) * tm   # 卵は黄みを少しおさえて緑に
    out[:46] = out[:46] * g + ns * (1 - g); return out.astype(np.uint8)
CHIKA = _chika(); SDY = 430; SKY = 822                               # SKY＝主役の足もとのすぐ下の行（ここから下が断面）
def shizumu(t): return smooth(seg(t, T_SU, M['緑色'] + 0.25)) * (1 - smooth(seg(t, T_AGE - 0.35, T_AGE + 0.1)))
def suna(t):                                                        # 夜の浜の絵の下に、砂の断面が続いている。カメラが下りる → 卵へ少し寄る → 上がる
    d = shizumu(t); im = yoru(t)[0]
    if d <= 0.001: return im
    c = np.vstack([im[:SKY], CHIKA]); y = int(round(SDY * d)); z = 1 + 0.28 * smooth(seg(t, M['緑色'] + 0.1, M['4千個'])) * d; fr = c[y:y + H]
    if z > 1.002: ex, ey = 900.0, SKY - SDY + 190.0; fr = cv2.warpAffine(fr, np.float32([[z, 0, ex * (1 - z) + (W / 2 - ex) * (z - 1) / 0.28 * 0.2], [0, z, ey * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return fr
G = CK.make(-62, 12, 180); MICHI = [(-66, -50), (-58, -38), (-48, -25), (-44, -3), (-60, 18), (-72, 30), (-75.2, 39.1), (-80, 55), (-88, 70)]; GC = (1640, 250)
YK = YR.Yori('koobashigi'); T_Y0, T_Y1 = M['これを食べる'] + 0.45, M['2万個'] + 0.5; SHU = (700.0, 740.0)     # 近づいて見せる：卵をせわしなくついばむ1羽（足もと・浜の絵の座標）
def shuyaku(im, P, s, t, c):
    q = HA.oku(SHU[1]); sc = 0.62 * q * s / HA.SB; X, Y = P(*SHU); v = (t - T_ASA - 0.5) / 1.2
    if v < 0: return
    if v < 1: e = 1 - (1 - v) ** 2; KB.tobu(im, X + (1 - e) * 520 * q * s / HA.SB + 20 * sc, Y - (1 - e) ** 1.5 * 430 * q * s / HA.SB - 150 * sc * (1 - v), sc, t, 0.4, rot=-10 * (1 - v)); return
    if 0.5 < c or (c > 0 and t > (T_Y0 + T_Y1) / 2 and c > 0.5): YK.kaku(im, X + 10 * sc, Y - 118 * sc, sc * 0.56, t - T_Y0 - 0.5, t); return     # 近くの絵（寄っている途中で入れかえる）
    futo = smooth(seg(t, M['2万個'], M['120キロ'] + 0.6)); u = (t * 0.9) % 1.6
    if u < 0.5: put(im, KB.TSUIBAMU, X, Y, sc, anchor=KB.FT[2], rot=5 * math.sin(t * 15), sx=1 + 0.26 * futo, sy=1 + 0.12 * futo)
    else: put(im, KB.TATSU if futo < 0.7 else KB.FUTO, X, Y, sc, anchor=KB.FT[1 if futo < 0.7 else 3])
def hiru(t):                                                        # 夕方（4-8 の続き）と、朝から先：4-8 と同じ浜の絵
    c = YA.chika(t, T_Y0, T_Y1); cx, cy, z = YA.yoseru(key(t, CAM), c, (SHU[0] - 10, SHU[1] - 60), 5.2) if c > 0 else key(t, CAM); k = jikoku(t); im, P, s = HA.view(cx, cy, z); HA.nami_e(im, P, s, t, k)
    HA.tamago(im, P, s, 0.5 * (1 - smooth(seg(t, 0.5, T_K1))) + (smooth(seg(t, T_A0, T_A1 + 0.5)) if t > T_A0 else 0.0), k)
    if t > T_A0: KH.kaku(im, P, s, t, 1.0, 0.25 + 0.55 * smooth(seg(t, T_A1 - 0.2, M['2万個'] + 1.0)))             # 朝：残っていたカブトガニが、向きを変えて海へ帰る
    if t < T_K1: HA.tori(im, P, s, t, 9, 0.0, tatsu=0.5)                                                           # 夕方の鳥は、暗くなる前に飛び去る
    if t > T_ASA: HA.tori(im, P, s, t, 34, smooth(seg(t, M['2万個'], M['120キロ'] + 0.6)), oriru=T_ASA + 0.6)       # 朝：群れが降りてくる → ついばむ → 丸く太る
    if t > T_A0: shuyaku(im, P, s, t, c)
    return HA.nuru(im, k)
def frame(t):
    if t < T_K0: return hiru(t)
    if t < T_K1: return FR.miage(hiru(t), yoru(t)[0], seg(t, T_K0, T_K1))                                          # 空を見上げると夜、下を向くと満月の浜
    if t < T_SU: return yoru(t)[0]
    if t < T_A0: return suna(t)                                                                                    # そのメスへ寄って、カメラが砂の中へ下りる → 上がって引く
    if t < T_A1: return FR.miage(yoru(t)[0], hiru(t), seg(t, T_A0, T_A1))                                             # 空を見上げると夜明け、下を向くと朝の浜
    im = hiru(t)
    return HA.chikyu_e(im, G, GC[0], GC[1], MICHI, smooth(seg(t, T_HIKI + 1.2, T_END - 0.9)), smooth(seg(t, T_HIKI + 0.9, T_HIKI + 1.3)) * (1 - smooth(seg(t, T_END - 0.5, T_END - 0.15))), -62, 12)
if __name__ == '__main__': run(frame, T_END, 'sj21')
