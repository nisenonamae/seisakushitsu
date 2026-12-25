# sj32「マナヅル」（4-20。3版・12月25日。ログ B の下絵 c1〜c9＝OK ずみ、どおり。前の版は sj32_v2.py）
# ずっと同じツルについて行く1本の続き：
#   巣 → 木の下を歩くツル → 草が秋の色に → 飛び立つ → 空 → 朝鮮半島のまん中（2本の柵の間）→ 降りて、もみを拾う（近づいて見せる）→ 飛び立つ → 海 → 出水の岸 → そのまま田んぼの群れへ
#   → 何羽かが飛び立つ → 空 → 別の土地（四国の谷）の水を張った田んぼに降りる → 水面に寄る → 水面から引くと100年前 → まっすぐ通るはずの線が、ツルをよけて曲がる → 汽車
# 要確認：100年前の線路の曲がり方・鉄道の道すじの話（語りも「と伝えられています」）／休み場所の絵の柵と田んぼの並び
from dougu import *
import sj14 as E, tsuru as TU, yori as YR
from ryo_b import fuchi, cam as ecam, art, lerp
M, T_END = narr('sj32')
TS = Tori('sj32_tsuru.png'); TS.sp = [fuchi(s) for s in TS.sp]; AR = TU.TsuruAruki(TS.sp[0]); YS = YR.Yori('mana')
_o, _a = E.nuki('sj32_tsuru8.png', midori=True, shiro=False); T8 = []
for _j in range(2):
    for _i in range(4): T8.append(E.kiridashi(_o, _a, (418 * _i, 470 * _j, min(418 * _i + 417, 1668), 470 * _j + 469), 3))
def _an(sp):                                                            # 足もとの点
    ys, xs = np.where(sp[1] > 0.5); y1 = ys.max(); return (float(np.median(xs[ys > y1 - 14])), float(y1 - 3))
A8 = [_an(s) for s in T8]; NABE, MANA = (0, 1, 2, 3), (4, 5, 6, 7)      # 立つ・ついばむ・歩く／つくろう・降りる
MINI = {}
def tori8(im, k, x, y, sc, muki=1, mul=None, rot=0.0):
    sp, an = T8[k], A8[k]
    if sc < 0.42:                                                       # 小さく置くときは、先に縮めた絵を使う（ぎざぎざにならない）
        q = 0.42 if sc > 0.21 else 0.21 if sc > 0.105 else 0.105; key = (k, q)
        if key not in MINI: MINI[key] = tuple(cv2.resize(v, None, fx=q, fy=q, interpolation=cv2.INTER_AREA) for v in sp)
        sp = MINI[key]; an = (an[0] * q, an[1] * q); sc = sc / q
    if mul is not None: sp = (np.clip(sp[0].astype(np.float32) * mul, 0, 255).astype(np.uint8), sp[1])
    if muki < 0: sp = flip(sp); an = (sp[0].shape[1] - an[0], an[1])
    put(im, sp, x, y, sc, anchor=an, rot=rot)
def sora(c0, c1, hz=760):
    u = np.clip(np.arange(H, dtype=np.float32) / hz, 0, 1)[:, None, None]; return np.broadcast_to((np.array(c0, np.float32) * (1 - u) + np.array(c1, np.float32) * u).astype(np.uint8), (H, W, 3)).copy()
_r = np.random.RandomState(12); KUMO = [(_r.uniform(0, 2800), _r.uniform(150, 470), _r.uniform(0.5, 1.15), i % 6) for i in range(9)]
def kumo(im, dx, dy=0.0, c=(255, 252, 248)):                            # 雲：近い（大きい）ほど速い
    for x, y, s, n in KUMO: o_, a_, w0 = E.KUMO6[n]; put(im, (E.KUMO_IRO(n, c), a_), (x + dx * (0.4 + 0.6 * s)) % 3000 - 500, y + dy * (0.6 + 0.4 * s), 330 * s / w0, anchor=(w0 / 2, o_.shape[0]))
def noseru(im, o, a, z, x0, hy, h0):                                    # 陸の層を置く：h0 の行を画面の hy に
    M_ = np.float32([[z, 0, x0], [0, z, hy - z * h0]]); al = cv2.warpAffine(a, M_, (W, H))[..., None]; oo = cv2.warpAffine(o, M_, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); return (im * (1 - al) + oo * al).astype(np.uint8)
