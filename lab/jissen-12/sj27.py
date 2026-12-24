# sj27「アマツバメ（降りない鳥）」（4-15。2版＝下絵 4-15-1〜5。1版は git の履歴）
# コウモリの木に朝が来る → カメラが見上げると、コウノトリが横切る。ついて行くと夜明けのドイツ → 村の屋根の巣へ降りる → 鎌の形の鳥が何度もかすめる → その1羽にカメラが乗りかえる
#   → 鳥は画面のまん中のまま、下の景色だけが村 → 雲 → アフリカの森に変わる → 昼・夕・夜・朝がめぐる（10か月）→ 村へ戻る。巣で休むコウノトリの上を、暮れる空へ昇っていく
# 食べ物（飛びながら、空を飛ぶ・漂う小さな虫とクモをとる）は apus-apus.com・Rothamsted 2024 で確かめた。10か月の 99% 以上は Hedenström 2016
from ryo_b import *
M, T_END = narr('sj27'); ASA, AFR, YANE = art('sj27_asa.png')[:936], art('sj27_afurika.png')[:936], None; YANE, SU_MAE = yane_e()      # 巣は、実物の形（枝を積んだ厚い台）に描き直した（12月24日のメモ）
HB, KATA = masu('sj27_habataki12.png', 3, 4), masu('sj27_katamuki12.png', 3, 4); AG = masu('sj27_ageru8.png', 2, 4); HAB = [(HB[i], (54.0, 190.0)) for i in range(8)] + [(a, (54.0, 292.0)) for a in AG]; KS = 0.68; KA, HA = (54.0, 190.0), (54.0, 190.0)      # 羽ばたく12コマ・体を傾けて曲がる12コマ（同じ鳥・同じ体つき）
T_YANE, T_KAMA, T_NORI, T_KUMO, T_MUSHI, _, T_10, T_MODO, T_YASUMU = M['コウノトリが巣'] - 0.35, M['鎌の形'] - 0.1, M['アマツバメ'] + 0.1, M['アフリカで'] - 0.15, M['食べるのも'] - 0.1, None, M['10か月'] - 0.2, M['ここまで'] - 0.1, M['この鳥は休む'] - 0.1
AMASK, YMASK = sorakesu(ASA), sorakesu(YANE)
def men(m, *a): return cam(cv2.cvtColor(m, cv2.COLOR_GRAY2BGR), *a)[0][..., 0]
PAT = [(5, 1.45, 1), (3, 1.0, 0), (6, 1.8, -1), (4, 1.2, 1), (3, 1.5, -1), (5, 1.1, 0)]; PHZ = 5.6; PT = sum(n / PHZ + g for n, g, _ in PAT)      # 本物のアマツバメ：速く何回か打つ → 翼を張ってすべり、体を傾けて曲がる → また打つ。（打つ回数・すべる秒・傾く向き）
def sugata(t, ph=0.0):                                                  # → (絵, 基準の点, 上下 -1〜1, 傾き)
    c = (t + ph * 7.31) % PT
    for n, g, mk in PAT:
        a = n / PHZ
        if c < a: q = c / a; p = c * PHZ % 1.0; return (*HAB[int(p * 16) % 16], 1 - 2 * smooth(q) - 0.22 * math.sin(2 * math.pi * p), -3.5 * math.sin(math.pi * q))      # 打つと上がる
        c -= a
        if c < g:
            q = c / g; b = math.sin(math.pi * q); k = 0 if mk == 0 else int(round(5 * b)) if mk > 0 else (0, 11, 9, 10)[int(round(3 * b))]; return KATA[k], KA, -1 + 2 * smooth(q), 3.0 * b      # すべると、ゆっくり下がる
        c -= g
def ama(im, t, x, y, sc, bank=None, rot=0.0, muki=1, ph=0.0, mul=None):       # x,y＝くちばしの先。bank＝体の傾き 0〜1（決めないときは、打ってはすべる）
    if bank is None: sp, an, dy, rr = sugata(t, ph)
    else: sp, an, dy, rr = KATA[int(round(5 * min(max(bank, 0), 1)))], KA, 0.0, 0.0
    sc = sc * KS; y = y + 34 * sc * dy; rot = rot + rr
    if mul: sp = (iro(sp[0], mul), sp[1])
    if muki < 0: sp = flip(sp); an = (sp[0].shape[1] - an[0], an[1]); rot = -rot
    put(im, sp, x, y, sc, anchor=an, rot=rot)
