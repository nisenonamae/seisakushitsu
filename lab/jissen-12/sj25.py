# sj25「コウノトリ（帰らない鳥）」（4-13。2版＝下絵 4-13-1〜5。1版は git の履歴）
# 切り替えなし：4-12 の草原の中を、奥を歩くコウノトリへ寄る → 駆けて飛び立つのをカメラが追って上へ → 群れが輪をかいて昇る → 雲を抜けると足もとに海峡 → 群れとすべって渡る
#   → 降りた先はスペインの丘（ごみはまだ見せない：カメラが上半分だけを見ている）。鳥が増えていく → 「理由は」でカメラが引くと、足もとはごみの山 → 遠くから1羽が通ってくる → 日が暮れる（4-14 の夜空へ）
# 要確認：鳥の数は絵としての形（3羽 → 36羽＝およそ12倍）・道すじはおおよそ
from ryo_b import *
from ryo_b import _hashiri
M, T_END = narr('sj25'); M24, E24 = narr('sj24'); U24 = E24 - (M24['草原の向こう'] - 0.3)          # 4-12 の最後の1コマの続きから始める
HT = tori('sj24_hitaki.png'); SOU, KAI = art('sj24_sougen.png'), art('sj25_kaikyou.png')
C = Chizu(-25.0, 25.0, 8.0, 52.0, 44.0); R = C.michi([(-10, 14), (-9, 24), (-6.5, 32), (-5.6, 35.9), (-5, 38.5), (-4, 40)])
T_HASHI = M['春、'] - 0.35; T_TOBI = T_HASHI + T_HANARE; T_SORA = T_HASHI + 0.74     # 駆けだす・足が離れる・カメラが上がり始める
T_KUMO, T_KAI = M['だから'] + 0.05, M['だから'] + 0.05                       # 雲のまん中（ここで海峡に替わる）
T_ORI, T_WAKE, T_KAYO, T_KURE = M['ところが'] - 0.25, M['理由は'] - 0.05, M['巣から'] - 0.2, M['ずっと'] - 0.2
# ---- 1. 草原 ----
X0, Y0 = 1500 - 40 * U24, 760.0; SC0 = 0.42
def michi_x(t): return 40 * min(t, T_HASHI)
def sougen(t, tori=True):
    e = smooth(seg(t, 0.05, 2.3)); z = lerp(1.0, 2.5, e); d = michi_x(t); x = X0 - d; run = _hashiri(max(t - T_HASHI, 0.0)) * SC0
    u = max(t - T_HASHI, 0.0); cx, cy = lerp(960, x - 40 - 0.72 * run, e), lerp(540, 640, e); im, P, z = cam(SOU, cx, cy, z)
    th = 0.62                                                          # 小鳥：身をかがめて（0.1秒）、はじけるように飛び出す（小さな鳥は1秒に体30こぶん以上進む・12月24日の作り手「飛び立つ速度が遅い」）
    if t < th: HT.tatsu(im, *P(900, 905), 0.75 * z, 0, -1 if t < 0.36 else 1, sy=(1 + 0.012 * math.sin(t * 5)) * (1 - 0.13 * smooth(seg(t, th - 0.12, th - 0.02))), rot=7 * smooth(seg(t, th - 0.12, th - 0.02)))
    elif t < th + 0.5: q = t - th; hx, hy = P(900 - 900 * q - 5200 * q * q, 905 - 100 - 900 * q - 900 * q * q); HT.tobu(im, hx, hy, 0.75 * z, t, hz=11, rot=24)
    sx, sy = P(x, Y0); s = SC0 * z; global SHU; SHU = (sx, sy, s, u)
    if not tori: return im
    if u < T_HANARE + 0.35: q = seg(u, T_HANARE, T_HANARE + 0.35); hx = sx - _hashiri(u) * s; cv2.ellipse(im, (int(hx + 4), int(sy + 3)), (int(74 * s * (1 + 0.8 * q)), max(int(9 * s), 2)), 0, 0, 360, tuple(int(lerp(a, b, q)) for a, b in zip((72, 140, 200), (88, 170, 230))), -1, cv2.LINE_AA)
    if u <= 0: aruku(im, sx, sy, s, d, tatsu=smooth(seg(t, T_HASHI - 0.35, T_HASHI))); return im
    shuyaku(im, t); return im
