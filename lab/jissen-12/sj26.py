# sj26「夜空のコウモリ」（4-14。2版＝下絵 4-14-1〜6。1版は git の履歴）
# ごみの山の夕暮れ → カメラが見上げると夜空。小鳥（ヨーロッパコマドリ）のすぐ横を並んで飛ぶ → 下の雲の間から大きなコウモリ → 口から音の輪 → 2匹で急降下、下から森がせり上がる → 木のてっぺんの向こうへ（つかまえる所は見せない・羽だけ）
#   → 森のすぐ上を、食べながら低く飛びつづける（月と星が動く＝23分）→ たとえの札 → 近くの幹の前を通りすぎると、すみかの木。根元に羽 → 背中の記録計から音の波 → 木の季節がめぐる（25年）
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
# 食べながら飛ぶ姿（12月24日のメモ「羽だけだとわかりにくい」）：後ろ足の間の膜を前へ折って袋にし、そこに小鳥を抱えて食べる（発表資料の推定のとおり）。口をつける12コマと、顔を上げてかむ12コマは、翼と体の位置が同じ
def _nuru(q): return (iro(q[0], (0.90, 0.80, 0.70), (6, 6, 2)), q[1])
TABE = [_nuru(q) for q in bu12('sj26_taberu12.png')]; TBA = soroe(172, 200); KAMU = [_nuru(q) for q in bu12('sj26_kamu12.png')]; KMA = soroe(172, 200)
def tsuki(im, x, y, r=46):
    gl = im[max(int(y) - 130, 0):int(y) + 130, max(int(x) - 130, 0):int(x) + 130]; lay = gl.copy(); cv2.circle(lay, (int(x) - max(int(x) - 130, 0), int(y) - max(int(y) - 130, 0)), 118, (236, 214, 200), -1, cv2.LINE_AA); gl[:] = cv2.addWeighted(gl, 0.86, lay, 0.14, 0)
    cv2.circle(im, (int(x), int(y)), r, (222, 240, 246), -1, cv2.LINE_AA)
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
def bat_taberu(im, t, x, y, sc, hz=4.6, rot=0.0):
    """x,y＝体のまん中。1.5秒かじって、1.7秒かむ、をくり返す。入れかえは翼が同じコマのときだけ"""
    c = t * hz; k = int((c % 1.0) * 12) % 12; b = (math.floor(c) / hz - T_HIKUI) % 3.2; kamu = b > 1.5; sp, an = (KAMU[k], KMA[k]) if kamu else (TABE[k], TBA[k]); g = 0 if kamu else 5 * sc * math.sin(t * 14)      # かじるときは体が小さくゆれる
    put(im, sp, x, y - 11 * sc * math.sin(2 * math.pi * ((c % 1.0) - 0.12)) + g * 0.5, sc, anchor=an, rot=rot + 2 * math.sin(2 * math.pi * (c % 1.0)) + 0.3 * g)
def wa_oto(im, t, x, y, tx, ty):                                          # 音の輪：口から小鳥へ
    th = math.degrees(math.atan2(ty - y, tx - x)); L = math.hypot(tx - x, ty - y)
    for j in range(4):
        q = ((t - T_WA) * 1.9 - j * 0.25)
        if q < 0: continue
        q %= 1.0; r = 40 + (L * 1.05) * q; a = (1 - q) ** 0.7 * min(q * 8, 1); lay = im.copy(); cv2.ellipse(lay, (int(x), int(y)), (int(r), int(r)), th, -17, 17, (150, 226, 246), int(5 + 5 * (1 - q)), cv2.LINE_AA); im = cv2.addWeighted(im, 1 - a, lay, a, 0)
    return im