# ---- 1. 朝 → ドイツ ----
def ki_asa(t):
    import sj26 as S6
    im = S6.frame(S6.T_END - 0.03); k = smooth(seg(t, 0, 0.7)); return iro(im, iro_mix((1, 1, 1), (1.35, 1.5, 1.62), k), (26 * k, 24 * k, 34 * k))
ATOP = tuple(float(v) for v in ASA[4].mean(0)); ABOT = tuple(float(v) for v in ASA[500, 700:900].mean(0))
def asa_cam(t): u = seg(t, 0.2, T_YANE + 0.9); return lerp(1210, 712, u), lerp(520, 600, u), 1.35      # 左へ飛ぶコウノトリの真横を、カメラも左へ進む（奥へは寄らない。12月24日のメモ「横に飛んでるのに奥に飛んでる」）
_q = np.random.RandomState(12); KI_ = [(i * 460 + _q.uniform(-80, 80), _q.uniform(0, 60), _q.uniform(0.8, 1.25), [(_q.uniform(-200, 200), _q.uniform(-60, 40), _q.uniform(80, 145)) for _ in range(7)]) for i in range(10)]
def temae(im, t):                                                       # いちばん手前の森のてっぺん（いちばん速く、右へ流れる）
    dy = 420 * smooth(seg(t, T_YANE - 0.2, T_YANE + 0.5))
    for x, y, s, cs in KI_:
        xx = (x + 1050 * t) % 4600 - 500
        if xx > W + 450: continue
        for col, o in (((66, 104, 70), 0), ((36, 58, 32), 12)):
            for a, b, r in cs: cv2.circle(im, (int(xx + a * s + o * 0.5), int(1030 + y + b * s + o + dy)), int(r * s), col, -1, cv2.LINE_AA)
    return im
def _fuchi():                                                          # すみかの木の、左のふち（絵の座標・横1920）を絵の色から取る
    import sj26 as S6
    a = cv2.resize(S6.ANA, (1920, 1080)).astype(int); m = (a[..., 2] > a[..., 0] + 4); L = []
    for y in range(240, 900, 20): xs = np.where(np.convolve(m[y, :900], np.ones(40), 'valid') > 38)[0]; L.append((xs[0] if len(xs) else 280, y))
    x = np.convolve(np.pad([p[0] for p in L], 3, 'edge'), np.ones(7) / 7, 'valid'); L = [(px + 9, p[1]) for px, p in zip(x, L)]; x0 = L[0][0]; return np.array([(x0 + 0.0011 * (240 - y) ** 2 * 0.9, y) for y in range(-60, 240, 20)] + L, np.float32)
FUCHI = _fuchi()
def tobi(t):                                                            # 朝の木 → カメラが左へ進むと、幹が右へ流れて、その左から朝のドイツが見えてくる
    if t > 1.35: return temae(cam(ASA, *asa_cam(t))[0], t)
    a = ki_asa(t); e = smooth(seg(t, 0, 0.42)); p = seg(t, 0.30, 1.32); cx, cy, z = lerp(960, 895, e) - 1240 * (0.35 * p + 0.65 * p * p), lerp(540, 400, e), lerp(1.0, 1.62, e); A = np.float32([[z, 0, 960 - cx * z], [0, z, 540 - cy * z]]); f = cv2.warpAffine(a, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if p <= 0: return f
    im = temae(cam(ASA, *asa_cam(t))[0], t); q = FUCHI * z + np.float32([A[0, 2], A[1, 2]]); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.vstack([q, [(9000, 3000), (9000, -900)]]).astype(np.int32)], 255, cv2.LINE_AA); w = cv2.merge([m] * 3); return cv2.add(cv2.multiply(im, 255 - w, scale=1 / 255.0), cv2.multiply(f, w, scale=1 / 255.0))
