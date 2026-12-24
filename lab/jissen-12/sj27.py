# sj27「アマツバメ（降りない鳥）」（4-15。2版＝下絵 4-15-1〜5。1版は git の履歴）
# コウモリの木に朝が来る → カメラが見上げると、コウノトリが横切る。ついて行くと夜明けのドイツ → 村の屋根の巣へ降りる → 鎌の形の鳥が何度もかすめる → その1羽にカメラが乗りかえる
#   → 鳥は画面のまん中のまま、下の景色だけが村 → 雲 → アフリカの森に変わる → 昼・夕・夜・朝がめぐる（10か月）→ 村へ戻る。巣で休むコウノトリの上を、暮れる空へ昇っていく
# 要確認：背中の小さな光（記録計）は説明のための形
from ryo_b import *
M, T_END = narr('sj27'); ASA, AFR, YANE = art('sj27_asa.png')[:936], art('sj27_afurika.png')[:936], art('sj27_yane.png'); NEST = (648.0, 640.0)
AMA = bu('sj27_ama.png'); AH = [TR.hashi(s) for s in AMA]
T_YANE, T_KAMA, T_NORI, T_KUMO, T_MUSHI, T_KIROKU, T_10, T_MODO, T_YASUMU = M['コウノトリが巣'] - 0.35, M['鎌の形'] - 0.1, M['アマツバメ'] + 0.1, M['アフリカで'] - 0.15, M['食べるのも'] - 0.1, M['スウェーデン'], M['10か月'] - 0.2, M['ここまで'] - 0.1, M['この鳥は休む'] - 0.1
AMASK, YMASK = sorakesu(ASA), sorakesu(YANE)
def men(m, *a): return cam(cv2.cvtColor(m, cv2.COLOR_GRAY2BGR), *a)[0][..., 0]
def ama(im, t, x, y, sc, k=None, rot=0.0, muki=1, hz=8.0, ph=0.0, mul=None):       # 打ってはすべる（打つ 0.7秒・すべる 0.6秒くらい）
    if k is None:
        c = (t * 0.75 + ph) % 1.0; k = (0, 1, 2, 3)[int(t * hz * 4 + ph * 9) % 4] if c < 0.55 else (1 if (t * 0.75 + ph) % 3 < 2 else 4)
    sp, an = AMA[k], AH[k]
    if mul: sp = (iro(sp[0], mul), sp[1])
    if muki < 0: sp = flip(sp); an = (sp[0].shape[1] - an[0], an[1]); rot = -rot
    put(im, sp, x + muki * -1 * 0, y, sc, anchor=an, rot=rot)
# ---- 1. 朝 → ドイツ ----
def ki_asa(t):
    import sj26 as S6
    im = S6.frame(S6.T_END - 0.03); k = smooth(seg(t, 0, 0.7)); return iro(im, iro_mix((1, 1, 1), (1.5, 1.75, 2.1), k), (30 * k, 26 * k, 44 * k))
ATOP = tuple(float(v) for v in ASA[4].mean(0)); ABOT = tuple(float(v) for v in ASA[500, 700:900].mean(0))
def asa_cam(t): u = seg(t, 0.3, T_YANE + 0.9); e = u ** 1.6; return lerp(1080, 1190, e), lerp(540, 600, e), lerp(1.12, 2.1, e)
T_HA = 0.62                                                            # 木の葉の中を抜けて、森の上へ出る
def tobi(t):
    im = ki_asa(t) if t < T_HA else cam(ASA, *asa_cam(t))[0]
    return kumo_nuke(im, nuke_u(t, T_HA, 0.62), (58, 96, 58), (44, 72, 40), seed=4)
def kou_pos(t):                                                         # コウノトリ：右から入って画面のまん中 → 巣へ
    e = smooth(seg(t, 0.45, 1.75)); x, y, s = lerp(2350, 880, e), lerp(420, 400, e) + 12 * math.sin(t * 1.6), 0.92; d = smooth(seg(t, T_YANE, T_YANE + 1.55)); return lerp(x, NEST[0] - 30, d), lerp(y, NEST[1] - 130, d) - 90 * math.sin(math.pi * d) * (1 - d), lerp(s, 0.62, d)
# ---- 2. 村の屋根 ----
def nest_kou(im, t, P, z, mul=None):
    c = (t * 0.5) % 4.2; k, rot, sy = 0, 1.2 * math.sin(t * 0.9), 1 + 0.012 * math.sin(t * 4)
    if 2.4 < c < 3.3: k, rot = 3, 3 * math.sin(t * 7)                     # 巣の枝を直す
    sp = (iro(KOU.sp[k][0], mul), KOU.sp[k][1]) if mul else KOU.sp[k]; put(im, sp, *P(*NEST), 0.62 * z, anchor=KOU.ft[k], rot=rot, sy=sy)