def takai(t):
    if t > T_KAGE - 0.3: x, y, s = bat_pos(t)
    dete = T_NA - 0.35; kg = 1 - smooth(seg(t, dete - 0.5, T_NA + 0.5))       # はじめは暗い影、月明かりの中へ出ると色が見える
    im = yozora(t, mae=(lambda q: bat(q, t, x, y, s, hz=6.0, rot=-9 * kg, kage=0.85 * kg)) if T_KAGE - 0.3 < t < dete else None)
    mure(im, t); kx, ky = nigeru(t); koma(im, t, kx, ky, 0.62)
    if t >= dete: bat(im, t, x, y, s, hz=5.4 + 0.6 * kg, rot=-9 * kg, kage=0.85 * kg)
    if t > T_WA: im = wa_oto(im, t, x - 10, y + 10, kx + 250, ky + 30)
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
def ochiru(t):
    k = seg(t, T_OCHI, T_TSUKAMU + 0.1); vy = 2600 * k ** 1.7; f = seg(t, T_OCHI + 0.42, T_TSUKAMU + 0.25); bk = yozora(t, vy, tk=False); mk = smooth(k)
    im = noboru(bk, mori_bg(t), mori_mask(t), f, 900) if f > 0 else bk
    tsuki(im, lerp(1560, 1600, mk), lerp(170, 218, mk), 45)
    kx, ky = nigeru(T_OCHI); bx, by, bs = bat_pos(T_OCHI); e = smooth(seg(t, T_OCHI, T_OCHI + 0.45)); g = seg(t, T_OCHI + 0.75, T_TSUKAMU) ** 1.6
    if t < T_TSUKAMU + 0.05:
        x = lerp(kx, 760, e) + 60 * math.sin((t - T_OCHI) * 9) * e; y = lerp(ky, 620, e) + 560 * g; j = 4 + int((t * 9) % 4); put(im, KMN[j], x, y, 0.62 * lerp(1, 0.8, g), anchor=KH[j], rot=16 * e + 9 * math.sin((t - T_OCHI) * 9))
        X, Y = lerp(bx, 860, e), lerp(by, 300, e) + 60 * seg(t, T_OCHI + 0.5, T_TSUKAMU) + 760 * g; b = 4 if (t * 5) % 1 < 0.45 else 5; put(im, BATN[b], X + 40 * math.sin((t - T_OCHI) * 9 - 0.8) * e, Y, bs * lerp(1, 0.82, g), anchor=BH[b], rot=14 * e)
        for i in range(12):                                                 # 落ちる速さの線
            q = (t * 2.6 + i * 0.37) % 1.0; xx = (i * 173 + 60) % W; yy = H * 1.2 - q * H * 1.5; lay_a = 0.5 * e * (1 - f); c = tuple(int(v) for v in np.array((190, 130, 116)) * lay_a + np.array((120, 60, 50)) * (1 - lay_a))
            if lay_a > 0.05: cv2.line(im, (xx, int(yy)), (xx, int(yy + 150)), c, 3, cv2.LINE_AA)
    temae(im, t, 520 * (1 - smooth(seg(t, T_OCHI + 0.7, T_TSUKAMU))) - 150 * math.sin(math.pi * seg(t, T_TSUKAMU - 0.5, T_HIKUI + 0.5))); return im