SK = 0.62; T_CHAKU = T_YANE + 0.15; P0 = (1050.0, 300.0)                 # 降り始める時刻と、その時のくちばしの先
def kou_tobu(im, t):                                                    # コウノトリ：右から入って、羽ばたいてはすべり、村へ近づく（画面の中での動きは小さく、景色のほうが流れる）
    e = smooth(seg(t, 0.40, 1.7)); d = smooth(seg(t, 1.7, T_CHAKU)); f = lerp(FT * 0.62, FC * SK, d); x, y = lerp(lerp(2250, 700, e), P0[0], d) + 14 * math.sin(t * 1.3) * (1 - d), lerp(lerp(470, 390, e), P0[1], d) + 16 * math.sin(t * 1.9) * (1 - d)
    HK.draw(im, x, y, f, t, hz=2.5, k=None if t < T_CHAKU - 0.35 else 4, utsu=(3, 1.2) if t > 1.3 else None, rot=2 * math.sin(t * 1.3))
# ---- 2. 村の屋根 ----
def nest_kou(im, t, P, z, mul=None, t0=0.0, yasumu=False):                # 巣の上のしぐさ（本物：着くと頭を背中までそらしてくちばしを鳴らす・しゃがんで枝を直す・すわる）
    u = t - t0; k, rot = 0, 0.0
    if yasumu: k = 0 if u < 0.25 else 1 if u < 0.4 else 4 if u < 2.2 else 5
    elif u < 0.35: k = 0
    elif u < 1.35: k = (6, 7, 7, 6, 7, 7)[int((u - 0.35) * 6)]; rot = 1.5 * math.sin(u * 45)
    elif u < 1.55: k = 0
    else: c = (u - 1.55) % 3.4; k = 1 if c < 0.13 else 2 if c < 1.0 else 3 if c < 1.8 else 1 if c < 1.95 else 0; rot = 2 * math.sin(u * 9) if k == 2 else 0
    shigusa8(im, *P(*NEST), SK * z, k, 1, mul, sy=1 + 0.009 * math.sin(t * 4), rot=rot)
MAI = [(0.0, 430, 150, 0.62, 1), (0.5, 250, 110, 0.44, -1), (1.1, 330, 190, 0.52, 1), (1.7, 160, 90, 0.34, -1), (2.3, 380, 130, 0.40, 1), (0.8, 210, 160, 0.36, 1)]
def yokeru(x, y, s):                                                    # コウノトリと巣をよけて、上を回りこむ（12月24日のメモ「コウノトリとアマツバメがかぶる」）。体の下のはしが、コウノトリの頭より上に来るように
    w = math.exp(-((x - NEST[0]) / 420.0) ** 2); lim = 395 - 150 * s; return y - max(0.0, y - lim) * min(1.0, 1.35 * w)
def mau(im, t, t0, n=6):                                                # 屋根のまわりを鳴き交わしながら群れで飛び回る（速い）。右から左へ、折り返しては戻る
    for i, (ph, y, am, s, mk) in enumerate(MAI[:n]):
        per = 1.9 + 0.23 * i; q = ((t - t0) / per + ph * 0.7) % 2.0
        if t - t0 < ph * 0.6: continue
        m = 1 if q < 1 else -1; u = q % 1.0; x = lerp(2250, -330, u) if m > 0 else lerp(-330, 2250, u); yy = y + am * math.sin(u * math.pi * (1.3 + 0.3 * i) + i) * 0.7; dy = am * math.cos(u * math.pi * (1.3 + 0.3 * i) + i) * math.pi * 1.3 / 2580 * 0.7
        yy = yokeru(x + 60 * m, yy, s * 1.15)
        if t > T_KAMA + 1.5: hx, hy, _ = shu(t); w = math.exp(-((x - hx - 60) / 330.0) ** 2) * smooth(seg(t, T_KAMA + 1.5, T_KAMA + 1.8)); yy = lerp(yy, 490 + 24 * i, w * smooth(seg(x, 860, 1040)) if x < 1040 else w)      # 主役の1羽のまわりでは、下をくぐる
        b = math.sin(math.pi * seg((u + 0.13 * i) % 0.7, 0.34, 0.66)); ama(im, t, x, yy, s * 1.15, b if b > 0.02 else None, rot=-math.degrees(math.atan(dy)) * (1 if m > 0 else 1) * 1.0, muki=m, ph=ph)
