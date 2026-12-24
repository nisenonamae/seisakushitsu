# sj25「コウノトリ（帰らない鳥）」（4-13。2版＝下絵 4-13-1〜5。1版は git の履歴）
# 切り替えなし：4-12 の草原の中を、奥を歩くコウノトリへ寄る → 駆けて飛び立つのをカメラが追って上へ → 群れが輪をかいて昇る → 雲を抜けると足もとに海峡 → 群れとすべって渡る
#   → 降りた先はスペインの丘（ごみはまだ見せない：カメラが上半分だけを見ている）。鳥が増えていく → 「理由は」でカメラが引くと、足もとはごみの山 → 遠くから1羽が通ってくる → 日が暮れる（4-14 の夜空へ）
# 要確認：鳥の数は絵としての形（3羽 → 36羽＝およそ12倍）・道すじはおおよそ
from ryo_b import *
M, T_END = narr('sj25'); M24, E24 = narr('sj24'); U24 = E24 - (M24['草原の向こう'] - 0.3)          # 4-12 の最後の1コマの続きから始める
HT = tori('sj24_hitaki.png'); SOU, KAI, GOMI = art('sj24_sougen.png'), art('sj25_kaikyou.png'), art('sj25_gomi.png')
C = Chizu(-25.0, 25.0, 8.0, 52.0, 44.0); R = C.michi([(-10, 14), (-9, 24), (-6.5, 32), (-5.6, 35.9), (-5, 38.5), (-4, 40)])
T_HASHI, T_TOBI, T_SORA = M['春、'] - 0.25, M['春、'] + 0.75, M['春、'] + 1.0     # 駆けだす・足が離れる・カメラが上がり始める
T_KUMO, T_KAI = M['だから'] + 0.05, M['だから'] + 0.05                       # 雲のまん中（ここで海峡に替わる）
T_ORI, T_WAKE, T_KAYO, T_KURE = M['ところが'] - 0.25, M['理由は'] - 0.05, M['巣から'] - 0.2, M['ずっと'] - 0.2
# ---- 1. 草原 ----
X0, Y0 = 1500 - 40 * U24, 760.0; SC0 = 0.42
def michi_x(t):                                                       # 歩いた長さ（絵の座標）。はじめはゆっくり、駆けだすと速く
    d = 40 * min(t, T_HASHI)
    if t > T_HASHI: u = t - T_HASHI; d += 40 * u + 210 * u * u
    return d
def sougen(t, tori=True):
    e = smooth(seg(t, 0.05, 2.3)); z = lerp(1.0, 2.5, e); d = michi_x(t); x = X0 - d
    u = max(t - T_TOBI, 0.0); cx, cy = lerp(960, x - 40 + 60 * seg(t, T_HASHI, T_TOBI + 0.6), e), lerp(540, 640, e); im, P, z = cam(SOU, cx, cy, z)
    th = 0.75                                                          # 小鳥は飛び立って左へ抜ける（コウノトリの前をふさがない）
    if t < th: HT.tatsu(im, *P(900, 905), 0.75 * z, 0, -1 if t < 0.45 else 1, sy=1 + 0.012 * math.sin(t * 5))
    elif t < th + 1.2: q = t - th; hx, hy = P(900 - 520 * q - 500 * q * q, 905 - 110 - 330 * q); HT.tobu(im, hx, hy, 0.75 * z, t, hz=9, rot=14)
    sx, sy = P(x, Y0); s = SC0 * z; global SHU; SHU = (sx, sy, s, u)
    if not tori: return im
    cv2.ellipse(im, (int(sx + 4), int(sy + 3)), (int(74 * s), max(int(9 * s), 2)), 0, 0, 360, (72, 140, 200), -1, cv2.LINE_AA) if u <= 0.0 else None
    if t < T_HASHI: aruku(im, sx, sy, s, d); return im
    if u <= 0:                                                          # 駆けながら翼を打つ：足は計算、体は羽ばたきの絵
        aruku(im, sx, sy, s, d); return im
    shuyaku(im, t); return im
