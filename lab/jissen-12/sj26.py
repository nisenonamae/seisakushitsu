# sj26「夜空のコウモリ」（4-14。2版＝下絵 4-14-1〜6。1版は git の履歴）
# ごみの山の夕暮れ → カメラが見上げると夜空。小鳥（ヨーロッパコマドリ）のすぐ横を並んで飛ぶ → 下の雲の間から大きなコウモリ → 口から音の輪 → 2匹で急降下、下から森がせり上がる → 木のてっぺんの向こうへ
#   → つかまえて抱えこむ → 食べながら低く飛びつづけ、カメラが寄る（かむ・引き抜く・ほおばる。月が動く＝23分）→ 重そうに飛ぶ→ たとえの札 → 近くの幹の前を通りすぎると、すみかの木。根元に羽 → 背中の記録計から音の波 → 木の季節がめぐる（25年）
# 調べた事（2025年の発表資料）：つかまえたのは3分ほど追ったあとの地面の近く。そのまま低く飛びながら23分。要確認：音の波の形・月と星の動く量は説明のための形
from ryo_b import *
M, T_END = narr('sj26')
BAT, KM = bu('sj26_koumori.png'), bu('sj26_koma.png'); YORU = art('sj26_yoru.png')[:936]
def _hana(sp): return TR.hashi(sp)
BH, KH = [_hana(s) for s in BAT], [_hana(s) for s in KM]                  # 鼻先・くちばしの先（この点をそろえて置く）
NB, NK = (0.86, 0.74, 0.70), (0.90, 0.76, 0.74)                           # 夜の色
BATN, KMN = [(iro(s[0], NB, (14, 4, 0)), s[1]) for s in BAT], [(iro(s[0], NK, (12, 4, 0)), s[1]) for s in KM]
T_KAGE, T_NA, T_MAE, T_WA, T_OCHI, T_TSUKAMU, T_HIKUI = M['そこへ'] - 0.1, M['オオヤマ'] - 0.2, M['高い空の'] - 0.2, M['超音波で'] - 0.1, M['真下へ'] - 0.1, M['捕まえる。'] + 0.15, M['そのまま'] + 0.1
T_23, T_JOG, T_KI, T_FUN, T_KEDO, T_SEOU, T_25 = M['23分'] - 0.6, M['ジョギング'] - 0.35, M['手がかり'] - 0.2, M['ふんの'] - 0.1, M['けれど'] - 0.1, M['背負わせた'] - 0.2, M['ここまで'] - 0.1
_r = np.random.RandomState(6); HOSHI = [(_r.uniform(0, W), _r.uniform(0, 760), _r.choice([1, 1, 2]), _r.uniform(0, 6)) for _ in range(120)]
TOP, BOT = np.array((84, 22, 8), np.float32), np.array((186, 100, 92), np.float32); _g = np.linspace(0, 1, H, dtype=np.float32)[:, None] ** 1.3
SORA = np.repeat(np.clip(TOP * (1 - _g) + BOT * _g, 0, 255).astype(np.uint8)[:, None, :], W, axis=1)
BT = [(iro(q[0], (0.92, 0.82, 0.78), (12, 4, 0)), q[1]) for q in bu12('sj26_koumori12.png')]; BTA = soroe(142, 207)      # 羽ばたき12コマ（12月24日のメモ「影と飛んでる動きの両方がおかしい」：前は4コマで、打ち上げでも翼が開いたままだった。本物は、打ち上げのとき手首を曲げて翼をたたむ）
def _nuru(q): return (iro(q[0], (0.90, 0.80, 0.70), (6, 6, 2)), q[1])
# つかまえて食べる絵（12月24日の2度目のメモ「もっとちゃんと捕食してる感じ」）。目の位置をそろえて置く
OSOU = [_nuru(q) for q in masu('sj26_osou12.png', 3, 4)]; OM = [(246, 166), (180, 186), (168, 191), (153, 197), (148, 195), (150, 167), (153, 188), (138, 200), (152, 190), (137, 199), (135, 198), (139, 200)]; OS = [1.22, 1.22, 1.1, 1.1] + [1.0] * 8
KUI = [_nuru(q) for q in masu('sj26_kui4.png', 2, 2)]; KM = (308.0, 252.0); KH_ = 0.36      # 0 口を開ける・1 かみつく・2 羽を引き抜く・3 ほおばってかむ。KH_＝OSOU と頭の大きさをそろえる倍率
TOMA = [(iro(q[0], (0.92, 0.82, 0.78), (12, 4, 0)), q[1]) for q in masu('sj26_tomaru12.png', 3, 4)]
TME = [(131, 190), (132, 128), (139, 96), (156, 69), (157, 56), (131, 49), (106, 47), (106, 47), (134, 41), (138, 39), (138, 38), (136, 38)]; TAS = {5: (50, 232), 6: (52, 249), 7: (52, 257), 8: (88, 270), 9: (92, 270), 10: (92, 275), 11: (94, 275)}
def tsuki(im, x, y, r=46):
    gl = im[max(int(y) - 130, 0):int(y) + 130, max(int(x) - 130, 0):int(x) + 130]; lay = gl.copy(); cv2.circle(lay, (int(x) - max(int(x) - 130, 0), int(y) - max(int(y) - 130, 0)), 118, (236, 214, 200), -1, cv2.LINE_AA); gl[:] = cv2.addWeighted(gl, 0.86, lay, 0.14, 0)
    cv2.circle(im, (int(x), int(y)), int(r), (222, 240, 246), -1, cv2.LINE_AA)
    for dx, dy, q in ((-15, -11, 12), (13, 6, 8), (-6, 19, 6)): cv2.circle(im, (int(x + dx), int(y + dy)), q, (200, 218, 226), -1, cv2.LINE_AA)