def yane(t, cx=960, cy=540, z=1.0): return cam(YANE, cx, cy, z)
def shu(t):                                                             # 主役のアマツバメ（画面の座標・大きさ）：右奥からかすめて来て、画面のまん中に落ち着く
    u = seg(t, T_KAMA + 1.55, T_NORI + 0.45); e = 1 - (1 - u) ** 2.2; v = smooth(seg(t, T_NORI + 0.75, T_NORI + 2.1)); return lerp(2500, lerp(1110, 720, v), e) + 16 * math.sin(t * 0.9), lerp(90, lerp(285, 430, v), e) + 14 * math.sin(t * 1.3), lerp(0.7, 1.18, smooth(u))
def mura(t):
    k = seg(t, T_NORI + 0.3, T_NORI + 1.5); im, P, z = yane(t)
    d = seg(t, T_YANE, T_YANE + 0.9)
    if t > T_CHAKU + 1.6: nest_kou(im, t, P, z, None, T_CHAKU + 1.6)
    if t > T_KAMA: mau(im, t, T_KAMA, 6)
    if d < 1: im = noboru(temae(cam(ASA, *asa_cam(t))[0], t), im, men(YMASK, 960, 540, 1.0), d, 900)
    if t < T_CHAKU: kou_tobu(im, t)
    elif t <= T_CHAKU + 1.6: chakuchi(im, NEST[0], NEST[1], SK, t - T_CHAKU, P0)
    return miageru(im, k, SORA_T) if k > 0 else im
SORA_T = (236, 176, 128); YTOP = YANE[2].astype(np.float32).mean(0)
# ---- 3. 空の旅 ----
_r = np.random.RandomState(5); KU = [(_r.uniform(0, 3000), _r.uniform(60, 900), _r.uniform(0.5, 1.7)) for _ in range(12)]
def nagare(im, t, v=1.0, col=(252, 246, 238), kg=(238, 222, 206), n=12, ymax=1e9):
    for x, y, s in KU[:n]:
        if y < ymax: kumo(im, (x + (180 + 420 * s) * v * t) % 3100 - 500, y, s, col, kg)
    return im
def sora1(t, kumo_=True):
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None]; c = np.array(SORA_T, np.float32) * (1 - 0.5 * g) + YTOP * (0.5 * g); im = np.repeat(np.clip(c, 0, 255).astype(np.uint8)[:, None, :], W, axis=1)
    if not kumo_: return im
    o = 1150 * (1 - smooth(seg(t, T_NORI + 0.7, T_NORI + 2.1)))              # 昇っていくので、雲は上から見えてくる
    for x, y, s in KU: kumo(im, (x + (180 + 420 * s) * t) % 3100 - 500, y - o, s, (252, 246, 238), (238, 222, 206))
    return im
HARU = [((1.0, 1.0, 1.0), (0, 0, 0)), ((0.62, 0.80, 1.06), (0, 0, 26)), ((0.42, 0.26, 0.20), (22, 6, 2)), ((0.86, 0.82, 1.02), (6, 0, 16))]        # 昼・夕・夜・朝
def meguri(t): u = seg(t, T_10, T_MODO); return 4.0 * (0.25 * u + 0.75 * u * u * (3 - 2 * u)) if u > 0 else 0.0                                  # 昼と夜が何回めぐったか
def acam(t): c = chikaku(t); return 1150 - 26 * (t - T_KUMO), lerp(560, 470, c), lerp(1.24, 1.62, c)
def afurika(t, kumo_=True):
    im, P, z = cam(AFR, *acam(t)); ph = meguri(t) % 1.0
    if ph > 0:
        i = int(ph * 4) % 4; f = ph * 4 - int(ph * 4); (m0, a0), (m1, a1) = HARU[i], HARU[(i + 1) % 4]; im = iro(im, iro_mix(m0, m1, f), iro_mix(a0, a1, f)); nt = max(0.0, -math.cos(2 * math.pi * ph)); hy = P(0, 540)[1]
        if nt > 0.25:
            for k in range(70): x, y = (k * 397 + 40 * t) % W, (k * 211) % int(hy - 60); cv2.circle(im, (int(x), int(y)), 1 + k % 2, tuple(int(v) for v in np.array((230, 214, 200)) * nt), -1, cv2.LINE_AA)
    for k0, c0, r in ((0.0, (206, 240, 255), 60), (0.5, (226, 240, 246), 48)):                                                                     # 日と月が、右から左へ何度もわたる
        q = ((ph - k0 + 0.5) % 1.0) - 0.5
        if t > T_10 - 0.1 and abs(q) < 0.26: cv2.circle(im, (int(960 - 3700 * q), int(560 - 440 * math.cos(math.pi * q / 0.52))), r, c0, -1, cv2.LINE_AA)
    kc = np.zeros((1, 1, 3), np.uint8); kc[:] = (252, 246, 238); kg = np.zeros((1, 1, 3), np.uint8); kg[:] = (238, 222, 206)                 # 雲は太陽・月の手前（色は時刻に合わせる）
    if ph > 0: kc, kg = [iro(q, iro_mix(m0, m1, f), iro_mix(a0, a1, f)) for q in (kc, kg)]
    if kumo_: nagare(im, t, 1.0, tuple(int(v) for v in kc[0, 0]), tuple(int(v) for v in kg[0, 0]), n=5, ymax=330)
    return im, ph