def shuyaku(im, t):                                                     # 飛び立った主役：草原から空まで、1本の線で飛ばす（画面の座標）
    sx, sy, s, u = SHU if t < T_SORA + 1.0 else (SX1, SY1, SS1, t - T_TOBI); v = seg(t, T_TOBI + 0.15, T_SORA + 0.9); e = smooth(v); q = smooth(seg(t, T_SORA + 1.2, T_SORA + 3.0))
    x0, y0 = sx - 120 * s, sy - 150 * s - 110 * u - 300 * u * u; x, y = lerp(x0, 760, e), lerp(max(y0, 420), 470, e)
    x, y, s = lerp(x, 560, q), lerp(y, 330, q), lerp(s, 0.62, q)
    if q < 1: KOU.tobu(im, x, y + 8 * math.sin(t * 2), s, t, ph=0.1, hz=2.6, rot=12 - 7 * v)
    else: w = t - T_SORA - 3.0; wa(im, x + 160 - 260 * math.sin(w * 0.5), y + 20 - 24 * w, 0.62, -40 * w)
# ---- 2. 上昇気流 ----
_r = np.random.RandomState(8); MURE = [(_r.uniform(0, 360), 210 + 26 * i, _r.uniform(-1, 1), 0.92 + 0.05 * (i % 4)) for i in range(13)]
SKY = (244, 170, 100)
def sora(t):
    u = t - T_SORA; im = miageru(sougen(t, False), seg(u, 0, 1.0), SKY) if u < 1.0 else np.repeat(np.clip(np.array(SKY, np.float32) + (np.array(BOT, np.float32) - SKY) * np.linspace(0.47, 1.0, H, dtype=np.float32)[:, None], 0, 255).astype(np.uint8)[:, None, :], W, axis=1)
    k = smooth(seg(u, 1.6, 5.0)); hy = 1130 - 270 * smooth(seg(u, 0.75, 1.9)) + 170 * k                  # 見上げたあと、カメラが水平に戻って遠い地平線が見え、昇るにつれて下がっていく
    if hy < H:
        cv2.rectangle(im, (0, int(hy) + 4), (W, H), (92, 176, 232), -1)
        for i, (yy, c) in enumerate(((0, (176, 190, 214)), (26, (108, 186, 236)), (70, (80, 160, 218)), (140, (70, 146, 206)))):
            xs = np.arange(0, W + 41, 40); y = hy + yy * (1 - 0.45 * k) + 7 * np.sin(xs * 0.006 * (1 + 0.3 * i) + i * 2); cv2.fillPoly(im, [np.vstack([np.stack([xs, y], 1), [[W, H + 9], [0, H + 9]]]).astype(np.int32)], c, cv2.LINE_AA)
        for i in range(16): x = (i * 331) % W; s = (0.5 + 0.12 * (i % 4)) * (1 - 0.45 * k); y = hy + (34 + (i * 53) % 90) * (1 - 0.45 * k); cv2.ellipse(im, (x, int(y)), (int(30 * s), int(9 * s)), 0, 0, 360, (84, 138, 128), -1, cv2.LINE_AA); cv2.line(im, (x, int(y)), (x, int(y + 16 * s)), (78, 104, 124), max(int(4 * s), 1))
    for x, y, s, v in ((260, -460, 1.5, 230), (1440, -330, 1.2, 190), (1250, -820, 1.9, 220), (60, -900, 1.4, 200), (820, -1150, 1.2, 210)): kumo(im, x, y + v * u, s)
    L = []; ok = 760 * (1 - smooth(seg(u, 0.2, 1.7)))                    # 群れは、見上げたカメラの上のほうから見えてくる
    for i, (ph, r_, hh, sc) in enumerate(MURE):                         # 輪：上ほど大きい。向きは進む向き（円の接線）
        td = ph + 58 * u * (330 / r_) ** 0.3; th = math.radians(td); d = 0.5 + 0.5 * math.sin(th)
        L.append((d, 1000 + 1.55 * r_ * math.cos(th), 900 - 58 * i - 34 * u + 0.30 * r_ * math.sin(th) + 12 * math.sin(t * 0.8 + i) - ok, (0.27 + 0.030 * i) * sc * (0.86 + 0.28 * d), 90 - td))
    for d, x, y, sc, mk in sorted(L): wa(im, x, y, sc, mk, usui=0.22 * (1 - d))
    shuyaku(im, t); return im