def hoshi(im, t, dx=0.0, dy=0.0, ymax=760):
    for x, y, r, p in HOSHI:
        yy = (y + dy) % 900
        if yy < ymax: cv2.circle(im, (int((x + dx) % W), int(yy)), int(r), tuple(int(v) for v in np.array((226, 206, 190)) * (0.62 + 0.38 * math.sin(t * 2 + p))), -1, cv2.LINE_AA)
KC, KK = (156, 104, 92), (148, 97, 85)                                    # 夜の雲：月の光が上に、影が下に
UMI = [(_r.uniform(0, 3000), y, s) for y, s in ((800, 1.1), (830, 1.4), (870, 1.6), (820, 1.2), (900, 2.0), (930, 2.3), (980, 2.7), (960, 2.4), (1030, 3.0), (1010, 2.8), (1060, 3.3))]
def yozora(t, vy=0.0, sita=0.0, tk=True, mae=None):
    im = SORA.copy(); hoshi(im, t, 6 * t, -vy * 0.03); tsuki(im, 1560, 170) if tk else None
    for x, y, s in ((400, 330, 0.7), (1500, 480, 0.9), (2300, 250, 0.6)): kumo(im, (x + 46 * s * t) % 2700 - 350, y - vy * 0.5, s, (140, 82, 70), (124, 68, 56))
    for x, y, s in sorted(UMI, key=lambda q: q[1]):
        if mae is not None and y > 940: mae(im); mae = None                 # 雲の海の奥と手前の間に、下から上がってくるコウモリを描く
        f = (y - 760) / 300.0; c = tuple(lerp(a, b, f) for a, b in zip((168, 104, 90), KC)); kumo(im, (x + (50 + 150 * f) * t) % 3400 - 700, y + sita - vy * (0.7 + f), s, c, KK)   # 足もとの雲の海（手前ほど速い）
    return im
# ---- 小鳥 ----
HKO = [0, 1, 2, 3]
def koma(im, t, x, y, sc, ph=0.0, rot=0.0, hz=6.5, usui=0.0):
    p = (t * hz + ph) % 1.0; k = HKO[int(p * 4)]; put(im, KMN[k], x, y - 10 * sc * math.sin(2 * math.pi * p), sc, anchor=KH[k], rot=rot, **({'tint': ((150, 92, 78), usui)} if usui else {}))
TORI_ = [(-60, 0, 0.62, 0.0), (330, -170, 0.40, 0.3), (-330, -120, 0.34, 0.55), (610, -30, 0.36, 0.8), (-340, 235, 0.42, 0.15), (-520, 170, 0.28, 0.4), (760, -210, 0.25, 0.65), (-150, -260, 0.24, 0.9), (-560, -60, 0.30, 0.25)]
def mure(im, t):
    m = smooth(seg(t, T_MAE, T_MAE + 1.6)); w = smooth(seg(t, T_WA, T_OCHI))      # コウモリが来ると、まん中の1羽だけが残る（ほかは散っていく）
    for i, (dx, dy, s, ph) in sorted(enumerate(TORI_), key=lambda q: q[1][2]):
        if i == 0: continue
        g = smooth(seg(t, T_MAE - 0.3 + 0.12 * i, T_MAE + 1.8 + 0.1 * i)); x = 880 + dx + 1500 * (1 - smooth(seg(t, 0.55 + 0.05 * i, 2.3 + 0.05 * i))) + 26 * math.sin(t * 0.7 + i) - 1500 * g * (0.6 + s); y = 420 + dy + 16 * math.sin(t * 1.1 + i * 2) - 320 * g * (1 if dy < 0 else -0.4)
        if x > -260: koma(im, t, x, y, s, ph, rot=4 * math.sin(t * 0.9 + i), usui=0.55 * max(0, 0.4 - s) / 0.4)
def nigeru(t):                                                          # 主役の小鳥の位置（夜空のあいだ）
    m = smooth(seg(t, T_MAE, T_MAE + 1.6)); return lerp(820, 420, m) + 1300 * (1 - smooth(seg(t, 0.5, 2.0))) - 230 * smooth(seg(t, T_KAGE, T_NA + 0.6)) * (1 - m) + 14 * math.sin(t * 0.8), lerp(420, 330, m) - 70 * smooth(seg(t, T_KAGE, T_NA + 0.6)) * (1 - m) + 12 * math.sin(t * 1.3) + 46 * smooth(seg(t, T_WA, T_OCHI)) * math.sin((t - T_WA) * 6)