# ---- 空の上の食べ物：虫とクモが風に漂い、口を開けて飛びこんでくる ----
T_YORI, T_HIKI = M['風に乗って'] - 0.55, T_10 - 0.45                      # 寄りはじめ・引きはじめ
KUCHI = masu('sj27_kuchi4.png', 2, 2); KK, KM = 0.45, (182.0, 226.0)      # 近くで見た姿（0 閉じる・1 半分・2 いっぱい・3 のどがふくらむ）。KK＝遠くの姿と体の長さをそろえる倍率
MU = masu('sj27_mushi.png', 2, 4)
def mushi(im, t, x, y, s, i, rot=0.0):                                    # i：0 羽アリ・1 ハエ・2 甲虫・3 糸で風に乗るクモ
    k = 2 * i + (int(t * (22 if i < 3 else 2.2) + i) % 2); a = MU[k]; put(im, a, x, y, s, anchor=(a[0].shape[1] / 2, a[0].shape[0] / 2), rot=rot)
_q = np.random.RandomState(4); TADA = [(_q.uniform(0, 1), _q.uniform(60, 1000), _q.uniform(0.11, 0.25), (0, 3, 1, 0, 2, 3)[i % 6], _q.uniform(0, 6)) for i in range(22)]
TORU = [(M['羽虫'] - 0.05, 0, -90), (M['小さなクモ'] + 0.35, 3, 40), (M['飛びながら'] + 0.30, 1, -50), (M['大きな口'] + 0.12, 0, 60), (M['大きな口'] + 0.75, 2, -30)]      # 口に入る時刻・何を・どの高さから
def kuchi_k(t):                                                          # 口：虫が来ると開き、入ると閉じる。最後は、のどがふくらむ
    for a, i, dy in TORU:
        d = t - a
        if -0.34 < d < -0.22 or 0.05 < d < 0.13: return 1
        if -0.22 <= d <= 0.05: return 2
    return 3 if t > TORU[-1][0] else 0