sougen(T_SORA + 1.0, False); SX1, SY1, SS1, _ = SHU; BOT = tuple(float(v) for v in sougen(T_SORA + 1.0, False)[0].mean(0))
# ---- 3. 海峡 ----
_k = np.random.RandomState(3); KMURE = [(-0.02, 0.0, 1.0)] + [(_k.uniform(-1, 1), _k.uniform(-0.25, 1), _k.uniform(0.6, 0.95)) for _ in range(12)]
def kaikyou(t, chizu=True, sagari=0.0):
    u = seg(t, T_KAI - 0.5, T_ORI + 0.9); e = u ** 1.25; z = lerp(1.0, 2.35, e); im, P, z = cam(KAI, 960, lerp(560, 500, e), z); im = np.vstack([np.repeat(im[:1], int(sagari), 0), im])[:H] if sagari >= 1 else im
    for i in range(12): y0 = 640 + (i * 47) % 190; x0 = (i * 419) % 1800 + 60; x, y = P(x0, y0); cv2.line(im, (int(x), int(y)), (int(x + 60 * z), int(y)), (226, 176, 70), max(int(3 * z), 2), cv2.LINE_AA) if y < H and 650 < y0 < 800 else None
    for i, (a, b, s) in enumerate(sorted(KMURE, key=lambda m: m[1])):    # 群れは奥（北）へすべっていく。カメラは後ろからついていく
        x = 960 + 760 * a * lerp(1.0, 0.72, u) + 14 * math.sin(t * 0.9 + i); y = lerp(560, 430, u) + 250 * b * lerp(1.0, 0.7, u) + 10 * math.sin(t * 1.1 + i * 2) + 1.15 * sagari; wa(im, x, y, (0.44 + 0.2 * b) * s * lerp(1.15, 0.8, u), 270 + 26 * a + 8 * math.sin(t * 0.5 + i), rot=3 * math.sin(t * 0.7 + i))
    g = seg(t, M['ジブラルタル'], M['スペインへ'] + 0.6)
    return im if not chizu else mini2(im, C, (-5, 32), 26, lambda m, P_: sen(m, P_, R, 0.35 + 0.65 * g, w=9, hamon_u=None), pop(t, M['だから'] + 0.75, T_ORI - 0.1), box=(1410, 64, 440, 330))
# ---- 4・5. スペインの丘 → ごみの山 ----
_g = np.random.RandomState(14); T95, T14 = M['1995年'], M['2014年']
def _tachi():                                                          # (x, y, 着く時刻, 向き, しぐさの位相, 種類)
    L = [(930, 660, -1, 1, 0.3), (560, 640, M['ところが'] + 1.3, 1, 1.1), (1330, 650, M['冬を越す'] if '冬を越す' in M else M['冬を越すコウノトリ'] + 0.3, -1, 2.2)]
    ys = np.concatenate([np.linspace(575, 700, 17), np.linspace(720, 940, 16)]); xs = (np.arange(33) * 683 + 140) % 1800 + 60
    for i, (x, y) in enumerate(zip(xs, ys)): L.append((x + _g.uniform(-30, 30), y, T14 - 0.35 + 2.6 * ((i * 11) % 33) / 33.0, _g.choice([1, 1, -1]), _g.uniform(0, 6)))
    return sorted(L, key=lambda b: b[1])
TACHI = _tachi()
def ookisa(y): return 0.24 + 0.46 * ((y - 560) / 400.0)
def shigusa(im, sx, sy, s, mk, t, ph, mul=None):
    c = (t * 0.55 + ph) % 4.0; k, rot, dy = 0, 0.0, 1 + 0.01 * math.sin(t * 4 + ph)
    if c > 3.0: k = 3; rot = 3 * math.sin(t * 9 + ph)                    # つつく
    elif c > 2.86: k = 0; rot = -9 * (c - 2.86) / 0.14; dy = 0.95         # つつく前に体を前へ倒す
    elif c < 0.10: k = 0; rot = -9 * (1 - c / 0.10); dy = 0.95
    sp = KOU.sp[k]; an = KOU.ft[k]
    if mul: sp = (iro(sp[0], mul), sp[1])
    if mk < 0: sp = flip(sp); an = (sp[0].shape[1] - an[0], an[1]); rot = -rot
    put(im, sp, sx, sy, s, anchor=an, sy=dy, rot=rot)