def shuyaku(im, t):                                                     # かがむ → 助走 → ふみ切る → 足を後ろへ → 普通の飛ぶ姿（1.26秒）→ カメラと一緒に昇り、輪に加わる
    sx, sy, s, u = SHU if t < T_SORA + 1.0 else (SX1, SY1, SS1, t - T_HASHI)
    if u < 1.26: tobidachi(im, sx, sy, s, u); return
    w = u - 1.26; hx = sx - _hashiri(1.26) * s; x0, y0 = hx - 212 * FT * s, sy - 133 * FT * s - (150 * 0.62 + 260 * 0.62 ** 2) * s; e = smooth(seg(w, 0, 1.5)); q = 0.0; x, y, s = lerp(x0 - 260 * w * (1 - e), 700, e), lerp(y0 - 120 * w * (1 - e), 430, e), s
    x, y, s = lerp(x, 480, q), lerp(y, 330, q), lerp(s, 0.52, q)
    if q < 1: HK.draw(im, x, y + 8 * math.sin(t * 2), s * FT, t - T_HASHI - 1.26, hz=2.5, ph=0.02, rot=6 * (1 - 0.6 * e))
    else: v = w - 2.5; wa(im, 640 + 160 - 260 * math.sin(v * 0.5), y + 20 - 24 * v, 0.62, -40 * v)
# ---- 近くで見る（作り手・12月24日の直接の指示：全種類の鳥を、近づいて本物らしく）：「大きな翼で上昇気流に乗って」の所で寄る → 翼の先の羽が風でしなる・頭を下げて地面を見る → 引いて輪へもどる ----
from yori import Yori
YK = Yori('kou'); YB, YL = (78.0, 252.0), 615.0                            # くちばしの先・体の長さ（近くの絵の中）
T_Y0, T_Y1, T_Y2, T_Y3 = M['大きな翼'] - 0.65, M['大きな翼'] + 0.35, M['広い海'] - 0.75, M['広い海'] + 0.02
LH = float(np.where(HK.sp[3][1] > 0.5)[1].max() - HK.an[3][0]); LW = 0.62 * WN      # 遠くの横向きの体の長さ・輪の絵の体の長さ
def y_cam(t): return smooth(seg(t, T_Y0, T_Y1)) * (1 - smooth(seg(t, T_Y2, T_Y3)))
def y_shu(t):                                                           # 主役のくちばしの先と、体の長さ（画面）
    a, b = smooth(seg(t, T_Y0, T_Y1)), smooth(seg(t, T_Y2, T_Y3)); w = t - T_HASHI - 1.26; l0 = LH * SS1 * FT; bx, by = lerp(700, 330, a), lerp(430, 470, a) + 8 * math.sin(t * 2); ex, ey, _, _ = shu_wa(T_Y3)
    return lerp(bx, ex - LW * 0.48, b), lerp(by, ey, b), math.exp(lerp(lerp(math.log(l0), math.log(1240.0), a), math.log(LW), b))
def yokeru(x, y, cx, cy, rx, ry, k):                                      # 仲間は、主役の体に重ならないように外へよける
    dx, dy = (x - cx) / rx, (y - cy) / ry; d = max(math.hypot(dx, dy), 0.05); n = d if d > 2.2 else (1.0 + (d / 2.2) * 1.2); q = 1 + (n / d - 1) * k; return cx + (x - cx) * q, cy + (y - cy) * q
def mure_wa(im, t, z=1.0):
    if t < T_Y0 - 0.12: x, y, L = 700, 430, LH * SS1 * FT; k = smooth(seg(t, T_SORA + 0.7, T_SORA + 1.2))
    else: (x, y, L), k = y_shu(t), 1 - smooth(seg(t, T_Y3 - 0.45, T_Y3 + 0.03))
    for d, a, b, sc, mk in sorted(wa_list(t)):
        a, b = 960 + (a - 960) * z, 380 + (b - 380) * z; m = 60 + 130 * sc * z; a, b = yokeru(a, b, x + 0.5 * L, y + 0.04 * L, 0.66 * L + m, 0.40 * L + m, k); wa(im, a, b, sc * z, mk, usui=0.22 * (1 - d))