def chikaku(t): return smooth(seg(t, T_YORI, T_YORI + 1.0)) * (1 - smooth(seg(t, T_HIKI, T_HIKI + 0.9)))
_sk = AFR[:, int(AFR.shape[1] * 0.52)].astype(np.int16)[:, None]; FMASK = np.clip(np.abs(AFR.astype(np.int16) - _sk).max(-1) * 14, 0, 255).astype(np.uint8); FMASK[int(AFR.shape[0] * 0.507):] = 255      # 地面と、絵の中の入道雲（どちらも一緒にせり上がる）
T_M0 = T_MODO - 0.95; SORA_A = tuple(float(v) for v in YTOP * 0.97)
def tabi(t, tori=True):
    k = seg(t, T_KUMO - 0.35, T_KUMO + 1.0)                                 # 空だけ → 下からアフリカの森がせり上がる（空の雲は上へ流れて出ていく）
    if k <= 0: im, ph = sora1(t), 0.0
    elif k < 1:
        fr, ph = afurika(t, False); im = noboru(sora1(t), fr, cam(cv2.cvtColor(FMASK, cv2.COLOR_GRAY2BGR), *acam(t))[0][..., 0], k, 620, agaru=1100, x0=760); o = noboru_d(k, 620)
        for x, y, s in KU[:5]:
            if y < 330: kumo(im, (x + (180 + 420 * s) * t) % 3100 - 500, y + o, s, (252, 246, 238), (238, 222, 206))
    else: im, ph = afurika(t)
    if t > T_M0: im = miageru(im, seg(t, T_M0, T_M0 + 0.85), SORA_A)          # 帰り道：アマツバメを追って空を見上げる
    if not tori: return im
    x, y, s = shu(t); nt = max(0.0, -math.cos(2 * math.pi * ph)) if ph else 0.0; mul = iro_mix((1, 1, 1), (1.5, 1.2, 1.1), nt) if nt > 0.02 else None
    _w = smooth(seg(t, T_NORI + 1.5, T_NORI + 3.0)); x += 26 * _w * math.sin(t * 0.6); y += 22 * _w * math.sin(t * 0.83 + 1); c = chikaku(t); s = lerp(s * 1.12, 3.0, c); x, y = lerp(x, 760, c), lerp(y, 500, c)
    if c > 0:                                                               # 漂う虫とクモ：寄るほど大きく、鳥へ向かって流れてくる
        for a, yy, sz, i, p in TADA:
            v = 0.14 + 1.1 * sz; q = (t * v + a) % 1.25 - 0.12; near = 0.35 + 0.65 * c; mushi(im, t, W * q, 540 + (yy - 540) * lerp(0.6, 1.0, c) + 16 * math.sin(t * 1.7 + p), sz * near, i, rot=10 * math.sin(t * 1.3 + p)) if sz * near > 0.05 and t > T_YORI + 0.1 * p else None
    if s > 2.0:
        k = kuchi_k(t); nz = next(((dy, t - a) for a, i, dy in TORU if -0.9 < t - a < 0.35), None); yy = y; rot = 1.8 * math.sin(t * 1.1)
        for a, i, dy in TORU: q = math.exp(-((t - a) / 0.42) ** 2); yy += 0.55 * dy * q; rot += (6 if dy > 0 else -6) * math.exp(-((t - a + 0.22) / 0.26) ** 2)      # 虫のほうへ、体ごと向きを変える
        sc = s * KK; mx, my = x + 46 * sc, yy + 34 * sc
        put(im, KUCHI[k], x, yy, sc, anchor=KM, rot=rot, sy=1 + 0.012 * math.sin(t * 6))
        for a, i, dy in TORU:                                               # 口に入る虫（前から来て、口の中で消える）
            d = t - a
            if -1.0 < d < 0.03: q = (d + 1.0) / 1.0; mushi(im, t, lerp(-120, mx, q), lerp(500 + 2.0 * dy, my, q ** 1.3), lerp(0.46, 0.33, q) * (1 if d < -0.05 else max(0.2, 1 - (d + 0.05) / 0.08)), i, rot=8 * math.sin(t * 3 + a))
    else: ama(im, t, x, y, s, rot=2 * math.sin(t * 1.1), mul=mul)
    return im
# ---- 4. 村へ戻る ----
YORU_ = (0.70, 0.60, 0.72)
T_RAKU, T_AGE = T_MODO + 1.25, T_YASUMU - 0.35                             # コウノトリが巣にすわる／カメラがアマツバメを追って見上げる
YSORA = (122, 58, 46)
def vcam(t): return lerp(1150, 800, seg(t, T_M0 + 0.7, T_END)), 560, 1.25  # 左へ飛ぶアマツバメと一緒に、カメラも左へ（村は右へ流れる）
TOMO = [(430, 150, 0.46, 0.9), (1330, 210, 0.58, 0.35), (1180, 640, 0.50, 1.3), (1610, 420, 0.40, 0.7)]      # 一緒に飛ぶ仲間：画面の位置・大きさ・入ってくる遅れ
def yozora_(im, t):                                                      # 暮れた空の星（右へゆっくり流れる）
    g = smooth(seg(t, T_AGE + 0.6, T_AGE + 1.9))
    if g > 0.02:
        for k in range(110):
            x, y = (k * 397 + 46 * t) % W, (k * 211 + k * k * 7) % 1000; b = (0.55 + 0.45 * math.sin(t * 2 + k)) * g; cv2.circle(im, (int(x), int(y)), 1 + (k % 5 == 0), tuple(int(v) for v in np.clip(im[int(y), int(x)] + np.array((120, 130, 140)) * b, 0, 255)), -1, cv2.LINE_AA)
    return im
