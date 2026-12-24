# sj30「アカアシチョウゲンボウ（インド洋を渡る）」（4-18。2版＝下絵 4-18-1〜6。1版は git の履歴）
# 真下の森を見ていたカメラが前を向く → 空 → 南アフリカの草原が下から見えてくる。コウノトリが降りて歩く → 足もとから虫が飛び立ち、右から来たハヤブサが足でさらう → ★カメラがついて行って寄る（飛びながら食べる）
#   → 引いて並んで飛ぶ・ふるさとは小さな地図 → 見上げると、アフリカの東の角。木に集まって休む（2週間）→ 群れと一緒に左へ、そのまま海へ出る（陸と海は続いた1枚。昼夜5日）→ 海の先に湿地。カササギの古い巣へ帰る
# 確かめた事：アムール地方の調査地では、カササギの巣だけを使って子育て（Frommhold ほか 2019）。要確認：道すじはおおよそ・東の角の木の形
from ryo_b import *
from yori import Yori
import sj29 as S9, sj27 as S7
M, T_END = narr('sj30')
SOU, TSU, UMI, SHI = [art('sj30_%s.png' % n)[:936] for n in ('sougen', 'tsuno', 'umi', 'shicchi')]
HA12 = masu('sj30_haya12.png', 3, 4); HAN = [(112.0, 137.0 + (0, 0, 2.5)[i // 4]) for i in range(12)]; HL = 272.0      # くちばしの先・くちばしから尾の先まで
YK = Yori('chougen'); YB, YL = (196.0, 262.0), 565.0                      # 近くの絵の、くちばしの先と長さ（傾きは同じ）
K4 = masu('sj30_kou4.png', 2, 2); BA = masu('sj30_batta.png', 2, 2); HT = bu('sj30_hayabusa.png', 3000)[:4]
C = Chizu(10.0, 150.0, -38.0, 58.0, 12.0); AMUR = (128.0, 50.0); TSUNO = (49.0, 10.0)
RM = C.michi([(28, -27), (34, -12), (42, 2), TSUNO, (60, 15), (72, 19), (86, 23), (98, 27), (112, 36), AMUR])
G_T = min(range(len(RM)), key=lambda i: math.hypot(*(np.array(RM[i]) - np.array(C.XY(*TSUNO))))) / (len(RM) - 1.0)
T_SAKU, T_YO, T_HIKU, T_HARU, T_DERU, T_GATSU = M['小さなハヤブサ'] - 0.15, M['アカアシ'] - 0.35, M['ふるさとは'] - 0.1, M['春、'] - 0.75, M['そして海'] - 0.35, M['5月'] - 0.75
def msk(m, *a): return cam(cv2.cvtColor(m, cv2.COLOR_GRAY2BGR), *a)[0][..., 0]
# ---- ハヤブサ：3〜6回打っては、短くすべる（1羽ずつ拍子がちがう）----
def haya(im, t, x, y, sc, ph=0.0, rot=0.0, mul=None, utsu=True, muki=1):
    hz = 3.6 + 0.8 * ((ph * 5.7) % 1.0); nb = 3 + int(ph * 37) % 4; nd = (0.35 + 0.5 * ((ph * 3.3) % 1.0)) * hz; c = ((t * hz) + ph * 17) % (nb + nd); k = int((c % 1.0) * 12) % 12 if c < nb and utsu else 0
    sp, an = HA12[k], HAN[k]; y -= 11 * sc * math.sin(2 * math.pi * k / 12.0)
    if mul: sp = (iro(sp[0], mul), sp[1])
    if muki < 0: sp = flip(sp); an = (sp[0].shape[1] - an[0], an[1]); rot = -rot
    put(im, sp, x, y, sc, anchor=an, rot=rot)
# ---- 1. 草原 ----
SMASK = cv2.erode(sorakesu(SOU, 2), np.ones((5, 5), np.uint8))
def scam(t):                                                            # 広く → コウノトリの足もとへ下りて寄る → ハヤブサについて左へ
    a = smooth(seg(t, 1.2, M['コウノトリの足もと'] + 0.4)); b = smooth(seg(t, T_SAKU + 0.05, T_YO + 0.8)); v = max(t - T_SAKU, 0); return lerp(1040, 960, a) - 24 * v, lerp(lerp(540, 690, a), 400, b), lerp(lerp(1.08, 1.75, a), 1.5, b)
KX_, KY_, FX_ = 1407.0, 915.0, 1055.0                                    # コウノトリの足の下（歩き始め・地面・立ち止まる所。絵の座標）
def mae(t): return 1500 * seg(t, T_SAKU + 0.35, T_YO + 1.5) ** 1.8       # カメラがハヤブサと左へ飛ぶと、近くにいるコウノトリは右へ去っていく
def kou(im, t, P, z):
    w = 110 * min(max(t - 0.7, 0), 3.2); x, y = P(KX_ - w, KY_); x += mae(t); tt = smooth(seg(t, 3.7, 3.9))
    if x > W + 500 * z: return
    if t < 3.9: KW.draw(im, x, y, KS_ * z, w / (KW.C * KS_), tt)                   # 足が本当に動く（着いた足は地面で止まる）
    else: put(im, K4[3], x, y, KS_ * z, anchor=KA_, rot=1.2 * math.sin((t - 3.9) * 5))      # 立ち止まって、足もとの虫をさがす
def oku(im, t, P, z):                                                   # 奥の空から、仲間が降りてくる
    for i, (x0, y0, s, ph) in enumerate(((1750, 130, .34, .1), (1980, 210, .26, .5), (1560, 250, .22, .8), (2260, 90, .30, .3))):
        u = t - 0.6; x, y = P(x0 - 210 * (0.6 + s) * u, y0 + 42 * u + 8 * math.sin(t + i)); 
        if t < 6.5 and y < P(0, 470)[1]: HK.draw(im, x, y, s * z, t, hz=2.3, ph=ph, utsu=(3, 5), usui=0.25)
import aruki as AK
KS_ = 0.62; KA_ = (447.0, 426.0); KW = AK.Aruki(K4[1], KA_, (424.0, 474.0), 226.0, 424.0, 246, 90.0, 102.0, 128.0, D=0.62, age=0.2, yubi=34, futo=9.5)
_a = K4[1][1].copy(); _a[230:] = 0; _a[214:, 486:560] = 0; KW.kara = (K4[1][0], _a); KW.col = np.array((66, 52, 206.0))
_r = np.random.RandomState(9); TOBU = [(M['コウノトリの足もと'] + 0.25 + 0.21 * i, FX_ - 215 + _r.uniform(-90, 130), KY_ - 10 - _r.uniform(0, 26), _r.uniform(-1, 1), i % 3 == 0) for i in range(16)]
def mushi_(im, t, P, z):
    for t0, x, y, v, bt in TOBU:
        u = t - t0
        if u <= 0 or u > 2.4: continue
        xx, yy = x + mae(t) / 1.6 - 150 * u + 60 * v * u, y - 330 * u + (120 if bt else 46) * u * u + 9 * math.sin(u * 9 + v * 9); X, Y = P(xx, yy)
        if bt: a = BA[0 if u < 0.09 else 1 + int(t * 24) % 3]; put(im, a, X, Y, 0.17 * z, anchor=(a[0].shape[1] / 2, a[0].shape[0] / 2))
        else: S7.mushi(im, t, X, Y, 0.13 * z, 0, rot=14 * math.sin(u * 5 + v))
def sou(t, kage=True):
    c = scam(t); im, P, z = cam(SOU, *c); return im, P, z
def h_shu(t):                                                           # 主役のくちばしの先と、体の長さ（画面）：右上から降りてきて、足でさらう → 寄る → 引く
    u = seg(t, T_SAKU - 1.0, T_SAKU); a = smooth(seg(t, T_YO - 0.1, T_YO + 0.95)); b = smooth(seg(t, T_HIKU - 0.25, T_HIKU + 0.9)); w = max(t - T_SAKU, 0)
    x, y = lerp(2250, 470, u), lerp(150, 610, u ** 3.6); L = lerp(300, 400, u)
    if t > T_SAKU: q = smooth(seg(w, 0, 1.1)); x, y = lerp(470, 480, q), lerp(610, 440, q)
    return lerp(lerp(x, 470, a), 560, b) + 10 * math.sin(t * 0.9), lerp(lerp(y, 500, a), 400, b) + 12 * math.sin(t * 1.4), lerp(lerp(L, 1270, a), 520, b)
def shuyaku(im, t, mul=None):
    x, y, L = h_shu(t)
    if t < T_SAKU - 0.32 or t > T_HIKU + 0.35: haya(im, t, x, y, L / HL, 0.13, rot=(-9 * math.sin(math.pi * seg(t, T_SAKU - 1.0, T_SAKU - 0.2)) if t < T_SAKU else 0), mul=mul); return
    sc = L / YL; k = 0 if t < T_SAKU else 1 if t < T_YO + 0.25 else (2, 3, 3, 2, 3, 3, 3, 2, 3, 0)[min(int((t - T_YO - 0.25) / 0.34), 9)]; o = YK.sp[k]      # ねらう → つかむ → 口へ運んでかじる → 食べ終わる
    dy = 5 * sc * math.sin(t * 19) if k == 3 else 0; put(im, o, x + (YK.k[0] - YB[0]) * sc, y + (YK.k[1] - YB[1]) * sc + dy, sc, anchor=YK.k, rot=1.4 * math.sin(t * 1.3))
def nagareru(im, t):                                                    # 飛んでいる間、下を流れる草の丘（手前ほど速い）
    return im
def sougen(t):
    im, P, z = sou(t); oku(im, t, P, z); kou(im, t, P, z); mushi_(im, t, P, z)
    if t > T_SAKU - 1.0: shuyaku(im, t)
    im = mini2(im, C, (82, 14), 86, lambda m, P_: chizu(m, P_, t), pop(t, T_HIKU + 0.6, M['春、'] - 0.55), box=(1300, 70, 540, 380)); return im
def chizu(m, P_, t):
    a = smooth(seg(t, M['アムール川'] - 0.5, M['アムール川'])); x0, y0 = P_(RM[0]); SH.ten(m, x0, y0, 9); x, y = P_(C.XY(*AMUR)); SH.wa(m, x, y, 34, max(a, smooth(seg(t, T_HIKU + 0.5, T_HIKU + 0.9))))
# ---- 2. 東の角と海（続いた1枚）----
def tsunagu_umi():
    a, b = cv2.resize(TSU, (1920, 1075)), cv2.resize(UMI, (1920, 1075)); return a, b
def hz(a):                                                              # 水平線の高さ（左のふちで、空から海へ急に変わる所）
    c = cv2.GaussianBlur(a, (0, 0), 1.2)[:, 20:120].astype(int).mean(1); d = np.abs(c[4:] - c[:-4]).sum(1); lo, hi = int(a.shape[0] * .4), int(a.shape[0] * .75); return lo + int(d[lo:hi].argmax()) + 2
TS2, UM2 = tsunagu_umi(); H0, H1 = hz(TS2), hz(UM2)
def _pano():                                                            # 左＝海（鏡でつなげて2枚分）・右＝東の角。水平線の高さと色をそろえて、海の部分どうしでなめらかに続ける
    d = H0 - H1; u = cv2.warpAffine(UM2, np.float32([[1, 0, 0], [0, 1, d]]), (1920, 1075), borderMode=cv2.BORDER_REPLICATE).astype(np.float32); u = np.hstack([u[:, ::-1], u]); w = 440; L = u.shape[1]; o = np.zeros((1075, L + 1920 - w, 3), np.float32); t = TS2.astype(np.float32); o[:, :L] = u; o[:, L:] = t[:, w:]
    k = np.linspace(0, 1, w)[None, :, None] ** 1.0; k = k * k * (3 - 2 * k); g = (t[:, 8:60].mean(1) - u[:, -w // 2:].mean(1))[:, None, :]; f = np.clip((np.arange(L) - (L - 2400)) / 1900.0, 0, 1)[None, :, None]; o[:, :L] += cv2.GaussianBlur(g.astype(np.float32), (1, 41), 0).reshape(1075, 1, 3) * f; o[:, L - w:L] = o[:, L - w:L] * (1 - k) + t[:, :w] * k; return np.clip(o, 0, 255).astype(np.uint8), L - w
PANO, OX = _pano(); PH, PW = PANO.shape[:2]
def pcam(t):                                                            # パノラマの中のカメラ（まん中 x・まん中 y・寄り）
    e = smooth(seg(t, M['春、'] + 0.1, M['2週間'])); g = seg(t, T_DERU, M['6000キロ'] + 0.4); g = g * g * (3 - 2 * g); u = max(t - M['6000キロ'], 0); return lerp(OX + 960, OX + 1090, e) * (1 - g) + 1500 * g - 40 * u, lerp(537, 500, e) * (1 - g) + 560 * g, lerp(1.02, 1.28, e) * (1 - g) + 1.06 * g
def pan_(t):
    cx, cy, z = pcam(t); cy = min(max(cy, H / 2 / z), PH - H / 2 / z); z = max(z, H / PH); cy = min(max(cy, H / 2 / z), PH - H / 2 / z); A = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]); return cv2.warpAffine(PANO, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101), (lambda x, y: ((x + OX - cx) * z + W / 2, (y - cy) * z + H / 2)), z, (H0 - cy) * z + H / 2
HARU = [((1.0, 1.0, 1.0), (0, 0, 0)), ((0.70, 0.84, 1.04), (4, 0, 22)), ((0.50, 0.36, 0.30), (20, 6, 2)), ((0.88, 0.84, 1.00), (6, 0, 14))]
def ph_(t):                                                             # 何日めぐったか：2週間（木で休む間に2日）・海の上で5日
    a, b = seg(t, M['2週間'] - 0.1, T_DERU), seg(t, M['6000キロ'] - 1.2, T_GATSU + 0.2); return 2.0 * a + 5.0 * b
def toki(im, t):
    p = ph_(t) % 1.0
    if p <= 0: return im, 0.0, None
    i = int(p * 4) % 4; f = p * 4 - int(p * 4); (m0, a0), (m1, a1) = HARU[i], HARU[(i + 1) % 4]; mul = iro_mix(m0, m1, f); return iro(im, mul, iro_mix(a0, a1, f)), max(0.0, -math.cos(2 * math.pi * p)), mul
EDA = [(1050, 349, 0, 0.0, 1), (1190, 347, 3, 0.4, 1), (1330, 344, 1, 0.7, -1), (640, 545, 0, 0.2, 1), (790, 542, 1, 0.55, 1), (960, 540, 0, 0.9, 1), (1130, 542, 3, 0.3, 1)]      # 枝にとまる所（絵の座標）
SHU_E = (880, 351); JUN = [1, 3, 5, 0, 2, 4, 6]; T_TK = [M['春、'] + 0.85 + 0.26 * k for k in JUN]      # 主役のとまる所・仲間が枝に着く時刻（1羽ずつ来て、とまる）
FX2, FW = 1040, 0.80 * W                                                # 飛ぶ群れのまん中・ひろがり
def tomaru(im, t, x, y, s, ph, muki, mul):
    k = (0, 1, 0, 3, 0, 1)[int(t * 0.8 + ph * 6) % 6]; sp = HT[k]; an = TR.ashi(sp)
    if mul: sp = (iro(sp[0], mul), sp[1])
    if muki < 0: sp = flip(sp); an = (sp[0].shape[1] - an[0], an[1])
    put(im, sp, x, y, s, anchor=an, sy=1 + 0.014 * math.sin(t * 4 + ph * 9))
RET = [(-0.02, -10, 1.0, 0.13)] + [(a, b, s, p) for a, b, s, p in ((-0.20, -150, .62, .31), (0.20, 120, .74, .52), (0.27, -190, .56, .77), (-0.30, 130, .58, .05), (0.05, -260, .46, .63), (-0.10, 250, .66, .91), (0.40, -40, .50, .22), (-0.40, -60, .44, .44), (0.13, 285, .52, .70), (0.42, 220, .46, .11), (-0.30, -270, .38, .86))]
def muku(t, i): dx, dy, s, ph = RET[i]; return FX2 + dx * FW + 24 * math.sin(t * 0.7 + 9 * ph), 410 + dy + 16 * math.sin(t * 1.1 + 7 * ph)
def tsuno_umi(t):
    im, P, z, hy = pan_(t); im, nt, mul = toki(im, t)
    if nt > 0.2:
        for k in range(80): x, y = (k * 397 + 30 * t) % W, (k * 211 + k * k * 7) % max(int(hy) - 20, 40); cv2.circle(im, (int(x), int(y)), 1 + (k % 6 == 0), tuple(int(v) for v in np.clip(im[int(y), int(x)] + np.array((110, 116, 120)) * nt, 0, 255)), -1, cv2.LINE_AA)
    p = ph_(t); g = smooth(seg(t, T_DERU, M['6000キロ'] + 0.2))
    if p > 0:
        for k0, c0, r in ((0.0, (206, 240, 255), 54), (0.5, (226, 240, 246), 44)):      # 日と月が、右から左へわたって海へしずむ
            q = ((p % 1.0 - k0 + 0.5) % 1.0) - 0.5
            if abs(q) < 0.27: sx, sy = 960 - 3300 * q, hy - 60 - 420 * math.cos(math.pi * q / 0.52) + 110; m_ = msk_p(t)[:max(int(hy), 1)]; s_ = im[:max(int(hy), 1)]; q_ = s_.copy(); cv2.circle(q_, (int(sx), int(sy)), r, c0, -1, cv2.LINE_AA); s_[m_ < 90] = q_[m_ < 90]
    if t > M['6000キロ'] - 1.5:                                             # 波のきらめき：右へ流れる（手前ほど速い）
        for i in range(26): f = ((i * 37) % 26) / 26.0; y = hy + 24 + (H - hy) * f ** 1.3; x = (i * 523 + (300 + 1300 * f) * t) % (W + 400) - 200; c = tuple(int(v) for v in np.clip(im[min(int(y), H - 1), min(max(int(x), 0), W - 1)] * 1.0 + 26, 0, 255)); cv2.line(im, (int(x), int(y)), (int(x + 50 + 130 * f), int(y)), c, 2 + int(4 * f), cv2.LINE_AA)
    for i, (x, y, k, ph, mk) in enumerate(EDA):                           # 仲間が1羽ずつ来て枝にとまる → 休む → 1羽ずつ発つ
        to = T_DERU - 0.25 + 0.10 * JUN[i]; X, Y = P(x, y); s = 0.52 * z; u = seg(t, T_TK[i] - 1.1, T_TK[i])
        if 0 < u < 1: e = 1 - (1 - u) ** 1.7; haya(im, t, lerp(W + 260 + 40 * i, X - 34 * z, e), lerp(120 + 60 * (i % 4), Y - 66 * z, e) + 46 * math.sin(math.pi * e), 0.60 * z, ph, mul=mul, rot=-14 * seg(u, 0.72, 1))
        elif T_TK[i] <= t < to: tomaru(im, t, X, Y, s, ph, mk, mul)
    if t < T_DERU - 0.3:
        e0 = smooth(seg(t, M['春、'] - 0.6, M['東のつの'] + 0.7)); X, Y = P(*SHU_E)
        if e0 < 1: haya(im, t, lerp(560, X - 34 * z, e0), lerp(400, Y - 66 * z, e0), lerp(520 / HL, 0.60 * z, e0), 0.13, mul=mul)
        else: tomaru(im, t, X, Y, 0.52 * z, 0.6, 1, mul)
    else:
        for i, (dx, dy, s, ph) in sorted(enumerate(RET), key=lambda q: q[1][2]):      # 飛ぶ群れ
            j = i - 1; to = T_DERU - 0.3 if i == 0 else T_DERU - 0.25 + 0.10 * JUN[j] if j < 7 else T_DERU + 0.3 + 0.12 * (j - 7); e = smooth(seg(t, to, to + 1.7)); tx, ty = muku(t, i)
            if t <= to: continue
            X, Y = P(*(SHU_E if i == 0 else EDA[j][:2])) if j < 7 else (W + 300, ty); X, Y = (X - 34 * z, Y - 66 * z) if j < 7 else (X, Y)
            haya(im, t, lerp(X, tx, e), lerp(Y, ty, e) - 70 * math.sin(math.pi * e), lerp(0.60 * z, 1.35 * s, e), ph, rot=-8 * math.sin(math.pi * e), mul=mul)
    def ch(m, P_): sen(m, P_, RM, lerp(0.02, G_T, smooth(seg(t, M['春、'] + 0.2, M['東のつの'] + 0.7))) if t < T_DERU else lerp(G_T, 0.80, seg(t, T_DERU + 0.3, T_GATSU)), w=9)
    if t < M['2週間'] + 0.5: im = mini2(im, C, (52, -6), 62, ch, pop(t, M['春、'] + 0.1, M['2週間'] + 0.4), box=(64, 64, 330, 300))
    elif t > M['6000キロ'] - 0.8: im = mini2(im, C, (76, 16), 44, ch, pop(t, M['6000キロ'] - 0.6, T_GATSU - 0.1), box=(64, 60, 410, 236))
    return im
# ---- 3. ふるさとの湿地 ----
def ana(a, q, y0):                                                       # 幹のあとを、左右の色を横につないで埋める
    b = a.astype(np.float32); 
    for y in range(y0 - 8, a.shape[0]):
        x0, x1 = (1070, 1196); k = np.linspace(0, 1, x1 - x0)[:, None]; b[y, x0:x1] = b[y, x0 - 6:x0].mean(0) * (1 - k) + b[y, x1:x1 + 6].mean(0) * k
    return np.clip(b, 0, 255).astype(np.uint8)
def _ki():                                                              # 木だけの層と、木の無い湿地（木は左から近づいてくるので、別に動かす）
    a = SHI; h, w = a.shape[:2]; m = np.zeros((h, w), np.uint8); y0 = 474; sky = np.median(a[:, 20:600], 1).astype(np.int16)[:, None]; m[:y0] = np.clip((np.abs(a[:y0].astype(np.int16) - sky[:y0]).max(-1) - 9) * 12, 0, 255)
    cv2.fillPoly(m, [np.array([(1126, 440), (1119, 520), (1108, 700), (1101, 800), (1086, 940), (1180, 940), (1172, 820), (1172, 700), (1177, 520), (1181, 440)], np.int32)], 255, cv2.LINE_AA); m = cv2.GaussianBlur(m, (0, 0), 0.7); q = cv2.dilate(m, np.ones((7, 7), np.uint8)); b = cv2.inpaint(a, (q[:, :] > 20).astype(np.uint8) * (np.arange(h)[:, None] >= y0 - 6).astype(np.uint8), 5, cv2.INPAINT_TELEA) if 0 else ana(a, q, y0); k = (q[:y0].astype(np.float32) / 255)[..., None]; b[:y0] = (b[:y0] * (1 - k) + sky[:y0] * k).astype(np.uint8); return m, b
KIM, SHB = _ki()
def ki_noseru(im, t, dx):                                                # 木を、最後の位置から dx（画面のドット）ずらして重ねる
    c = shcam(t); f = lambda a: cv2.warpAffine(cam(a, *c)[0], np.float32([[1, 0, dx], [0, 1, 0]]), (W, H)); w = f(cv2.cvtColor(KIM, cv2.COLOR_GRAY2BGR)); return cv2.add(cv2.multiply(im, 255 - w, scale=1 / 255.0), cv2.multiply(f(SHI), w, scale=1 / 255.0))
_d = (np.abs(cv2.GaussianBlur(SHB, (0, 0), 1).astype(np.int16) - SHB[462].astype(np.int16)[None]).max(-1) > 12).astype(np.uint8); _d[:466] = 0; SHM = cv2.GaussianBlur(np.maximum.accumulate(cv2.medianBlur(_d, 5), 0) * 255, (0, 0), 0.8);      # 遠くの青い丘から下
SU_ = (1392.0, 214.0)                              # 巣の、とまる所（絵の座標）
def shcam(t): e = smooth(seg(t, T_GATSU + 0.5, T_END)); return lerp(960, 1190, e), lerp(540, 400, e), lerp(1.0, 1.45, e)
def shicchi(t): return cam(SHI, *shcam(t))
def kaeru(im, t):
    P, z = shicchi(t)[1:]; e = smooth(seg(t, T_GATSU + 0.1, T_END - 0.75)); x0, y0 = muku(t, 0); X, Y = P(*SU_); k = 0.52
    if t < T_END - 0.75: haya(im, t, lerp(x0, X - 34 * z * k / 0.52, e), lerp(y0, Y - 66 * z, e) - 70 * math.sin(math.pi * e), lerp(1.35, 0.60 * z, e), 0.13, rot=-14 * seg(e, 0.85, 1))      # 巣の上にとまる
    else: tomaru(im, t, X, Y, k * z, 0.0, 1, None)
    return im
def frame(t):
    if t < 1.55:
        k = seg(t, 0.0, 1.05); tt = S9.T_END - 0.03 + t; u = tt - S9.T_UE; im = S9.ue(min(tt, S9.T_END - 0.03)) if t <= 0 else miorosu(S9.UE, 960, max(400 + 14 * u + 60, 482), 1.5, kaku(1 - k), np.repeat(SKYT[None], H, 0))
        if 0 < t < 0.75: S9.zu(im, tt, 960 + 6 * math.sin(tt * 2), 560 + 900 * (t / 0.6) ** 1.8, 1.25, 180, True, 0.2)()
        v = seg(t, 0.7, 1.55)
        if v > 0: a, P, z = sou(t); im = noboru(im, a, msk(SMASK, *scam(t)), v, 700, agaru=0, x0=900)
        if v > 0: P, z = sou(t)[1:]; o = noboru_d(v, 700); P2 = lambda x, y: (P(x, y)[0], P(x, y)[1] + o); oku(im, t, P2, z); kou(im, t, P2, z)
        return im
    if t < T_HARU: return sougen(t)
    if t < T_HARU + 1.55:                                                  # ハヤブサについて見上げる → 空 → 東の角が下から見えてくる
        k, v = seg(t, T_HARU, T_HARU + 0.75), seg(t, T_HARU + 0.6, T_HARU + 1.55); im = miageru(sou(t)[0], k, tuple(float(q) for q in SKY2)); 
        if v > 0: a, P, z, hy = pan_(t); m = msk_p(t); im = noboru(im, a, m, v, 760, x0=20)
        x, y, L = h_shu(t); e0 = smooth(seg(t, M['春、'] - 0.6, M['東のつの'] + 0.9)); P, z = pan_(t)[1:3]; e0 = smooth(seg(t, M['春、'] - 0.6, M['東のつの'] + 0.7)); a, b = P(*SHU_E); a -= 34 * z; b -= 66 * z; haya(im, t, lerp(x, a, e0), lerp(y, b, e0), lerp(L / HL, 0.60 * z, e0), 0.13); return im
    if t < T_GATSU: return tsuno_umi(t)
    if t < T_GATSU + 1.7:                                                  # 海の先に、ふるさとの湿地が見えてきて、左から巣のある木が近づく
        v = seg(t, T_GATSU, T_GATSU + 1.2); im = noboru(umi_dake(t), cam(SHB, *shcam(t))[0], msk(SHM, *shcam(t)), v, 620, x0=300) if v < 1 else cam(SHB, *shcam(t))[0]; g = seg(t, T_GATSU + 0.35, T_GATSU + 1.7); im = ki_noseru(im, t, -2100 * (1 - g) ** 2.2)
        for i, (dx, dy, s, ph) in enumerate(RET[1:], 1): q = seg(t, T_GATSU, T_GATSU + 1.3); haya(im, t, muku(t, i)[0] - 2300 * q ** 1.6 * (0.6 + s), muku(t, i)[1] - 120 * q, 1.35 * s, ph)
        return kaeru(im, t)
    return kaeru(shicchi(t)[0], t)
def umi_dake(t): im = pan_(t)[0]; return toki(im, min(t, T_GATSU + 0.2))[0]
PMASK = sorakesu(PANO[:, OX - 200:], 2)
def msk_p(t):
    cx, cy, z = pcam(t); z = max(z, H / PH); cy = min(max(cy, H / 2 / z), PH - H / 2 / z); return cv2.warpAffine(PMASK, np.float32([[z, 0, W / 2 - (cx - OX + 200) * z], [0, z, H / 2 - cy * z]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
SKYT = np.array(cam(SOU, *scam(1.4))[0][4, 900], np.uint8); SKY2 = PANO[6, OX + 900]
if __name__ == '__main__': run(frame, T_END, 'sj30')