def hikuku(t, fuda=True):
    im = mori_bg(t); g = smooth(seg(t, T_23, M['相手は'])); tsuki(im, 1600 - 900 * g, 250 - 130 * math.sin(math.pi * (0.25 + 0.5 * g)) + 60, 44)   # 月が空をわたる＝時間がたつ
    hoshi(im, t, -700 * g, 0, 330); n = smooth(seg(t, T_HIKUI - 0.15, T_HIKUI + 0.9)); m = smooth(seg(t, M['相手は'] - 0.3, M['相手は'] + 1.2)); j = smooth(seg(t, T_JOG - 0.3, T_JOG + 0.4)) * (1 - smooth(seg(t, T_KI - 0.9, T_KI)))
    x, y, s = lerp(960, 860, n) - 20 * m - 390 * j + 26 * math.sin(t * 0.7), lerp(1130, 500, n) + 16 * math.sin(t * 1.15), 1.75 + 0.45 * m - 0.75 * j      # 食べているのが見えるように、前より大きく
    for i, (a, ph, sz) in enumerate(HANE_):                                 # 羽だけが、ときどき後ろへ舞う
        q = ((t - T_HIKUI) * 0.34 + a) % 1.0; t0 = t - q / 0.34
        if i % 2 == 0 and t0 > T_HIKUI + 0.2 and t0 < T_JOG: hane(im, x - 60 * s + 1500 * q, y + 90 * s + 330 * q ** 1.3 + 34 * math.sin(q * 11 + ph), 0.8 * sz, 0.8 * math.sin(q * 9 + ph))
    if T_TSUKAMU < t < T_TSUKAMU + 2.2:                                     # つかまえた所から、羽がぱっと
        q = t - T_TSUKAMU
        for i, (a, ph, sz) in enumerate(HANE_): hane(im, 800 + (a - 0.5) * 520 * min(q * 2, 1) + 260 * q, 900 - 330 * math.sin(min(q * 1.3, 1.57)) * (0.6 + 0.5 * sz) + 120 * q * q, 0.9 * sz, ph + 2 * q)
    bat_taberu(im, t, x, y, s, rot=3 * math.sin(t * 0.8) - 10 * (1 - n)); temae(im, t, -150 * math.sin(math.pi * seg(t, T_TSUKAMU - 0.5, T_HIKUI + 0.5))); return im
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
ANA = art('sj26_ana.png')[:936]; HOLE = (658.0, 548.0)
_s = BAT[6]; _o = _s[0].copy(); _hh, _ww = _o.shape[:2]                       # 記録計をしょっていない姿（箱とひもを、背中の毛の色でぬる）
_m = (np.abs(_o.astype(int) - np.array((78, 78, 74))).sum(-1) < 90) | ((_o.max(-1).astype(int) - _o.min(-1)) < 26); _m[:int(_hh * .2)] = 0; _m[int(_hh * .42):] = 0; _m[:, :int(_ww * .44)] = 0; _m[:, int(_ww * .80):] = 0; _m = cv2.dilate(_m.astype(np.uint8), np.ones((9, 9), np.uint8)); _o[_m > 0] = np.median(_o[int(_hh * .45):int(_hh * .6), int(_ww * .42):int(_ww * .6)].reshape(-1, 3), 0)
NASHI, ARI = (iro(_o, NB, (14, 4, 0)), _s[1]), BATN[6]; FT6 = TR.ashi(_s)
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
OTI = [(_q.uniform(560, 900), _q.uniform(985, 1035), _q.uniform(0, 6), 0.32 * i) for i in range(6)]
def ki(t):
    im, P, z = cam(ana_e(t), *kame(t)); T_DE, T_MODORU = T_KEDO + 0.5, T_SEOU - 0.75
    for x, y, ph, d in OTI:                                                 # 穴から羽が落ちて、根元に残る
        q = t - T_FUN - 0.2 - d
        if q <= 0: continue
        u = min(q / 1.5, 1); xx = lerp(HOLE[0], x, u) + 60 * math.sin(u * 7 + ph) * (1 - u); yy = lerp(HOLE[1] - 60, y, u ** 1.2); hane(im, *P(xx, yy), 1.0 * z * 0.75, ph + 2.4 * math.sin(u * 5) * (1 - u) + 0.2)
    def suwaru(sp): put(im, sp, *P(*HOLE), 0.60 * z, anchor=FT6, sy=1 + 0.014 * math.sin(t * 5))
    def tobu_(u, x0, y0, s0, dark=0.0):
        e = smooth(u); x, y = lerp(x0, HOLE[0] - 70, e), lerp(y0, HOLE[1] - 110, e) - 70 * math.sin(math.pi * u); return (*P(x, y), lerp(s0, 0.5, e) * z)
    if t < T_KI + 1.45: x, y, s = tobu_(seg(t, T_KI - 0.5, T_KI + 1.45), 1500, 420, 0.75); bat(im, t, x, y, s, hz=5.4)
    elif t < T_DE: suwaru(NASHI)
    elif t < T_DE + 1.5: u = seg(t, T_DE, T_DE + 1.5); x, y = lerp(HOLE[0] - 40, 1500, u), lerp(HOLE[1] - 90, 210, u ** 0.8); _k = int(t * 5.4 * 12) % 12; sp = BT[_k]; an = BTA[_k]; sp = (cv2.addWeighted(sp[0], 1 - 0.8 * u, np.full_like(sp[0], (80, 30, 18)), 0.8 * u, 0), sp[1]); put(im, flip(sp), *P(x, y), lerp(0.6, 0.2, u) * z, anchor=(sp[0].shape[1] - an[0], an[1]), rot=16)   # 暗い空へ飛び去る
    elif T_MODORU < t < T_MODORU + 1.2: x, y, s = tobu_(seg(t, T_MODORU, T_MODORU + 1.2), 1650, 160, 0.3); bat(im, t, x, y, s, hz=5.4)
    elif t >= T_MODORU + 1.2: suwaru(ARI)
    if T_SEOU + 0.9 < t < T_25 + 0.3:                                       # 背中の記録計から、残っていた音が波になって出てくる
        out = 1 - smooth(seg(t, T_25 - 0.1, T_25 + 0.3)); lx, ly = P(HOLE[0] + 6, HOLE[1] - 148); b = 0.5 + 0.5 * math.sin(t * 9); cv2.circle(im, (int(lx), int(ly)), int(5 + 3 * b), (120, 236, 250), -1, cv2.LINE_AA)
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
    if t < T_TSUKAMU + 0.28: return ochiru(t)
    u = nuke_u(t, T_KI - 0.1, 0.42)
    if t < T_KI - 0.1: return miki_nuke(tatoe(hikuku(t), t), u)
    return miki_nuke(ki(t), u)
if __name__ == '__main__': run(frame, T_END, 'sj26')