def yozora_ue(t): return yozora_(np.repeat(SORA_Y[:, None, :], W, 1).copy(), t)
def mure(im, t, saru=0.0):                                               # 主役と仲間。みんな左を向いて左へ飛ぶ（saru＝左上へ飛び去る 0〜）
    k = smooth(seg(t, T_MODO + 0.4, T_YASUMU + 0.6)); mul = iro_mix((1, 1, 1), (0.86, 0.74, 0.84), k); g = smooth(seg(t, T_AGE, T_AGE + 1.6))
    for i, (x, y, s, o) in enumerate(TOMO):
        e = 1 - (1 - seg(t, T_MODO + o, T_MODO + o + 1.7)) ** 2.2
        if e > 0: ama(im, t, x + 1700 * (1 - e) + 46 * math.sin(t * 0.55 + 2 * i) - 1900 * saru, y + 26 * math.sin(t * 0.8 + i) + 90 * g * (1 if y > 500 else -0.3) - 300 * saru, s * lerp(1, 0.86, g), ph=0.23 * (i + 1), mul=mul)
    x, y, s = shu(t); a = smooth(seg(t, T_M0, T_MODO + 0.9)); x, y = lerp(x, 760, a), lerp(y, 330, a) + 100 * g; ama(im, t, x + 24 * math.sin(t * 0.6) - 1900 * saru, y + 20 * math.sin(t * 0.83 + 1) - 300 * saru, lerp(s * 1.12, 1.12, a), rot=2 * math.sin(t * 1.1), mul=mul)
    return im
def modoru(t):
    k = smooth(seg(t, T_MODO + 0.5, T_YASUMU + 0.6)); c = vcam(t); im, P, z = cam(YANE, *c); mul = iro_mix((1, 1, 1), YORU_, k); im = iro(im, mul, (16 * k, 0, 8 * k)); u = seg(t, T_M0 + 0.7, T_MODO + 0.75); d = 0
    if u < 1: im = noboru(tabi(t, False), im, men(YMASK, *c), u, 900); d = noboru_d(u, 900)      # 空の下から、村の屋根がせり上がる
    nest_kou(im, t, lambda x, y: (P(x, y)[0], P(x, y)[1] + d), z, mul if k > 0 else None, T_RAKU if t > T_RAKU else T_MODO - 1.6, t > T_RAKU)      # コウノトリは降りて、巣で休む
    v = seg(t, T_AGE, T_AGE + 1.7)
    if v > 0: im = yozora_(miageru(im, v, YSORA), t)                       # アマツバメは降りないまま。カメラが追うと、村は下へ去って、空だけになる
    return mure(im, t)
def frame(t):
    if t < T_YANE:
        im = tobi(t); kou_tobu(im, t); return im
    if t < T_NORI + 1.5:
        im = mura(t)
        if t > T_NORI + 0.7:
            e = seg(t, T_NORI + 1.1, T_NORI + 1.5); im = cv2.addWeighted(im, 1 - e, sora1(t, False), e, 0) if e > 0 else im; o = 1150 * (1 - smooth(seg(t, T_NORI + 0.7, T_NORI + 2.1)))
            for x, y, s in KU: kumo(im, (x + (180 + 420 * s) * t) % 3100 - 500, y - o, s, (252, 246, 238), (238, 222, 206))
        if t > T_KAMA + 1.55: x, y, s = shu(t); ama(im, t, x, y, s * 1.12, rot=3 * math.sin(t * 1.1) - 10 * (1 - seg(t, T_KAMA + 1.55, T_NORI + 0.45)))
        return im
    return tabi(t) if t < T_M0 + 0.5 else modoru(t)
SORA_Y = miageru(iro(cam(YANE, *vcam(T_END))[0], YORU_, (16, 0, 8)), 1.0, YSORA)[:, 0].copy()
if __name__ == '__main__': run(frame, T_END, 'sj27')