# ---- コウモリ ----
def bat(im, t, x, y, sc, hz=5.4, rot=0.0, kuchi=False, ph=0.0, kage=0.0):
    p = (t * hz + ph) % 1.0; k = int(p * 12) % 12; sp = BT[k]; dy = -13 * sc * math.sin(2 * math.pi * (p - 0.12))      # 打ちおろしで体が持ち上がり、打ち上げで少し沈む
    if kage > 0: sp = (cv2.addWeighted(sp[0], 1 - kage, np.full_like(sp[0], (84, 40, 34)), kage, 0), sp[1])
    put(im, sp, x, y + dy, sc * 1.22, anchor=BTA[k], rot=rot + 3 * math.sin(2 * math.pi * p))
def bat_pos(t):                                                         # 雲の切れ間の遠くから、大きくまわりこみながら上がってくる
    u = seg(t, T_KAGE - 0.3, T_NA + 0.9); e = smooth(u); m = smooth(seg(t, T_MAE, T_MAE + 1.8)); w = smooth(seg(t, T_WA, T_OCHI)); x = lerp(1560, 930, e) + 110 * math.sin(math.pi * u); y = lerp(1130, 690, 1 - (1 - u) ** 1.7)
    return lerp(x, 960 - 130 * w, m) + 12 * math.sin(t * 0.9), y - 110 * m - 60 * w + 12 * math.sin(t * 1.2), lerp(0.42, 1.12, e) - 0.05 * m
def osou(im, k, x, y, sc, rot=0.0): put(im, OSOU[k], x, y, sc * OS[k], anchor=OM[k], rot=rot)      # x,y＝目
FLAP = [7, 11, 8, 8, 10, 9]                                             # 抱えたまま羽ばたく（上げる → 打ちおろす → 上げる）
def kakaete(im, t, x, y, sc, hz=3.3, rot=0.0):
    p = (t * hz) % 1.0; k = FLAP[int(p * 6)]; osou(im, k, x, y - 20 * sc * math.sin(2 * math.pi * (p - 0.2)), sc, rot + 2.5 * math.sin(2 * math.pi * p))
_yy, _xx = np.mgrid[0:470, 0:836].astype(np.float32); G_AGO = np.exp(-((_xx - 290) ** 2 / (2 * 62 ** 2) + (_yy - 245) ** 2 / (2 * 34 ** 2))); G_KAO = np.exp(-((_xx - 320) ** 2 / (2 * 95 ** 2) + (_yy - 220) ** 2 / (2 * 80 ** 2)))
def kui(im, t, x, y, sc, u, rot=0.0):
    """近くで見た食べる姿。u＝食べ始めてからの秒。かみつく → ぐいぐい引く → 羽が抜ける → ほおばってかむ → また口を開ける（2.7秒で1回り）"""
    c = u % 2.7; k, dx, dy, G = 1, 0.0, 0.0, G_KAO
    if c < 0.75: q = math.sin(c * 26); dx, dy = 5 * q, -5 * abs(q); rot += 1.6 * q                           # 頭をふって引く
    elif c < 1.15: k = 2; e = seg(c, 0.75, 0.9); dy = -9 * e; rot -= 2.5 * math.sin(math.pi * seg(c, 0.75, 1.15))
    elif c < 2.5: k = 3; dy = 8 * math.sin((c - 1.15) * 20); G = G_AGO                                        # あごが上下に動く
    else: k = 0; dy = 7 * seg(c, 2.5, 2.7)
    a, m = KUI[k]; mx, my = _xx - dx * G, _yy - dy * G; a = cv2.remap(a, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); m = cv2.remap(m, mx, my, cv2.INTER_LINEAR)
    put(im, (a, m), x, y, sc, anchor=KM, rot=rot)
# ---- 超音波（12月24日のメモ「もっと現実と同じ感じに」）：短い声を1発ずつ、口から前へしぼって出す（離れるほど弱い）→ 鳥に当たると弱いこだまが広がって返る → 近づくほど間隔が詰まり、最後は連発（ひろがりも大きい）----
V_OTO = 1500.0
def _koe():
    L = []; t = T_WA
    while t < T_TSUKAMU - 0.12: L.append(t); q = seg(t, T_WA, T_TSUKAMU - 0.65); t += lerp(0.40, 0.085, q ** 0.8) if q < 1 else 0.034
    return L