KURE = (0.52, 0.42, 0.50)                                              # 日が暮れたときの色（BGR）
def gomi(t):
    w = smooth(seg(t, T_WAKE, T_WAKE + 1.5)); im, P, z = cam(GOMI, lerp(960, 960, w), lerp(381, 540, w), lerp(2.1, 1.0, w)); kumo(im, 300 + 14 * t, lerp(150, 60, w), lerp(0.9, 0.55, w), (252, 244, 232), (244, 230, 212)); kumo(im, 1250 + 9 * t, lerp(260, 130, w), lerp(0.55, 0.35, w), (252, 244, 232), (244, 230, 212))
    k = smooth(seg(t, T_KURE, T_END)); mul = iro_mix((1, 1, 1), KURE, k)
    for x, y, tc, mk, ph in TACHI:
        s = ookisa(y) * z; sx, sy = P(x, y)
        if t < tc - 0.9: continue
        if t < tc:                                                      # 上から、翼を広げてすべり降りてくる → 体を起こして打つ → 着く
            u = seg(t, tc - 0.9, tc); e = 1 - (1 - u) ** 2; mx, my = sx + mk * 620 * (1 - e), sy - 190 * s - 430 * (1 - e) ** 1.2
            if u < 0.62: sp = KOU.sp[6]; an = KOU.hb[2]; put(im, sp if mk > 0 else flip(sp), mx - mk * 150 * s, my, s, anchor=an if mk > 0 else (sp[0].shape[1] - an[0], an[1]), rot=-mk * 10)
            else: KOU.tobu(im, mx - mk * 110 * s, my + 20 * s, s, t, ph=ph, hz=4.0, rot=mk * 26 * seg(u, 0.62, 0.9), muki=mk)
            continue
        q = t - tc
        if q < 0.35 and tc > 0: sq = 1 - 0.12 * math.exp(-q * 9) * math.cos(q * 20); KOU.tatsu(im, sx, sy, s, 0, mk, sx=2 - sq, sy=sq)
        else: shigusa(im, sx, sy, s, mk, t, ph)
    if t > T_KAYO:                                                      # 遠くの町のほうから1羽が通ってくる → 手前へ大きくなって降りる
        u = seg(t, T_KAYO, T_KAYO + 2.7); s = lerp(0.15, 0.80, u ** 1.7); x = lerp(1060, 1290, u) + 210 * math.sin(math.pi * u) ; y = lerp(395, 760, u ** 2.0) - 150 * math.sin(math.pi * u) * (1 - u); gx, gy = 1290, 985
        if u < 0.80: wa(im, x, y, s, 60 - 50 * u, rot=4 * math.sin(t * 1.3), usui=0.5 * (1 - u) ** 2)
        elif u < 1: v = seg(u, 0.80, 1.0); KOU.tobu(im, lerp(x, gx, v) - 110 * s, lerp(y, gy - 150 * 0.8, v), s, t, hz=4.0, rot=24 * v)
        else: q = t - T_KAYO - 2.7; aruku(im, gx - 46 * min(q, 1.6), gy, 0.80, 46 * min(q, 1.6), tatsu=smooth(seg(q, 1.3, 1.7)))
    if k > 0:
        im = iro(im, mul, (18 * k, 0, 10 * k)); g = np.zeros((H, 1, 3), np.float32); a_ = np.clip(1 - np.abs(np.arange(H) - 380) / 210.0, 0, 1)[:, None] * k; g[:, 0] = a_ * np.array((12, 34, 84), np.float32)
        im = cv2.add(im, np.repeat(np.clip(g, 0, 255).astype(np.uint8), W, axis=1))                  # 地平線の上にだけ夕焼けが残る
    return im
GMASK = sorakesu(GOMI); _gm = cam(cv2.cvtColor(GMASK, cv2.COLOR_GRAY2BGR), 960, 381, 2.1)[0][..., 0]
def frame(t):
    if t < T_SORA: return sougen(t)
    if t < T_KUMO + 0.55: return kumo_nuke(sora(t) if t < T_KUMO else kaikyou(t), nuke_u(t, T_KUMO))
    if t < T_ORI: return kaikyou(t)
    k = seg(t, T_ORI, T_ORI + 1.15)                                      # 群れを追ってカメラが降りる：手前の丘が下からせり上がり、海と群れはその向こうへかくれる
    if k < 1: return noboru(kaikyou(t, True, 420 * smooth(k)), gomi(t), _gm, k)
    return gomi(t)
if __name__ == '__main__': run(frame, T_END, 'sj25')