MAI = [(0.0, 430, 150, 0.62, 1), (0.5, 250, 110, 0.44, -1), (1.1, 330, 190, 0.52, 1), (1.7, 160, 90, 0.34, -1), (2.3, 380, 130, 0.40, 1), (0.8, 210, 160, 0.36, 1)]
def mau(im, t, t0, n=6):                                                # 屋根のまわりを鳴き交わしながら群れで飛び回る（速い）。右から左へ、折り返しては戻る
    for i, (ph, y, am, s, mk) in enumerate(MAI[:n]):
        per = 1.9 + 0.23 * i; q = ((t - t0) / per + ph * 0.7) % 2.0
        if t - t0 < ph * 0.6: continue
        m = 1 if q < 1 else -1; u = q % 1.0; x = lerp(2250, -330, u) if m > 0 else lerp(-330, 2250, u); yy = y + am * math.sin(u * math.pi * (1.3 + 0.3 * i) + i) * 0.7; dy = am * math.cos(u * math.pi * (1.3 + 0.3 * i) + i) * math.pi * 1.3 / 2580 * 0.7
        k = 5 if 0.42 < (u + 0.13 * i) % 0.7 < 0.6 else None; ama(im, t, x, yy, s, k, rot=-math.degrees(math.atan(dy)) * (1 if m > 0 else 1) * 1.0, muki=m, ph=ph)
def yane(t, cx=960, cy=540, z=1.0): return cam(YANE, cx, cy, z)
def shu(t):                                                             # 主役のアマツバメ（画面の座標・大きさ）：右奥からかすめて来て、画面のまん中に落ち着く
    u = seg(t, T_KAMA + 1.55, T_NORI + 0.45); e = 1 - (1 - u) ** 2.2; return lerp(2500, 720, e) + 16 * math.sin(t * 0.9), lerp(90, 430, e) + 14 * math.sin(t * 1.3), lerp(0.7, 1.18, smooth(u))
def mura(t):
    k = seg(t, T_NORI + 0.3, T_NORI + 1.5); im, P, z = yane(t)
    d = seg(t, T_YANE, T_YANE + 0.9)
    if t > T_YANE + 1.55: nest_kou(im, t, P, z)
    if t > T_KAMA: mau(im, t, T_KAMA, 6 if t < T_NORI else 6)
    if d < 1: im = noboru(cam(ASA, *asa_cam(t))[0], im, men(YMASK, 960, 540, 1.0), d, 900)
    if t < T_YANE + 1.55: x, y, s = kou_pos(t); w = seg(t, T_YANE + 1.0, T_YANE + 1.55); KOU.tobu(im, x - 110 * s, y, s, t, hz=2.4 + 1.8 * w, rot=20 * w)
    return miageru(im, k, SORA_T) if k > 0 else im
SORA_T = (236, 176, 128); YTOP = YANE[2].astype(np.float32).mean(0)
# ---- 3. 空の旅 ----
_r = np.random.RandomState(5); KU = [(_r.uniform(0, 3000), _r.uniform(60, 900), _r.uniform(0.5, 1.7)) for _ in range(12)]
def nagare(im, t, v=1.0, col=(252, 246, 238), kg=(238, 222, 206), n=12, ymax=1e9):
    for x, y, s in KU[:n]:
        if y < ymax: kumo(im, (x + (180 + 420 * s) * v * t) % 3100 - 500, y, s, col, kg)
    return im
def sora1(t):
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None]; c = np.array(SORA_T, np.float32) * (1 - 0.5 * g) + YTOP * (0.5 * g); im = np.repeat(np.clip(c, 0, 255).astype(np.uint8)[:, None, :], W, axis=1); return nagare(im, t)
HARU = [((1.0, 1.0, 1.0), (0, 0, 0)), ((0.62, 0.80, 1.06), (0, 0, 26)), ((0.42, 0.26, 0.20), (22, 6, 2)), ((0.86, 0.82, 1.02), (6, 0, 16))]        # 昼・夕・夜・朝
def meguri(t): u = seg(t, T_10, T_MODO); return 6.0 * (0.25 * u + 0.75 * u * u * (3 - 2 * u)) if u > 0 else 0.0                                  # 昼と夜が何回めぐったか
def afurika(t):
    u = t - T_KUMO; im, P, z = cam(AFR, 1150 - 26 * u, 560, 1.24); nagare(im, t, 1.0, n=5, ymax=330); ph = meguri(t) % 1.0
    if ph > 0:
        i = int(ph * 4) % 4; f = smooth(ph * 4 - int(ph * 4)); (m0, a0), (m1, a1) = HARU[i], HARU[(i + 1) % 4]; im = iro(im, iro_mix(m0, m1, f), iro_mix(a0, a1, f)); nt = max(0.0, -math.cos(2 * math.pi * ph)); hy = P(0, 540)[1]
        if nt > 0.25:
            for k in range(70): x, y = (k * 397 + 40 * t) % W, (k * 211) % int(hy - 60); cv2.circle(im, (int(x), int(y)), 1 + k % 2, tuple(int(v) for v in np.array((230, 214, 200)) * nt), -1, cv2.LINE_AA)
    for k0, c0, r in ((0.0, (206, 240, 255), 60), (0.5, (226, 240, 246), 48)):                                                                     # 日と月が、右から左へ何度もわたる
        q = ((ph - k0 + 0.5) % 1.0) - 0.5
        if t > T_10 - 0.1 and abs(q) < 0.26: cv2.circle(im, (int(960 - 3700 * q), int(560 - 440 * math.cos(math.pi * q / 0.52))), r, c0, -1, cv2.LINE_AA)
    return im, ph