KOE = _koe()
def oto(im, t, kuchi, ko):
    """kuchi(t), ko(t)＝その時刻の口・小鳥の位置（画面）"""
    m = np.zeros((H, W), np.uint8); e_ = np.zeros((H, W), np.uint8)
    for t0 in KOE:
        a = t - t0
        if a < 0 or a > 1.1: continue
        x, y = kuchi(t0); tx, ty = ko(t0); L = math.hypot(tx - x, ty - y); th = math.degrees(math.atan2(ty - y, tx - x)); b = seg(t0, T_TSUKAMU - 0.75, T_TSUKAMU - 0.5); ha = lerp(25, 42, b); r0 = 26 + V_OTO * a; ta = max(L - 60, 40) / V_OTO; n = 1 if b > 0.3 else 3
        for j in range(n):                                              # 1発は、細い波が数本まとまった束
            r = r0 - 19 * j; g = 235 * (1 - 0.22 * j) / (1 + r / 520.0) * (1 if r < L * 1.5 else max(0, 1 - (r - L * 1.5) / 200.0))
            if r > 12 and g > 8:
                for f_, w_ in ((1.0, 0.35), (0.72, 0.6), (0.42, 1.0)): cv2.ellipse(m, (int(x), int(y)), (int(r), int(r)), th, -ha * f_, ha * f_, int(g * w_), 7 if j == 0 else 5, cv2.LINE_AA)      # まん中ほど強い
        if a > ta:                                                      # こだま：小鳥から、まわりへ弱く
            cx, cy = ko(t0 + ta); r = 46 + V_OTO * 0.8 * (a - ta); g = 190 / (1 + r / 170.0) * max(0, 1 - r / (L * 1.1 + 60))
            if g > 6: cv2.ellipse(e_, (int(cx), int(cy)), (int(r), int(r)), th + 180, -75, 75, int(g), 3, cv2.LINE_AA)
    for q, c in ((m, (150, 232, 250)), (e_, (120, 176, 255))):
        ys = np.where(q.max(1) > 0)[0]
        if len(ys): y0, y1 = ys[0], ys[-1] + 1; w = cv2.merge([q[y0:y1]] * 3); s_ = im[y0:y1]; s_[:] = cv2.add(cv2.multiply(s_, 255 - w, scale=1 / 255.0), cv2.multiply(np.full_like(s_, c), w, scale=1 / 255.0))
    return im
def kuchi_t(t): x, y, s = bat_pos(t); return x - 88 * s, y - 8 * s
def ko_t(t): x, y = nigeru(t); return x + 110, y + 20
def takai(t):
    if t > T_KAGE - 0.3: x, y, s = bat_pos(t)
    dete = T_NA - 0.35; kg = 1 - smooth(seg(t, dete - 0.5, T_NA + 0.5))       # はじめは暗い影、月明かりの中へ出ると色が見える
    im = yozora(t, mae=(lambda q: bat(q, t, x, y, s, hz=6.0, rot=-9 * kg, kage=0.85 * kg)) if T_KAGE - 0.3 < t < dete else None)
    mure(im, t); kx, ky = nigeru(t); koma(im, t, kx, ky, 0.62)
    if t >= dete: bat(im, t, x, y, s, hz=5.4 + 0.6 * kg, rot=-9 * kg, kage=0.85 * kg)
    if t > T_WA: im = oto(im, t, kuchi_t, ko_t)
    return im
# ---- 急降下 → 森 ----
YMASK = sorakesu(YORU, tol=1); CX0 = 1150
def mori_bg(t):                                                         # 森の上（ゆっくり横へ）
    u = t - T_OCHI; z = 1.28; im, P, z = cam(YORU, CX0 - 24 * u, 560, z); return im
def mori_mask(t): return cam(cv2.cvtColor(YMASK, cv2.COLOR_GRAY2BGR), CX0 - 24 * (t - T_OCHI), 560, 1.28)[0][..., 0]
_q = np.random.RandomState(31); KI = [(i * 520 + _q.uniform(-90, 90), _q.uniform(0, 70), _q.uniform(0.85, 1.35), [(_q.uniform(-210, 210), _q.uniform(-60, 40), _q.uniform(80, 150)) for _ in range(7)]) for i in range(14)]
def temae(im, t, dy=0.0):                                               # いちばん手前の木のてっぺん（速く流れる。月の光のふち）
    for i in range(18):                                                 # 木と木の間もふさぐ（奥の物が切れて見えないように）
        xx = (i * 130 + 760 * (t - T_OCHI)) % 2340 - 200; cv2.circle(im, (int(xx), int(1078 + dy + 14 * (i % 3))), 104, (40, 30, 8), -1, cv2.LINE_AA)
    if 1080 + dy < H: cv2.rectangle(im, (0, int(1080 + dy)), (W, H), (40, 30, 8), -1)
    for x, y, s, cs in KI:
        xx = (x + 760 * (t - T_OCHI)) % 7280 - 700
        if xx > W + 500: continue
        for col, oy in (((104, 112, 56), 0), ((40, 30, 8), 13)):
            for a, b, r in cs: cv2.circle(im, (int(xx + a * s + (0 if oy == 0 else 7)), int(1010 + y + b * s + oy + dy)), int(r * s), col, -1, cv2.LINE_AA)
        cv2.rectangle(im, (int(xx - 200 * s), int(1010 + y + dy)), (int(xx + 200 * s), H), (40, 30, 8), -1) if 1010 + y + dy < H else None