def tobu(im, t, x, y, sc, ph=0.0, hz=3.2, rot=0.0, lv=None): TS.tobu(im, x, y, sc, t, ph=ph, hz=hz, rot=rot)
FUT = [(0, 0, 1.0, 0.0), (190, -96, 0.86, 0.35), (230, 104, 0.92, 0.7), (400, -170, 0.76, 0.15), (455, 196, 0.82, 0.5)]            # 飛ぶ列（後ろへ・上下・大きさ・羽ばたきのずれ）
def mure(im, t, x, y, sc, n=5, rot=0.0):
    for i, (dx, dy, s, ph) in list(enumerate(FUT))[:n][::-1]: tobu(im, t, x + dx * sc * 2 + 10 * math.sin(t * 0.8 + i), y + dy * sc * 2 + 8 * math.sin(t * 1.1 + i * 2), sc * s, ph, rot=rot)
# ---- 1. 巣 → 木の下 → 秋 → 飛び立つ ----
S1 = art('sj30_shicchi.png'); _f = S1.astype(np.float32); _m = np.clip((_f[..., 1] - np.maximum(_f[..., 0], _f[..., 2]) - 14) / 40, 0, 1)[..., None]; _g = _f[..., 1:2]
S1A = (_f * (1 - _m) + np.concatenate([_g * 0.36, _g * 0.80, _g * 1.06], 2).clip(0, 255) * _m).astype(np.uint8); del _f, _m, _g
T_AKI, T_T1 = M['秋、'] - 0.35, M['秋、'] + 0.45; Z1, C1 = 1.45, (1080.0, 708.0); SC1 = 1.15; X1 = 1620.0
HIDARI = 1000; S1 = cv2.resize(S1, (W, int(round(S1.shape[0] * W / S1.shape[1]))), interpolation=cv2.INTER_CUBIC); S1A = cv2.resize(S1A, (W, S1.shape[0]), interpolation=cv2.INTER_CUBIC); S1, S1A = (cv2.copyMakeBorder(v, 0, 0, HIDARI, 0, cv2.BORDER_REFLECT) for v in (S1, S1A))
def cam1(a, cx, cy, z):                                                # 左に続きを足した絵の中のカメラ
    cy = min(cy, a.shape[0] - H / 2 / z); return cv2.warpAffine(a, np.float32([[z, 0, W / 2 - (cx + HIDARI) * z], [0, z, H / 2 - cy * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), (lambda x, y: ((x - cx) * z + W / 2, (y - cy) * z + H / 2)), z
def ph1(t): u = min(t, T_TOMARE) - 1.2; b = 0.7; v = max(u - (T_TOMARE - 1.2 - b), 0); return 165.0 * (max(u, 0) - v * v / (2 * b))
T_TOMARE = M['マナヅルです'] + 0.3
OCHI = [(_r.uniform(900, 1900), _r.uniform(0, 2.2), _r.uniform(90, 190), _r.uniform(0, 6)) for _ in range(20)]
def b1(t, pan=0.0, d=0.0, tori=True):
    k = smooth(seg(t, 0.35, 2.3)); z = math.exp(lerp(math.log(1.95), math.log(Z1), k)); cx, cy = lerp(1410, C1[0], k) - pan / Z1, lerp(330, C1[1], k); up = min(d / Z1, cy - H / 2 / z); a = smooth(seg(t, T_AKI, T_AKI + 1.1))
    im, P, z = cam1(S1 if a <= 0 else S1A if a >= 1 else cv2.addWeighted(S1, 1 - a, S1A, a, 0), cx, cy - up, z)
    for x, t0, v, p in OCHI:                                            # 秋の色になった葉が、枝から落ちる
        u = t - T_AKI - 0.2 - t0 * 0.5
        if u > 0:
            X, Y = P(x + 26 * math.sin(u * 3 + p) - 40 * u, 120 + p * 40 + v * u)
            if 0 < X < W and Y < 1000: cv2.ellipse(im, (int(X), int(Y)), (13, max(int(8 * abs(math.sin(u * 4 + p))), 2)), 40 * math.sin(u * 3 + p), 0, 360, (52, 160, 226), -1, cv2.LINE_AA)
    if tori: X, Y = P(X1 - ph1(t), 985); AR.draw(im, X, Y, SC1 * z, ph1(t) * z, tatsu=smooth(seg(t, T_TOMARE - 0.35, T_TOMARE)), atama=6 * math.sin(3 * (t - T_TOMARE)) * smooth(seg(t, T_TOMARE, T_TOMARE + 0.4)))
    return im, P, d - up * Z1
def tatsu(t, t0, p0, sc0, moto, oku, T1, T2, p2=(900, 430), sc2=0.62, dmax=1500, pan1=640):
    """飛び立ちのつなぎ：左上へ飛び出し、カメラが少し遅れて追う。地面は右下へ → 空だけ → oku(下がりぐあい) の景色が下から"""
    w = t - t0; q = seg(t, t0, T1); d = dmax * (0.45 * q + 0.55 * q * q); pan = pan1 * (0.5 * q + 0.5 * q * q); im0, _, dn = moto(pan, d); ok = oku(640 * (1 - smooth(seg(t, T1 - 0.3, T2)))); im = E.tsunagu(ok, im0, dn, boke=300) if 0 < dn < H + 300 else (im0 if dn <= 0 else ok)
    a = 1 - (1 - min(w / 0.5, 1)) ** 2; b = smooth(seg(t, t0 + 0.3, T2)); x = p0[0] - 330 * a + (p2[0] - p0[0] + 330) * b; y = p0[1] - 260 * a + (p2[1] - p0[1] + 260) * b
    return im, x, y, lerp(sc0, sc2, smooth(seg(t, t0 + 0.1, T2))), 24 * (1 - smooth(seg(w, 0.45, 1.5))), 3.2 + 3.0 * (1 - seg(w, 0.2, 1.4))
S1T = np.median(S1A[2].astype(np.float32), axis=0)
# ---- 2. 朝鮮半島のまん中 ----
CO, CA = E.nuki('sj32_chuukan.png'); HC = 445; T_ORI, T_YA, T_YB = M['開発'] - 1.5, M['開発'] + 0.75, M['そこで'] - 0.15; T_T2 = M['そこで'] + 0.05; HERO = (985.0, 868.0); Z2, HY2 = 1.72, 1080 - 495 * 1.72
def b2(t, dy=0.0, pan=0.0, d=0.0, c=0.0):
    k = smooth(seg(t, T_ORI - 0.6, T_YA - 0.1)); z = math.exp(lerp(math.log(1.32), math.log(Z2), k)); hy = lerp(432, HY2, k); xs = -284 + 250 * smooth(seg(t, 6.6, T_ORI)) if t < T_ORI else -34; x0 = lerp(xs, 1000 - HERO[0] * Z2, k) + pan
    if c > 0: z2 = z * math.exp(c * math.log(3.6)); X, Y = HERO[0] * z + x0, (HERO[1] - 150 - HC) * z + hy; fx, fy = lerp(X, 1560, c), lerp(Y, 700, c); x0 = fx - HERO[0] * z2; hy = fy - (HERO[1] - 150 - HC) * z2; z = z2
    _k = smooth(seg(t, T13 + 0.2, T_ORI)); im = sora([lerp(a_, b_, _k) for a_, b_ in zip(S1T, (226, 176, 120))], (244, 226, 204), 560); kumo(im, 40 * t + pan * 0.3, dy * 0.6 + min(d, 1400) * 0.5); im = noseru(im, CO, CA, z, x0, hy + dy, HC)
    if c > 0.15: im = cv2.GaussianBlur(cv2.resize(im, (W // 2, H // 2), interpolation=cv2.INTER_AREA), (0, 0), 0.5 + 5 * c); im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LINEAR)
    return im, (lambda x, y: (x * z + x0, (y - HC) * z + hy + dy)), z
ORU = [(HERO[0], HERO[1], 0.80, 0.0), (640, 690, 0.27, 0.35), (760, 735, 0.34, 0.2), (560, 640, 0.20, 0.5), (900, 700, 0.29, 0.6)]           # 降りる所（絵の中）・大きさ・遅れ
def ch(t): return smooth(seg(t, T_YA, T_YA + 0.85)) * (1 - smooth(seg(t, T_YB - 0.6, T_YB)))
def chuukan(t):
    c = ch(t); im, P, z = b2(t, c=c); k = z / Z2
    for i in (3, 1, 4, 2, 0):
        gx, gy, s, dl = ORU[i]; X, Y = P(gx, gy); t0 = T_ORI + dl * 0.5; t1 = t0 + 1.35; dx, dy, fs, ph = FUT[i]
        if t < t1:
            u = seg(t, t0, t1); e = smooth(u); x0, y0 = 900 + dx * 1.24 + 10 * math.sin(t * 0.8 + i), 430 + dy * 1.24 + 8 * math.sin(t * 1.1 + i * 2); x, y = lerp(x0, X, e), lerp(y0, Y - 190 * s, e ** 1.3); sc = lerp(0.62 * fs, s, e)
            if u < 0.74: tobu(im, t, x, y, sc, ph, hz=3.2 if u < 0.2 else 1.6, rot=-8 * math.sin(math.pi * u))
            else: tori8(im, 7, X + 40 * s * (1 - seg(u, 0.74, 1)), Y - 60 * s * (1 - seg(u, 0.74, 1)), s * 0.96)
        elif i == 0:
            if c > 0.55:
                sy = 0.80 * z / Z2 * 0.52; hh, ww = YS.sp[0][0].shape[:2]; xk = max(X - 10 * k + 90 * sy, W + 6 - (ww - YS.k[0]) * sy); yk = max(Y - 235 * 0.8 * k + 10 * sy, H + 14 - (hh - YS.k[1]) * sy)      # 絵の切れ目を、画面の右と下のはしより外に
                YS.kaku(im, xk, yk, sy, (t - T_YA - 0.5) * 1.3, t)
            else: TS.tatsu(im, X, Y, s * k, 0, sy=1 - 0.12 * math.exp(-(t - t1) * 7) * math.cos((t - t1) * 18))
        else: q = (t * 0.55 + ph) % 2.0; tori8(im, 5 if q > 0.9 else 4, X, Y, s * k)
    return im
# ---- 3. 海 → 出水の岸 → 田んぼの群れ（1枚の続いた絵。左右を返して、陸が左から来る）----
IZ = E.Riku('sj32_izumi_umi.png', 340); HI, ZB = 340, 0.80
for _k in ('o', 'a', 'u', 'fz', 'zi', 'ok', 'p'):
    if hasattr(IZ, _k): setattr(IZ, _k, np.ascontiguousarray(getattr(IZ, _k)[:, ::-1]))
def haba(r): return 1670 - float(np.interp(r, [352, 400, 480, 560, 640, 760, 900], [520, 700, 900, 1010, 1150, 1420, 1590])) - 20       # その行で、田んぼが続く右のはし（返した絵）
_r2 = np.random.RandomState(31); TORI = []
for _ in range(2600):                                                   # 遠くの群れは、陸の絵に焼きこむ（1万羽の広がり）
    r = 352 + 110 * _r2.uniform(0, 1) ** 1.5; x = _r2.uniform(4, haba(r)); hh = (r - HI) * 0.17; k = (0, 1, 2)[_r2.randint(3)] + (4 if _r2.rand() < 0.24 else 0); TORI.append((r, x, hh / 330.0, k, 1 if _r2.rand() < 0.6 else -1))
_yo = IZ.o.copy()
for r, x, s, k, mk in sorted(TORI): tori8(_yo, k, x, r, s * (1.12 if k > 3 else 1), mk)
IZ.o = _yo; CHIKA = []
for _ in range(240):                                                    # 近くの群れは1羽ずつ動かす
    r = 462 + 330 * _r2.uniform(0, 1) ** 1.25; x = _r2.uniform(4, max(haba(r), 90)); m_ = _r2.rand() < 0.24; CHIKA.append((r, x, (r - HI) * 0.17 / 330.0 * (1.14 if m_ else 1), m_, 1 if _r2.rand() < 0.62 else -1, _r2.uniform(0, 9)))
CHIKA = [c for n, c in enumerate(CHIKA) if c[0] < 660 or n % 3 == 0]; CHIKA.sort()
SMT = art('sj32_shimanto.png')[2].astype(np.float32).mean(0)
T_RIKU0, T_RIKU1, T_DO0, T_DO1 = M['最後の海'] + 0.35, M['鹿児島'] + 1.0, M['鹿児島'] + 0.5, M['1万羽'] + 0.6
def b3(t, dy=0.0, pan=0.0, d=0.0):
    k = math.exp(math.log(2.35) * smooth(seg(t, T_DO0, T_DO1))) * (1 + 0.05 * seg(t, T_DO1, 27)); hy = 1080 - 360 * k; cx = lerp(960, 960 / k + 4, smooth(seg(t, T_DO0, T_DO1))) if k > 1 else 960.0
    e = 1 - (1 - seg(t, T_RIKU0, T_RIKU1)) ** 1.6; xb = -1340 * (1 - e); X = lambda x: ((x * ZB + xb) - cx) * k + W / 2 + pan; up = min(d, 0.0)
    im, lv, _ = E.umi(t, 0.93)                                          # 朝の海
    if k > 1 or pan: im = cv2.warpAffine(im, np.float32([[k, 0, W / 2 - cx * k + pan], [0, k, hy - 720 * k]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    ao = smooth(seg(t, M['冬のあいだ'], M['ただ'] + 0.2)) if k > 2 else 0
    if ao > 0: n_ = int(hy); g_ = (ao * (1 - np.arange(n_, dtype=np.float32) / n_) ** 0.8)[:, None, None]; im[:n_] = (im[:n_] * (1 - g_) + SMT * g_).astype(np.uint8)      # 空が上から青くなる（次の土地の空の色へ）
    if e > 0: im = IZ.oku(im, ZB * k, X(0), t, np.clip(lv * 0.3 + 0.7, 0, 1.0), 0.30 * (1 - e), E.iro(0.93)[1], hy=hy)
    if t > T_DO0 + 0.2:
        a3 = smooth(seg(t, M['3千羽'] - 0.3, M['3千羽'] + 0.1)) * (1 - smooth(seg(t, M['冬のあいだ'] - 0.25, M['冬のあいだ'] + 0.1))); esa = smooth(seg(t, M['冬のあいだ'], M['冬のあいだ'] + 0.8))
        for r0 in (520, 588, 668):                                      # まかれた麦の線
            n = int(150 * esa); rr = np.random.RandomState(r0)
            for j in range(n): x = haba(r0) * j / 150.0; y = r0 + 4 * math.sin(j * 0.2) + rr.uniform(-2.5, 2.5); cv2.circle(im, (int(X(x + rr.uniform(-2, 2))), int((y - HI) * ZB * k + hy)), max(int((r0 - HI) * 0.017 * k), 1), (120, 214, 246), -1, cv2.LINE_AA)
        dim = np.float32((1 - 0.42 * a3,) * 3) if a3 > 0.02 else None
        for i, (r, x, s, m_, mk, p) in enumerate(CHIKA):
            if t > T_T3 and i in TATSU3: continue
            xx, yy = X(x), (r - HI) * ZB * k + hy
            if not (-120 < xx < W + 120 and yy < H + 260): continue
            q = (t * 0.6 + p) % 3.0; pk = q > (1.6 if esa < 0.5 else 0.6); j = (5 if pk else 6 if (p > 7.6 and q > 0.5) else 4) if m_ else (1 if pk else 0); tori8(im, j, xx, yy, s * ZB * k, mk, None if m_ else dim, rot=2.0 * math.sin(t * 9 + p) if pk else 0)
    return im, X, k, hy
T_T3 = M['ただ'] + 0.55; TATSU3 = []
for _i, _c in enumerate(CHIKA):
    if _c[3] and 560 < _c[0] < 700 and len(TATSU3) < 4: TATSU3.append(_i)
# ---- 4. 別の土地の田んぼ ----
SM = art('sj32_shimanto.png'); T_OR4 = M['研究'] - 1.75; OR4 = [(1010, 905, 0.92, 0.0), (1290, 800, 0.66, 0.25), (700, 780, 0.60, 0.4), (1120, 730, 0.46, 0.6)]
def b4(t, dy=0.0):
    im, P, z = ecam(SM, 960, 540, 1.04 + 0.03 * seg(t, 27, 32)); return E.sageru(im, dy), P, z
def tani(t):
    im, P, z = b4(t)
    for i in (3, 2, 1, 0):
        gx, gy, s, dl = OR4[i]; X, Y = P(gx, gy); t0 = T_OR4 + dl * 0.6; t1 = t0 + 1.3; dx, dy, fs, ph = FUT[i]
        if t < t1:
            u = seg(t, t0, t1); e = smooth(u); x0, y0 = 900 + dx * 1.24 + 10 * math.sin(t * 0.8 + i), 430 + dy * 1.24 + 8 * math.sin(t * 1.1 + i * 2); x, y = lerp(x0, X, e), lerp(y0, Y - 190 * s, e ** 1.3)
            if u < 0.74: tobu(im, t, x, y, lerp(0.62 * fs, s, e), ph, hz=3.2 if u < 0.2 else 1.6, rot=-8 * math.sin(math.pi * u))
            else: tori8(im, 7, X + 40 * s * (1 - seg(u, 0.74, 1)), Y - 60 * s * (1 - seg(u, 0.74, 1)), s * 0.96)
        else:
            w = t - t1; q = (w * 0.7 + i * 0.6) % 3.0; j = 5 if q > 2.0 else 6 if (i == 1 and q > 0.9) else 4; sp = T8[j]
            put(im, (sp[0][::-1], sp[1][::-1] * 0.28), X, Y, s, anchor=(A8[j][0], sp[0].shape[0] - A8[j][1]), sy=0.8)                    # 水に映る姿
            for h in range(2):                                          # 足もとの輪
                v = (w * 0.55 + h * 0.5) % 1.0; ww = (30 + 170 * v) * s
                if w < 3: cv2.ellipse(im, (int(X), int(Y)), (int(ww), max(int(ww * 0.2), 1)), 0, 0, 360, (246, 214, 176), max(int(3 * (1 - v)), 1), cv2.LINE_AA)
            tori8(im, j, X, Y, s)
    return im
# ---- 5. 100年前 ----
MU = art('sj32_mukashi.png'); T_M0, T_M1, T_M2 = M['100年前'] - 0.75, M['100年前'] - 0.02, M['100年前'] + 0.95; PM = W / 1672.0
_P0 = np.array([(-30, 640), (1702, 470)], np.float32); _ct = np.array([(-30, 640), (90, 690), (330, 738), (690, 762), (1040, 752), (1330, 700), (1530, 600), (1702, 470)], np.float32)
def _nameraka(p, n=300):
    q = [p[0]] + list(p) + [p[-1]]; o = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]
        for u in np.linspace(0, 1, 50, endpoint=False): o.append(0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
    o = np.array(o + [q[-1]], np.float32); s = np.r_[0, np.cumsum(np.hypot(*np.diff(o, axis=0).T))]; g = np.linspace(0, s[-1], n); return np.stack([np.interp(g, s, o[:, 0]), np.interp(g, s, o[:, 1])], 1)
MAGARI = _nameraka(_ct); MASSUGU = _P0[0] + (_P0[1] - _P0[0]) * np.linspace(0, 1, 300)[:, None]
_r3 = np.random.RandomState(7); MURE5 = []; FM = (1400.0, 500.0)                                 # FM＝水面だけの所（絵の中）
for _ in range(4000):
    x, y = _r3.uniform(150, 1500), _r3.uniform(405, 645); g = 26 + 0.24 * (y - 400)
    if (y > 600 and not 330 < x < 1180) or (abs(x - FM[0]) < 165 and -78 < y - FM[1] < 150) or (x > 1000 and _r3.rand() < (x - 1000) / 330.0) or any(abs(x - b[0]) < g * 1.25 and abs(y - b[1]) < g * 0.42 for b in MURE5): continue
    MURE5.append((x, y, _r3.rand() < 0.3, 1 if _r3.rand() < 0.6 else -1, _r3.uniform(0, 9)))
    if len(MURE5) >= 105: break
MURE5.sort(key=lambda b: b[1])
def okisa5(y): return 0.45 + 0.55 * (y - 400) / 360.0
def mukashi(t):
    z = math.exp(math.log(7.0) * (1 - (1 - (1 - seg(t, T_M1, T_M2)) ** 2.4))); f_ = seg(z, 1, 2.2); im, P, z = ecam(MU, lerp(960, FM[0] * PM, f_), lerp(540, FM[1] * PM, f_), z); B = lambda p: P(p[0] * PM, p[1] * PM)
    kk = smooth(seg(t, M['鉄道'] + 0.15, M['鉄道'] + 1.25)); hiku = smooth(seg(t, T_M2 - 0.35, M['鉄道'] - 0.1)); L = MASSUGU * (1 - kk) + MAGARI * kk; n = int(300 * hiku)
    def senro():
        if n < 3: return
        p = np.array([B(q) for q in L[:n]], np.float32)
        if kk < 0.98:                                                   # 通るはずだった道：点線
            for i in range(0, n - 5, 9): cv2.line(im, tuple(int(v) for v in p[i]), tuple(int(v) for v in p[min(i + 5, n - 1)]), (70, 74, 196), 8, cv2.LINE_AA)
        else:                                                           # できた線路：土手・まくら木・2本のレール
            cv2.polylines(im, [np.int32(p)], False, (96, 122, 142), 30, cv2.LINE_AA); cv2.polylines(im, [np.int32(p)], False, (120, 146, 166), 20, cv2.LINE_AA)
            for i in range(0, n - 1, 2): s = okisa5(L[i][1]); x, y = p[i]; cv2.line(im, (int(x - 3 * s), int(y - 8 * s)), (int(x + 3 * s), int(y + 8 * s)), (58, 74, 92), 3, cv2.LINE_AA)
            for o in (-5, 5): cv2.polylines(im, [np.int32(p + (0, o))], False, (186, 190, 194), 2, cv2.LINE_AA)
    if kk < 0.02: pass
    for x, y, m_, mk, p in MURE5:
        X, Y = B((x, y)); q = (t * 0.6 + p) % 3.0; s = (y - 215) * 0.17 / 330.0 * PM * z * 1.25 * (1.14 if m_ else 1); j = (5 if q > 1.9 else 4) if m_ else (1 if q > 1.9 else 0)
        if -100 < X < W + 100 and Y < H + 200: tori8(im, j, X, Y, s, mk, np.float32((0.90, 0.96, 1.02)))
    senro()
    if kk >= 0.98:                                                      # 汽車：右から来て、群れの手前を大きく回っていく
        u0 = 300 * (1.0 - 0.72 * seg(t, M['鉄道'] + 1.15, T_END + 0.3)); at = lambda u: np.array(B((float(np.interp(u, np.arange(300), L[:, 0])), float(np.interp(u, np.arange(300), L[:, 1])))), np.float32) if u < 299 else None
        for c_ in range(4, -1, -1):
            ln = 15.5 if c_ else 17.0; a_, b_ = at(u0 + c_ * 17.5), at(u0 + c_ * 17.5 + ln)
            if a_ is None or b_ is None: continue
            s = okisa5(float(np.interp(u0 + c_ * 17.5, np.arange(300), L[:, 1]))) * 1.35; hh = (46 if c_ else 34) * s; up = np.array((0, -hh)); ba = np.array((0, -9 * s)); q = lambda *v: np.int32([v_ for v_ in v])
            for w_ in np.linspace(0.12, 0.88, 4 if c_ else 5): m = a_ + (b_ - a_) * w_ + (0, -5 * s); cv2.circle(im, (int(m[0]), int(m[1])), int(6 * s), (40, 40, 44), -1, cv2.LINE_AA)
            if c_:
                cv2.fillPoly(im, [q(a_ + ba, b_ + ba, b_ + up, a_ + up)], (52, 62, 104), cv2.LINE_AA); cv2.fillPoly(im, [q(a_ + up, b_ + up, b_ + up + (-6 * s, -9 * s), a_ + up + (6 * s, -9 * s))], (92, 98, 108), cv2.LINE_AA)
                for w_ in np.linspace(0.12, 0.88, 6): m = a_ + (b_ - a_) * w_ + up * 0.68; cv2.rectangle(im, (int(m[0] - 4 * s), int(m[1] - 6 * s)), (int(m[0] + 4 * s), int(m[1] + 6 * s)), (176, 220, 240), -1, cv2.LINE_AA)
            else:
                d_ = b_ - a_; f = lambda k_, y_: a_ + d_ * k_ + (0, -y_ * s); cv2.fillPoly(im, [q(f(0.03, 9), f(0.66, 9), f(0.66, 34), f(0.03, 34))], (44, 42, 44), cv2.LINE_AA); cv2.line(im, tuple(np.int32(f(0.05, 32))), tuple(np.int32(f(0.64, 32))), (92, 90, 94), max(int(4 * s), 1), cv2.LINE_AA)
                cv2.fillPoly(im, [q(f(0.64, 9), f(1.0, 9), f(1.0, 48), f(0.64, 48))], (50, 48, 50), cv2.LINE_AA); cv2.fillPoly(im, [q(f(0.60, 47), f(1.03, 47), f(1.03, 54), f(0.60, 54))], (74, 72, 76), cv2.LINE_AA); cv2.fillPoly(im, [q(f(0.72, 28), f(0.9, 28), f(0.9, 42), f(0.72, 42))], (176, 220, 240), cv2.LINE_AA)
                e_ = f(0.13, 58); cv2.fillPoly(im, [q(f(0.09, 32), f(0.17, 32), f(0.19, 58), f(0.07, 58))], (40, 38, 40), cv2.LINE_AA); cv2.circle(im, tuple(np.int32(f(0.40, 36))), int(6 * s), (60, 58, 62), -1, cv2.LINE_AA)
                lay = im.copy()
                for j in range(16, -1, -1):                              # 煙：後ろ（右）へ流れて、ふくらんで消える
                    v = ((t * 1.7 + j / 16.0 * 1.0) % 1.0 + j) / 17.0; r = (8 + 40 * v ** 0.8) * s; cv2.circle(lay, (int(e_[0] + 330 * v * s + 8 * math.sin(j * 2.4)), int(e_[1] - (10 + 70 * v ** 0.6) * s + 7 * math.sin(j * 1.7))), int(r), (226, 228, 230) if j % 2 else (212, 215, 218), -1, cv2.LINE_AA)
                cv2.addWeighted(lay, 0.72, im, 0.28, 0, im)
    return im
def suimen(t):                                                          # 水面から水面へ：どちらも水だけになった所で入れかわる
    u = smooth(seg(t, T_M0, T_M1)); im = tani(t); z = math.exp(math.log(7.0) * u ** 1.3); fx, fy = 500.0, 1005.0; cx, cy = lerp(960, fx, min(u * 1.6, 1)), lerp(540, fy, min(u * 1.6, 1)); cx = min(max(cx, W / 2 / z), W - W / 2 / z); cy = min(max(cy, H / 2 / z), H - H / 2 / z)
    im = cv2.warpAffine(im, np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]), (W, H), flags=cv2.INTER_CUBIC)
    if u > 0.45: k = smooth(seg(u, 0.45, 1.0)); im = np.clip(im.astype(np.float32) * (1 - k) + _MW * k, 0, 255).astype(np.uint8)                 # 水の色が、昔の水の色へ
    return im
_MW = mukashi(T_M1 + 0.001).astype(np.float32)
T12, T13, T22, T23, T32, T33 = T_T1 + 1.0, T_T1 + 1.8, T_T2 + 0.85, T_T2 + 1.5, T_T3 + 0.95, T_T3 + 1.75
def frame(t):
    if t < T_T1: return b1(t)[0]
    if t < T13:
        _, P, _d = b1(T_T1); X0, Y0 = P(X1 - ph1(T_T1), 985); im, x, y, sc, rot, hz = tatsu(t, T_T1, (X0, Y0 - 330), SC1 * Z1, lambda pan, d: b1(t, pan, d, tori=False), lambda dy: b2(t, dy=dy)[0], T12, T13, sc2=0.62, dmax=2050, pan1=2400)
        for i in (4, 2, 3, 1): dx, dy, s, ph = FUT[i]; e = 1 - smooth(seg(t, T12 - 0.3, T13 + 0.0)); tobu(im, t, 900 + dx * 1.24 + 10 * math.sin(t * 0.8 + i) + 1300 * e, 430 + dy * 1.24 + 8 * math.sin(t * 1.1 + i * 2), 0.62 * s, ph)      # 仲間が後ろから追いついて列になる
        tobu(im, t, x + 10 * math.sin(t * 0.8) * seg(t, T_T1, T13), y + 8 * math.sin(t * 1.1) * seg(t, T_T1, T13), sc, 0.0, hz=3.2, rot=rot); return im
    if t < T_ORI: im = b2(t)[0]; mure(im, t, 900, 430, 0.62); return im
    if t < T_T2: return chuukan(t)
    if t < T23:
        im0, P, z = b2(T_T2); X0, Y0 = P(*HERO); im, x, y, sc, rot, hz = tatsu(t, T_T2, (X0, Y0 - 215), 0.80, lambda pan, d: (E.sageru(b2(t, pan=pan)[0], d), None, d), lambda dy: E.sageru(b3(t)[0], dy), T22, T23)
        for i in (3, 1, 4, 2):
            gx, gy, s, dl = ORU[i]; dx, dy, fs, ph = FUT[i]; X, Y = P(gx, gy); e = smooth(seg(t, T_T2 + 0.05 + 0.1 * i, T23)); tobu(im, t, lerp(X, 900 + dx * 1.24, e) + 10 * math.sin(t * 0.8 + i) * e, lerp(Y - 190 * s, 430 + dy * 1.24, e) + 8 * math.sin(t * 1.1 + i * 2) * e, lerp(s, 0.62 * fs, e), ph, rot=16 * (1 - e))
        tobu(im, t, x + 10 * math.sin(t * 0.8) * seg(t, T_T2, T23), y + 8 * math.sin(t * 1.1) * seg(t, T_T2, T23), sc, 0.0, rot=rot); return im
    if t < T_T3:
        im = b3(t)[0]; e = smooth(seg(t, T_DO0 + 0.5, T_DO1 + 0.5))
        if e < 1: mure(im, t, lerp(900, 640, e), lerp(430, 400, e), lerp(0.62, 0.10, e), rot=-7 * math.sin(math.pi * e))                                        # 群れの中へ、小さくなって降りていく
        return im
    if t < T33:
        im0, X, k, hy = b3(T_T3); im = None
        for n, i in enumerate(TATSU3):
            r, x, s, m_, mk, p = CHIKA[i]; Xs, Ys = X(x), (r - HI) * ZB * k + hy; dx, dy, fs, ph = FUT[n]
            if im is None: im = tatsu(t, T_T3, (Xs, Ys), s, lambda pan, d: (E.sageru(cv2.warpAffine(b3(t)[0], np.float32([[1, 0, pan], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT), d), None, d), lambda dy_: b4(t, dy=dy_)[0], T32, T33)[0]
            e = smooth(seg(t, T_T3 + 0.06 * n, T33)); g = seg(t, T_T3 + 0.06 * n, T_T3 + 0.7) ; x1, y1 = 900 + dx * 1.24 + 10 * math.sin(t * 0.8 + n), 430 + dy * 1.24 + 8 * math.sin(t * 1.1 + n * 2)
            tobu(im, t, lerp(Xs - 160 * g, x1, e), lerp(Ys - 60 * s - 130 * g, y1, e), lerp(s * ZB * k, 0.62 * fs, e), ph, hz=4.6 - 1.4 * e, rot=20 * (1 - e))
        return im
    if t < T_OR4: im = b4(t)[0]; mure(im, t, 900, 430, 0.62, n=4); return im
    if t < T_M0: return tani(t)
    if t < T_M1: return suimen(t)
    return mukashi(t)
if __name__ == '__main__': run(frame, T_END, 'sj32')