MUSHI = [(_r.uniform(0, 1), _r.uniform(-150, 150), _r.uniform(3, 6)) for _ in range(16)]
def tabi(t):
    im, ph = (sora1(t), 0.0) if t < T_KUMO else afurika(t)
    im = kumo_nuke(im, nuke_u(t, T_KUMO, 0.5), ue=False) if t < T_KUMO + 0.5 else im
    if T_KUMO - 0.12 < t < T_KUMO + 0.12: pass
    x, y, s = shu(t); nt = max(0.0, -math.cos(2 * math.pi * ph)) if ph else 0.0; mul = iro_mix((1, 1, 1), (1.5, 1.2, 1.1), nt) if nt > 0.02 else None; g = seg(t, T_MUSHI, T_MUSHI + 0.2) * (1 - seg(t, T_KIROKU - 0.2, T_KIROKU)); hit = False
    if g > 0:                                                               # 虫の中へ口を開けて飛びこむ
        for a, dy, r in MUSHI:
            q = ((t - T_MUSHI) * 0.75 + a) % 1.0; xx = lerp(-60, x + 10, q); yy = y + dy * (1 - q ** 3) + 10 * math.sin(t * 9 + a * 20); cv2.circle(im, (int(xx), int(yy)), int(r), (60, 60, 70), -1, cv2.LINE_AA); hit |= q > 0.8
    k = 7 if g > 0.5 and (t * 2.2) % 1 < 0.55 else (5 if 0.55 < (t * 0.31) % 1.0 < 0.63 else None); ama(im, t, x, y, s, k, rot=3 * math.sin(t * 1.1), mul=mul)
    if t > T_KIROKU:                                                        # 背中の小さな記録計が光る
        b = 0.5 + 0.5 * math.sin(t * 7); cx, cy = int(x + 128 * s), int(y - 10 * s); cv2.circle(im, (cx, cy), int(9 * s + 5 * b), (150, 240, 250), 2, cv2.LINE_AA); cv2.circle(im, (cx, cy), int(6 * s), (120, 232, 250), -1, cv2.LINE_AA)
    return im
# ---- 4. 村へ戻る ----
YORU_ = (0.70, 0.60, 0.72)
def modoru(t):
    k = smooth(seg(t, T_YASUMU, T_END)); im, P, z = yane(t, 960, 540, 1.0); mul = iro_mix((1, 1, 1), YORU_, k); im = iro(im, mul, (16 * k, 0, 8 * k)); nest_kou(im, t, P, z, mul if k > 0 else None)
    u = seg(t, T_YASUMU - 0.2, T_END + 0.2)
    for i in range(6):                                                      # 1羽、また1羽と、暮れる空へ昇っていく
        q = (t - T_MODO) * 0.42 - 0.16 * i
        if q <= 0: continue
        e = q; x = 1500 - 620 * math.sin(e * 1.5 + 0.5 * i) + 170 * ((i * 2) % 5 - 2) * 0.8; y = 540 - 330 * e - 70 * ((i * 3) % 4 - 1.5); s = max(0.62 - 0.30 * e, 0.12); ama(im, t, x, y, s, rot=16, ph=0.17 * i, mul=mul)
    return im
def frame(t):
    if t < T_YANE:
        im = tobi(t); x, y, s = kou_pos(t); KOU.tobu(im, x - 110 * s, y, s, t, hz=2.4); return im
    if t < T_NORI + 1.5:
        im = mura(t)
        if t > T_NORI + 1.1: im = cv2.addWeighted(im, 1 - seg(t, T_NORI + 1.1, T_NORI + 1.5), sora1(t), seg(t, T_NORI + 1.1, T_NORI + 1.5), 0)
        if t > T_KAMA + 1.55: x, y, s = shu(t); ama(im, t, x, y, s, rot=3 * math.sin(t * 1.1) - 10 * (1 - seg(t, T_KAMA + 1.55, T_NORI + 0.45)))
        return im
    if t < T_MODO: return tabi(t) if t < T_MODO - 0.5 else kumo_nuke(tabi(t), nuke_u(t, T_MODO, 0.5), seed=2)
    return kumo_nuke(modoru(t), nuke_u(t, T_MODO, 0.5), seed=2)
if __name__ == '__main__': run(frame, T_END, 'sj27')