HANE_ = [(_q.uniform(0, 1), _q.uniform(0, 6), _q.uniform(0.7, 1.2)) for _ in range(9)]
def hane(im, x, y, s, a, col=(170, 196, 214)):                            # 小さな羽1枚
    c, n = math.cos(a), math.sin(a); P = lambda p, q: (int(x + (p * c - q * n) * s), int(y + (p * n + q * c) * s))
    cv2.fillPoly(im, [np.array([P(-26, 0), P(-12, -8), P(10, -8), P(24, 0), P(10, 7), P(-12, 7)], np.int32)], col, cv2.LINE_AA); cv2.line(im, P(-36, 0), P(20, 0), tuple(int(v * 0.72) for v in col), max(int(2 * s), 1), cv2.LINE_AA)
SZ, T_AT = 1.5, T_TSUKAMU - 0.42                                            # つかまえた後の大きさ／襲うコマの始まり
AT = [0.0, 0.10, 0.20, 0.28, 0.36, 0.45, 0.62, 0.74, 0.86, 0.96, 1.06, 1.16, 1.26]
def ochi_e(t): return smooth(seg(t, T_OCHI, T_OCHI + 0.42)), seg(t, T_OCHI + 0.3, T_AT)
def ochi_bat(t):                                                        # 急降下するコウモリの目・小鳥のくちばし（最後は襲うコマの1番目にぴったり合う）
    bx, by, bs = bat_pos(T_OCHI); kx, ky = nigeru(T_OCHI); e, g = ochi_e(t); w = math.sin(math.pi * g) * math.sin((t - T_OCHI) * 9)
    X, Y = lerp(lerp(bx, 1010, e), 960, g), lerp(lerp(by, 230, e), 400, g ** 1.5); x, y = lerp(lerp(kx, 640, e), 960 - 218 * SZ * 1.22, g) + 70 * w, lerp(lerp(ky, 640, e), 400 + 74 * SZ * 1.22, g) + 26 * w; return X + 40 * w, Y, x, y, bs
def ochiru(t):
    k = seg(t, T_OCHI, T_AT); vy = 2600 * k ** 1.7; f = seg(t, T_OCHI + 0.25, T_AT); bk = yozora(t, vy, tk=False); mk = smooth(k)
    im = noboru(bk, mori_bg(t), mori_mask(t), f, 900) if f > 0 else bk
    tsuki(im, lerp(1560, 1600, mk), lerp(170, 218, mk), 45); e, g = ochi_e(t)
    for i in range(12):                                                 # 落ちる速さの線
        q = (t * 2.6 + i * 0.37) % 1.0; xx = (i * 173 + 60) % W; yy = H * 1.2 - q * H * 1.5; a = 0.5 * e * (1 - f); c = tuple(int(v) for v in np.array((190, 130, 116)) * a + np.array((120, 60, 50)) * (1 - a))
        if a > 0.05: cv2.line(im, (xx, int(yy)), (xx, int(yy + 150)), c, 3, cv2.LINE_AA)
    if t < T_AT:
        X, Y, x, y, bs = ochi_bat(t); j = 4 + int((t * 11) % 4) if g < 0.55 else int((t * 9) % 4); put(im, KMN[j], x, y, lerp(0.62, 0.68, g), anchor=KH[j], rot=16 * e * (1 - g) + 9 * math.sin((t - T_OCHI) * 9) * (1 - g))
        b = 5 if (t * 5) % 1 < 0.45 and g < 0.6 else 4; put(im, BATN[b], X - 52, Y + 22, bs * lerp(1.0, 0.95, g), anchor=BH[b], rot=14 * e * (1 - g)); im = oto(im, t, lambda q: kuchi_t(q) if q < T_OCHI else (lambda v: (v[0] - 60, v[1] + 34))(ochi_bat(min(q, T_AT))), lambda q: ko_t(q) if q < T_OCHI else (lambda v: (v[2] + 90, v[3]))(ochi_bat(min(q, T_AT))))
    temae(im, t, 520 * (1 - smooth(seg(t, T_OCHI + 0.45, T_AT)))); return im
def h_pos(t):                                                           # 抱えて飛ぶコウモリの目の位置と大きさ：つかまえた重みで沈み、引き起こす → 寄る → 引いて、重そうに → 札のために左へ
    u = seg(t, T_AT, T_AT + 1.5); x, y = lerp(960, 800, smooth(u)), 400 + 60 * smooth(seg(t, T_AT, T_AT + 0.5)) + 150 * math.sin(math.pi * seg(t, T_AT + 0.35, T_AT + 1.6)); n = smooth(seg(t, T_YORU, T_YORU + 1.1)); m = smooth(seg(t, T_HIKU, T_HIKU + 1.1)); j = smooth(seg(t, T_JOG - 0.3, T_JOG + 0.4)) * (1 - smooth(seg(t, T_KI - 0.9, T_KI)))
    s = lerp(lerp(SZ, 4.3, n), 1.35, m) - 0.25 * j; om = math.sin((t - T_HIKU) * 2.1); return lerp(lerp(x, 700, n), 800, m) - 400 * j + 18 * math.sin(t * 0.7), lerp(lerp(y, 420, n), 500, m) + 12 * math.sin(t * 1.15) + 70 * m * (1 - 0.6 * j) * om, s, n * (1 - m)