def yoru_sora(t):
    c = y_cam(t); x, y, L = y_shu(t); im = sora(t, False)
    if c > 0.002: z = 1 + 0.75 * c; px, py = 960, 380; im = cv2.warpAffine(im, np.float32([[z, 0, px * (1 - z)], [0, z, py * (1 - z)]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    mure_wa(im, t, 1 + 0.75 * c)
    if L < LH * SS1 * FT * 1.25 and t < T_Y1: HK.draw(im, x, y, L / LH, t - T_HASHI - 1.26, hz=2.5, ph=0.02, rot=2.4, k=3 if t > T_Y0 - 0.1 else None); return im      # 寄りはじめ：翼を広げてすべる
    sc = L / YL; u = max(t - T_Y0 - 0.2, 0.0); YK.kaku(im, x + (YK.k[0] - YB[0]) * sc, y + (YK.k[1] - YB[1]) * sc, sc, u, t); return im
_r = np.random.RandomState(8); MURE = [(_r.uniform(0, 360), 210 + 26 * i, _r.uniform(-1, 1), 0.92 + 0.05 * (i % 4)) for i in range(13)]
SKY = (244, 170, 100)
def sora(t, tori=True, sage=0.0):
    if tori and t >= T_Y0 - 0.12: return yoru_sora(t)
    u = t - T_SORA; im = miageru(sougen(t, False), seg(u, 0, 1.0), SKY) if u < 1.0 else np.repeat(np.clip(np.array(SKY, np.float32) + (np.array(BOT, np.float32) - SKY) * np.linspace(0.47, 1.0, H, dtype=np.float32)[:, None], 0, 255).astype(np.uint8)[:, None, :], W, axis=1)
    k = smooth(seg(u, 1.6, 5.0)); hy = 1130 - 270 * smooth(seg(u, 0.75, 1.9)) + 170 * k + 420 * sage                  # 見上げたあと、カメラが水平に戻って遠い地平線が見え、昇るにつれて下がっていく
    if hy < H:
        cv2.rectangle(im, (0, int(hy) + 4), (W, H), (92, 176, 232), -1)
        for i, (yy, c) in enumerate(((0, (176, 190, 214)), (26, (108, 186, 236)), (70, (80, 160, 218)), (140, (70, 146, 206)))):
            xs = np.arange(0, W + 41, 40); y = hy + yy * (1 - 0.45 * k) + 7 * np.sin(xs * 0.006 * (1 + 0.3 * i) + i * 2); cv2.fillPoly(im, [np.vstack([np.stack([xs, y], 1), [[W, H + 9], [0, H + 9]]]).astype(np.int32)], c, cv2.LINE_AA)
        for i in range(16): x = (i * 331) % W; s = (0.5 + 0.12 * (i % 4)) * (1 - 0.45 * k); y = hy + (34 + (i * 53) % 90) * (1 - 0.45 * k); cv2.ellipse(im, (x, int(y)), (int(30 * s), int(9 * s)), 0, 0, 360, (84, 138, 128), -1, cv2.LINE_AA); cv2.line(im, (x, int(y)), (x, int(y + 16 * s)), (78, 104, 124), max(int(4 * s), 1))
    for x, y, s, v in ((260, -460, 1.5, 230), (1440, -330, 1.2, 190), (1250, -820, 1.9, 220), (60, -900, 1.4, 200), (820, -1150, 1.2, 210)): kumo(im, x, y + v * u, s)
    if not tori: return im
    mure_wa(im, t); shuyaku(im, t); return im
def wa_list(t):
    u = t - T_SORA; L = []; ok = 1150 * (1 - smooth(seg(u, 0.2, 1.7)))      # 群れは、見上げたカメラの上のほうから見えてくる
    for i, (ph, r_, hh, sc) in enumerate(MURE):                         # 輪：上ほど大きい。向きは進む向き（円の接線）
        td = ph + 58 * u * (330 / r_) ** 0.3; th = math.radians(td); d = 0.5 + 0.5 * math.sin(th)
        L.append((d, 1000 + 1.55 * r_ * math.cos(th), 900 - 58 * i - 34 * u + 0.30 * r_ * math.sin(th) + 12 * math.sin(t * 0.8 + i) - ok, (0.27 + 0.030 * i) * sc * (0.86 + 0.28 * d), 90 - td))
    return L
def shu_wa(t): v = max(t - T_Y3, 0.0); return 760 - 260 * math.sin(v * 0.5), 360 - 24 * v, 0.62, -40 * v
sougen(T_SORA + 1.0, False); SX1, SY1, SS1, _ = SHU; BOT = tuple(float(v) for v in sougen(T_SORA + 1.0, False)[0].mean(0))
# ---- 3. 海峡 ----
_k = np.random.RandomState(3); KMURE = [(-0.02, 0.0, 1.0)] + [(_k.uniform(-1, 1), _k.uniform(-0.25, 1), _k.uniform(0.6, 0.95)) for _ in range(13)]
def kaikyou(t, chizu=True, sagari=0.0, tori=True):
    u = seg(t, T_KAI - 0.5, T_ORI + 0.9); e = u ** 1.25; z = lerp(1.0, 2.35, e); im, P, z = cam(KAI, 960, lerp(560, 500, e), z); im = np.vstack([np.repeat(im[:1], int(sagari), 0), im])[:H] if sagari >= 1 else im
    for i in range(12): y0 = 640 + (i * 47) % 190; x0 = (i * 419) % 1800 + 60; x, y = P(x0, y0); cv2.line(im, (int(x), int(y)), (int(x + 60 * z), int(y)), (226, 176, 70), max(int(3 * z), 2), cv2.LINE_AA) if y < H and 650 < y0 < 800 else None
    if tori:
        for x, y, s, mk, rot in kai_list(t, sagari): wa(im, x, y, s, mk, rot=rot)
    g = seg(t, M['ジブラルタル'], M['スペインへ'] + 0.6)
    return im if not chizu else mini2(im, C, (-5, 32), 26, lambda m, P_: sen(m, P_, R, 0.35 + 0.65 * g, w=9, hamon_u=None), pop(t, M['だから'] + 0.75, T_ORI - 0.1), box=(1410, 64, 440, 330))
def kai_list(t, sagari=0.0):                                            # 群れは奥（北）へすべっていく。カメラは後ろからついていく
    u = seg(t, T_KAI - 0.5, T_ORI + 0.9); return [(960 + 760 * a * lerp(1.0, 0.72, u) + 14 * math.sin(t * 0.9 + i), lerp(560, 430, u) + 250 * b * lerp(1.0, 0.7, u) + 10 * math.sin(t * 1.1 + i * 2) + 1.15 * sagari, (0.44 + 0.2 * b) * s * lerp(1.15, 0.8, u), 270 + 26 * a + 8 * math.sin(t * 0.5 + i), 3 * math.sin(t * 0.7 + i)) for i, (a, b, s) in enumerate(sorted(KMURE, key=lambda m: m[1]))]
_g = (KAI[..., 1] < 212).astype(np.uint8); _g[:360] = 0; _g = cv2.medianBlur(_g, 5); KMASK = cv2.GaussianBlur(np.maximum.accumulate(_g, 0) * 255, (0, 0), 0.8);      # 遠くの青い山なみから下が地面
T_K0, T_K1 = T_KUMO - 1.25, T_KUMO + 0.75
def tsunagi_kai(t):
    """輪をかいて昇りきる → 草原は下へ消えて空だけに → 同じ鳥たちが北へ向きを変え、下から海峡が見えてくる（鳥は画面に出たまま）"""
    im = sora(t, False, smooth(seg(t, T_K0, T_KUMO - 0.25))); k = seg(t, T_KUMO - 0.35, T_K1)
    if k > 0: u = seg(t, T_KAI - 0.5, T_ORI + 0.9) ** 1.25; m = cam(cv2.cvtColor(KMASK, cv2.COLOR_GRAY2BGR), 960, lerp(560, 500, u), lerp(1.0, 2.35, u))[0][..., 0]; im = noboru(im, kaikyou(t, False, 0, False), m, k, 760, agaru=1100, chuo=True)
    A = sorted(wa_list(t), key=lambda q: q[1]); B = kai_list(t); lead = max(range(len(B)), key=lambda i: -abs(B[i][0] - 960) - abs(B[i][1] - 560) * 0.3); rest = sorted([b for i, b in enumerate(B) if i != lead], key=lambda q: q[0]); x, y, s, mk = shu_wa(t); P = [((x, y, s, mk, 0.0, 0.0), B[lead])] + [((q[1], q[2], q[3], q[4], 0.0, 0.22 * (1 - q[0])), b) for q, b in zip(A, rest)]; D = []
    for i, (a, b) in enumerate(P): e = smooth(seg(t, T_K0 + 0.05 * i, T_K1 - 0.35 + 0.025 * i)); D.append((lerp(a[2], b[2], e), lerp(a[0], b[0], e), lerp(a[1], b[1], e), kakumaze(a[3], b[3], e), b[4] * e, a[5] * (1 - e)))
    for s, x, y, mk, rot, us in sorted(D): wa(im, x, y, s, mk, rot=rot, usui=us)
    return im
# ---- 4・5. スペインの丘 → ごみの埋立地（12月24日のメモ：鳥とごみの重なりがおかしい・手前の鳥がじゃま）----
#   作り直し：ごみを奥・中・手前の3本の帯に分けた。鳥は ①平らにならした土の上（足が見える・影がつく） ②帯のふちの向こう（足はごみにかくれる）にだけ置く。ごみ袋の上には立たせない。はじめのうちは手前に鳥を置かない
GOMI = art('sj25_gomi_bg2.png')[:936]; _so = art('sj25_gomi_so.png'); _al = np.clip(1 - (np.minimum(_so[..., 0], _so[..., 2]).astype(np.float32) - _so[..., 1]) / 110.0, 0, 1); OBI = []
for y0, y1 in ((190, 240), (425, 526), (676, 901)): c = fuchi((_so[y0:y1], _al[y0:y1])); OBI.append((cv2.resize(c[0], None, fx=1920 / 1672.0, fy=1920 / 1672.0, interpolation=cv2.INTER_CUBIC), cv2.resize(c[1], None, fx=1920 / 1672.0, fy=1920 / 1672.0)))
OBIY = (800, 905, 1090)                                                # 帯の下のふち（絵の座標）
T95, T14 = M['1995年'], M['2014年']; _g = np.random.RandomState(14)
def narabi(y0, y1, n, x0, x1, t0, t1, ma, yoke=()):                              # たがいに重ならないように並べる：(x, y, 着く時刻, 向き, しぐさのずれ)
    L = []
    for _ in range(9000):
        x, y = _g.uniform(x0, x1), _g.uniform(y0, y1)
        if all(abs(x - q[0]) > ma for q in L) and all(abs(x - q[0]) > 92 for q in yoke): L.append([x, y])
        if len(L) >= n: break
    k = _g.permutation(len(L)); return [(x, y, lerp(t0, t1, k[i] / max(len(L) - 1, 1)), _g.choice([1, 1, -1]), _g.uniform(0, 6)) for i, (x, y) in enumerate(L)]
HAJI = [(930, 612, -1, 1, 0.3), (610, 600, M['ところが'] + 1.5, 1, 1.1), (1250, 606, M['冬を越すコウノトリ'] + 0.4, -1, 2.2)]
OKU = narabi(556, 584, 9, 90, 1600, T14 - 0.7, T14 + 1.6, 128, HAJI); NAKA = narabi(596, 622, 7, 120, 1830, T14 - 0.5, T14 + 2.0, 185, HAJI + OKU)      # 1羽ずつ見分けられるように、どの鳥とも重ねない
GOMI1 = narabi(862, 872, 6, 120, 1800, T_WAKE + 1.0, T_WAKE + 2.4, 215, [(v + d,) for v in (330, 1010, 1560) for d in (-60, 0, 60)]); GOMI2 = [(330, 1010, T_WAKE + 1.7, 1, 0.8), (1010, 1020, T_WAKE + 2.6, -1, 3.0)]     # ごみの帯の向こう（カメラが引いたあとに降りてくる）
def ookisa(y): return 0.27 + 0.10 * ((y - 556) / 66.0)
def shigusa(im, sx, sy, s, mk, t, ph, mul=None, kage=True, ue=False):
    c = (t * 0.6 + ph) % 5.0; k = 0
    if kage: cv2.ellipse(im, (int(sx), int(sy)), (int(70 * s), max(int(8 * s), 2)), 0, 0, 360, tuple(int(v * (m if mul else 1)) for v, m in zip((104, 138, 190), mul or (1, 1, 1))), -1, cv2.LINE_AA)
    for a, b, q in ((0.0, 1.7, 0), (1.7, 1.8, 1), (1.8, 2.7, 2), (2.7, 2.8, 1), (2.8, 5.0, 0)):
        if a <= c < b: k = q
    if not kage and k == 2: k = 1                                        # ごみの向こうの鳥は、頭がかくれないように首を前へ出すだけ
    shigusa8(im, sx, sy, s, k, mk, mul, sy=1 + 0.008 * math.sin(t * 4 + ph), rot=2.5 * math.sin(t * 10 + ph) if k == 2 else 0)
def tori1(im, t, P, z, q, s0, mul=None, kage=True):
    x, y, tc, mk, ph = q; s = s0 * z; sx, sy = P(x, y); u = t - tc + 1.0
    if u < -0.7: return
    if u < 0: wk = -u / 0.7; HK.draw(im, sx + mk * (330 + 620 * wk) * (s / 0.4), sy - (330 + 150 * wk) * (s / 0.4), FC * s * 1.15, t, k=4, muki=mk, mul=mul); return            # すべって近づく
    if u < 1.65: chakuchi(im, sx, sy, s, u, (sx + mk * 330 * (s / 0.4), sy - 330 * (s / 0.4)), mk, mul); return
    shigusa(im, sx, sy, s, mk, t - tc if tc > 0 else t, ph if tc < 0 else 0.0, mul, kage)
KURE = (0.52, 0.42, 0.50)                                              # 日が暮れたときの色（BGR）
def gomi(t):
    w = smooth(seg(t, T_WAKE, T_WAKE + 1.5)); im, P, z = cam(GOMI, 960, lerp(430, 540, w), lerp(1.75, 1.0, w)); kumo(im, 300 + 14 * t, lerp(150, 90, w), lerp(0.9, 0.55, w), (252, 244, 232), (244, 230, 212)); kumo(im, 1250 + 9 * t, lerp(260, 170, w), lerp(0.55, 0.35, w), (252, 244, 232), (244, 230, 212))
    k = smooth(seg(t, T_KURE, T_END)); mul = iro_mix((1, 1, 1), KURE, k)
    for q in sorted(OKU + NAKA + HAJI, key=lambda b: b[1]): tori1(im, t, P, z, q, ookisa(q[1]))
    def obi(i):
        x, y = P(960, OBIY[i]); put(im, OBI[i], x, y, z, anchor=(OBI[i][0].shape[1] / 2.0, OBI[i][0].shape[0]))
    obi(0)
    for q in GOMI1: tori1(im, t, P, z, q, 0.52, kage=False)
    obi(1)
    for q in GOMI2: tori1(im, t, P, z, q, 0.80, kage=False)
    if t > T_KAYO:                                                      # 遠くの町のほうから1羽が通ってくる → 手前のごみの向こうへ降りる
        u = seg(t, T_KAYO, T_KAYO + 2.0); gx, gy, s = 1560, 1015, 0.86; p0 = (gx + 330, gy - 640)
        if u < 1: e = u ** 1.6; HK.draw(im, lerp(1500, p0[0], u) - 330 * math.sin(math.pi * u) * (1 - u) + 260 * math.sin(math.pi * u), lerp(395, p0[1], u) - 40 * math.sin(math.pi * u), lerp(0.10, FC * s, e), t, hz=2.5, utsu=(4, 1.5), usui=0.45 * (1 - u) ** 2)
        elif t < T_KAYO + 3.65: chakuchi(im, gx, gy, s, t - T_KAYO - 2.0, p0)
        else: shigusa(im, gx, gy, s, 1, t - T_KAYO - 3.65, 0.0, kage=False)
    obi(2)
    if k > 0:
        im = iro(im, mul, (18 * k, 0, 10 * k)); g = np.zeros((H, 1, 3), np.float32); a_ = np.clip(1 - np.abs(np.arange(H) - 420) / 210.0, 0, 1)[:, None] * k; g[:, 0] = a_ * np.array((12, 34, 84), np.float32)
        im = cv2.add(im, np.repeat(np.clip(g, 0, 255).astype(np.uint8), W, axis=1))                  # 地平線の上にだけ夕焼けが残る
    return im
GMASK = sorakesu(GOMI); _gm = cam(cv2.cvtColor(GMASK, cv2.COLOR_GRAY2BGR), 960, 430, 1.75)[0][..., 0]
def frame(t):
    if t < T_SORA: return sougen(t)
    if t < T_K0: return sora(t)
    if t < T_K1: return tsunagi_kai(t)
    if t < T_ORI: return kaikyou(t)
    k = seg(t, T_ORI, T_ORI + 1.15)                                      # 群れを追ってカメラが降りる：手前の丘が下からせり上がり、海と群れはその向こうへかくれる
    if k < 1: return noboru(kaikyou(t, True, 420 * smooth(k)), gomi(t), _gm, k)
    return gomi(t)
if __name__ == '__main__': run(frame, T_END, 'sj25')