T_YORU, T_HIKU = T_HIKUI + 0.95, M['相手は'] - 0.55
def hikuku(t, fuda=True):
    x, y, s, n = h_pos(t); z = 1.28 * (1 + 0.42 * n); u = t - T_OCHI; im = cam(YORU, CX0 - 24 * u, 560 - 40 * n, z)[0]; g = smooth(seg(t, T_YORU, M['相手は'] + 0.4)); hoshi(im, t, -700 * g, 0, int(330 + 60 * n)); tsuki(im, 1600 - 900 * g, 250 - 130 * math.sin(math.pi * (0.25 + 0.5 * g)) + 60, 44 * (1 + 0.42 * n))      # 月が空をわたる＝時間がたつ
    a = t - T_AT
    if a < AT[-1]: k = max(i for i in range(12) if a >= AT[i]); osou(im, k, x, y, SZ, rot=-6 * math.sin(math.pi * seg(a, 0.5, 1.5)))
    elif s < 2.3: kakaete(im, t, x, y, s, hz=3.3 if t < T_HIKU else 3.8, rot=(5 * math.cos((t - T_HIKU) * 2.1) if t > T_HIKU else 0))
    else: kui(im, t, x + 6 * math.sin(t * 2.3), y + 10 * math.sin(t * 1.7), s * KH_, t - T_YORU - 0.35, rot=2.0 * math.sin(t * 1.1))
    for i, (dx, sz) in enumerate(((0, 1.0), (60, 0.8))):                    # つかまえた瞬間の羽は2枚だけ
        q = a - 0.42 - 0.08 * i
        if 0 < q < 1.6: hane(im, 700 + dx + 900 * q, 640 - 120 * math.sin(min(q * 2.2, 1.57)) + 210 * q * q, sz, i + 2.4 * math.sin(q * 5))
    temae(im, t, 300 * n); return im
# ---- たとえの札 ----
if os.path.exists(AI + 'sj26_tatoe.png'): _t = bu('sj26_tatoe.png'); HITO, SHIKA = _t[:4], _t[4:]
else: HITO = SHIKA = None
def tatoe(im, t):
    a = smooth(seg(t, T_JOG, T_JOG + 0.32)) * (1 - smooth(seg(t, T_KI - 0.95, T_KI - 0.65)))
    if a <= 0 or HITO is None: return im
    x0, y0, x1, y1 = 900, 170, 1840, 790; w, h = x1 - x0, y1 - y0; p = np.zeros((h, w, 3), np.uint8); p[:] = (196, 222, 246); g = 470; u = t - T_JOG
    cv2.circle(p, (760, 150), 62, (170, 206, 250), -1, cv2.LINE_AA)
    for i in range(6): x = ((i * 260 + 60 * u) % 1500) - 200; cv2.ellipse(p, (int(x), g), (210, 90 + 30 * (i % 3)), 0, 180, 360, (164, 206, 208), -1, cv2.LINE_AA)
    cv2.rectangle(p, (0, g), (w, h), (112, 176, 146), -1)
    for i in range(9): x = ((i * 170 + 420 * u) % 1400) - 200; cv2.line(p, (int(x), g + 66 + 22 * (i % 3)), (int(x + 70), g + 66 + 22 * (i % 3)), (92, 154, 124), 7, cv2.LINE_AA)
    k = int(u * 9); q = smooth(seg(t, T_JOG + 0.2, M['手がかり'] - 1.0)); sh = SHIKA[k % 4]; hi = HITO[k % 4]
    for sp, x, ss in ((sh, lerp(250, 300, q), 0.95), (hi, lerp(700, 610, q), 1.05)): fx, fy = sp[0].shape[1] / 2.0, sp[0].shape[0]; cv2.ellipse(p, (int(x), g + 44), (int(fx * ss * 0.8), 9), 0, 0, 360, (92, 154, 124), -1, cv2.LINE_AA); put(p, sp, x, g + 42 - 12 * abs(math.sin(u * 9 * math.pi / 2)), ss, anchor=(fx, fy))
    lay = im.copy(); cv2.rectangle(lay, (x0 - 9, y0 - 9), (x1 + 9, y1 + 9), (250, 246, 240), -1, cv2.LINE_AA); lay[y0:y1, x0:x1] = p; return TS.pon(im, lay, (x0 - 9, y0 - 9, x1 + 9, y1 + 9), a)
# ---- すみかの木 ----
ANA = art('sj26_ana.png')[:936]; HOLE = (658.0, 548.0); FOOT = (612.0, 556.0); TS_ = 0.77
_s = BAT[6]; _o = _s[0].copy(); _hh, _ww = _o.shape[:2]                       # 記録計をしょっていない姿（箱とひもを、背中の毛の色でぬる）
_m = (np.abs(_o.astype(int) - np.array((78, 78, 74))).sum(-1) < 90) | ((_o.max(-1).astype(int) - _o.min(-1)) < 26); _m[:int(_hh * .2)] = 0; _m[int(_hh * .42):] = 0; _m[:, :int(_ww * .44)] = 0; _m[:, int(_ww * .80):] = 0; _m = cv2.dilate(_m.astype(np.uint8), np.ones((9, 9), np.uint8)); _o[_m > 0] = np.median(_o[int(_hh * .45):int(_hh * .6), int(_ww * .42):int(_ww * .6)].reshape(-1, 3), 0)
NASHI, ARI = (iro(_o, NB, (14, 4, 0)), _s[1]), BATN[6]
_h = cv2.cvtColor(ANA, cv2.COLOR_BGR2HSV); HA_ = ((_h[..., 0] > 92) & (_h[..., 0] < 112) & (_h[..., 1] < 165) & (_h[..., 1] > 70) & (_h[..., 2] < 125)).astype(np.uint8); HA_[245:] = 0; HA_ = cv2.GaussianBlur(cv2.morphologyEx(HA_ * 255, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), (0, 0), 1.0)   # 手前の葉
KISETSU = [(1.0, 1.0, 1.0), (0.9, 1.5, 0.95), (0.42, 1.15, 2.6), (0.50, 0.80, 1.9)]     # いま・若葉・黄色・赤茶
def ana_e(t):
    if t < T_25: return ANA
    c = (t - T_25) * 2.2; i = int(c) % 4; f = smooth(min((c - int(c)) * 1.6, 1.0)); e = 1 - smooth(seg(t, T_END - 0.45, T_END)); mul = iro_mix(KISETSU[i], KISETSU[(i + 1) % 4], f); mul = iro_mix((1, 1, 1), mul, e)
    w = (HA_.astype(np.float32) / 255)[..., None]; return (ANA * (1 - w) + iro(ANA, mul) * w).astype(np.uint8)
KAME = [(T_KI - 0.5, 1150, 470, 1.22), (T_KI + 1.5, 800, 440, 1.75), (T_FUN + 0.1, 800, 440, 1.75), (T_FUN + 1.3, 800, 800, 1.75), (T_KEDO, 800, 800, 1.75), (T_KEDO + 1.6, 1180, 380, 1.45), (T_SEOU - 1.0, 1180, 380, 1.45), (T_SEOU + 0.7, 860, 430, 2.35), (T_25 - 0.1, 860, 430, 2.35), (T_25 + 1.3, 960, 540, 1.0)]
def kame(t):
    for (t0, *a), (t1, *b) in zip(KAME, KAME[1:]):
        if t < t1: u = smooth(seg(t, t0, t1)); return [lerp(p, q, u) for p, q in zip(a, b)]
    return KAME[-1][1:]
OTI = [(_q.uniform(560, 900), _q.uniform(985, 1035), _q.uniform(0, 6), 0.32 * i) for i in range(3)]
BSC, T_TOMA1, T_TOMA2 = 0.61, T_KI + 1.05, T_SEOU - 0.45                  # 飛ぶ姿の倍率（頭の大きさが、止まる姿と同じになる）／幹に着く時刻
TOMAK = TOMA
if os.path.exists(AI + 'sj26_tomaru12k.png'): TOMAK = [(iro(q[0], (0.92, 0.82, 0.78), (12, 4, 0)), q[1]) for q in masu('sj26_tomaru12k.png', 3, 4)]
def suwaru(im, P, z, t, T): put(im, T[11], *P(*FOOT), TS_ * z, anchor=TAS[11], sy=1 + 0.012 * math.sin(t * 5))
TK = [-0.50, -0.42, -0.33, -0.23, -0.12, 0.0, 0.11, 0.21, 0.31, 0.41, 0.51, 0.70]      # 12コマの時刻（着く瞬間＝0）
def tomaru(im, P, z, t, t1, frm, T, s0=None, D=1.6):                              # 飛んでくる → 体を起こして翼でブレーキ → 足と手のつめで幹をつかむ → 引きよせて翼をたたむ
    u = t - t1; E = (FOOT[0] + 81 * TS_, FOOT[1] - 183 * TS_); q = seg(t, t1 - D, t1); e = 1 - (1 - q) ** 1.8; x, y = lerp(frm[0], E[0], e), lerp(frm[1], E[1], e) + 70 * math.sin(math.pi * e)      # 目の位置。最後は下から上がって速さを殺す
    if u < TK[0]: k = int(t * 5.4 * 12) % 12; put(im, BT[k], *P(x + 28 * BSC, y + 50 * BSC - 8), lerp(s0 or BSC, BSC, smooth(min(q * 1.45, 1))) * z, anchor=BTA[k], rot=-4)
    elif u < TK[5]: k = max(i for i in range(5) if u >= TK[i]); put(im, T[k], *P(x, y), TS_ * z, anchor=TME[k])
    elif u < 1.0: k = max(i for i in range(12) if u >= TK[i]); put(im, T[k], *P(*FOOT), TS_ * z, anchor=TAS[k], rot=(1.6 * math.sin((u - 0.5) * 22) if k == 10 else 0))
    else: suwaru(im, P, z, t, T)
def ki(t):
    im, P, z = cam(ana_e(t), *kame(t)); T_DE = T_KEDO + 0.5
    for x, y, ph, d in OTI:                                                 # 穴から羽が落ちて、根元に残る
        q = t - T_FUN - 0.2 - d
        if q <= 0: continue
        u = min(q / 1.5, 1); xx = lerp(HOLE[0], x, u) + 60 * math.sin(u * 7 + ph) * (1 - u); yy = lerp(HOLE[1] - 60, y, u ** 1.2); hane(im, *P(xx, yy), 1.0 * z * 0.75, ph + 2.4 * math.sin(u * 5) * (1 - u) + 0.2)
    if t < T_KI + 2.6: tomaru(im, P, z, t, T_TOMA1, (1500, 400), TOMA)
    elif t < T_DE: suwaru(im, P, z, t, TOMA)
    elif t < T_DE + 0.36: k = (8, 7, 6, 5)[int((t - T_DE) / 0.09)]; put(im, TOMA[k], *P(*FOOT), TS_ * z, anchor=TAS[k])      # 翼を広げて、幹からはなれる
    elif t < T_DE + 1.5: u = seg(t, T_DE + 0.36, T_DE + 1.5); x, y = lerp(FOOT[0] + 90, 1560, u), lerp(FOOT[1] - 120, 200, u) + 50 * math.sin(math.pi * u); _k = int(t * 5.4 * 12) % 12; sp = BT[_k]; an = BTA[_k]; q = 0.8 * u; sp = (cv2.addWeighted(sp[0], 1 - q, np.full_like(sp[0], (80, 30, 18)), q, 0), sp[1]); put(im, flip(sp), *P(x, y), lerp(BSC, 0.26, u ** 1.4) * z, anchor=(sp[0].shape[1] - an[0], an[1]), rot=16)   # 暗い空へ飛び去る
    elif t > T_TOMA2 - 1.15: tomaru(im, P, z, t, T_TOMA2, (1560, 230), TOMAK, 0.30, 1.15)
    if T_SEOU + 0.9 < t < T_25 + 0.3:                                       # 背中の記録計から、残っていた音が波になって出てくる
        out = 1 - smooth(seg(t, T_25 - 0.1, T_25 + 0.3)); lx, ly = P(FOOT[0] + 43, FOOT[1] - 140); b = 0.5 + 0.5 * math.sin(t * 9); cv2.circle(im, (int(lx), int(ly)), int(5 + 3 * b), (120, 236, 250), -1, cv2.LINE_AA)
        for j, (t0, col, f, amp) in enumerate(((M['追いつめる'], (150, 226, 246), 0.30, 74), (M['鳥の声'], (120, 176, 250), 0.095, 58), (M['かむ音'], (190, 180, 226), 0.05, 66))):
            g = smooth(seg(t, t0 - 0.15, t0 + 0.45)) * out
            if g <= 0.06: continue
            y0 = 260 + 215 * j; xs = np.arange(1010, 1010 + int(800 * g) + 6, 5); xx = xs - 1010; ph = t * 7
            env = (np.exp(-((xx % 200) - 100.0) ** 2 / (2 * (16 + 30 * (1 - xx / 800.0)) ** 2)) if j == 0 else np.exp(-((xx % 270) - 120.0) ** 2 / 3600.0) if j == 1 else (np.sin(xx * 0.045 + ph * 0.6) > 0.25) * 0.8 + 0.06) * np.clip(xx / 50.0, 0, 1) * np.clip((800 - xx) / 60.0, 0, 1)
            ys = y0 + amp * env * np.sin(xx * f + ph * (1 + j)); cv2.polylines(im, [np.stack([xs, ys], 1).astype(np.int32)], False, col, 6, cv2.LINE_AA)
    return im
def frame(t):
    if t < 2.2:
        k = smooth(seg(t, 0.55, 2.0)); im = takai(t) if k > 0 else None
        if k < 1: import sj25 as S5; d = miageru(S5.gomi(S5.T_END - 0.03), seg(t, 0, 1.0), (118, 62, 62)); im = d if im is None else cv2.addWeighted(d, 1 - k, im, k, 0)     # 夕空がそのまま夜へ
        return im
    if t < T_OCHI: return takai(t)
    if t < T_AT: return ochiru(t)
    u = nuke_u(t, T_KI - 0.1, 0.42)
    if t < T_KI - 0.1: return miki_nuke(tatoe(hikuku(t), t), u)
    return miki_nuke(ki(t), u)
if __name__ == '__main__': run(frame, T_END, 'sj26')
