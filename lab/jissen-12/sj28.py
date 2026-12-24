# sj28「道が2つ」（4-16。2版＝下絵 4-16-1〜4。1版は git の履歴）
# 同じ巣の続き：夜が明けて夏、ひなが顔を出す → 木の葉が秋の色に → 親が飛び立ち、カメラが追う → 雲の上から見下ろすと、1つの群れが目の前で2つに割れる → 東の群れの横へ降りて並んで飛ぶ
#   → 下を海峡 → ナイル川と砂漠 → アフリカの草原が流れる → 群れの中に、やりの刺さった鳥がまじっている（はく製の写真は出さない）
# 要確認：境目の場所・道すじ・やりの刺さり方はおおよそ／刺さった鳥が群れにいたという記録ではなく、数を見せるための絵
from ryo_b import *
import sj27 as S7
from ryo_b import _hashiri
M, T_END = narr('sj28'); YANE, UE, TABI = S7.YANE, art('sj28_ue_bg.png')[:936], art('sj28_tabi.png')[:936]; NEST = S7.NEST
UB = bu('sj28_ue.png'); HI = bu('sj29_hina.png'); C = Chizu(-20.0, 60.0, -36.0, 62.0, 26.0); DE = (10.5, 51.0)
RW = C.michi([DE, (4, 46), (-2, 41), (-5.6, 36), (-8, 25), (-10, 14)]); RE = C.michi([DE, (20, 46), (29, 41), (35, 34), (32, 25), (33, 10), (32, -8), (29, -22), (26, -30)])
T_AKI, T_TATSU, T_UE, T_WARE, T_YOKO, T_YARI, T_25, T_OWARI = M['秋、'] - 1.0, M['秋、'] + 0.35, M['ここで'] + 0.25, M['同じ種'] + 0.35, M['東の群れは'] - 0.05, M['200年前'] - 0.1, M['やりや矢'], M['東の群れについて']
_h = cv2.cvtColor(YANE, cv2.COLOR_BGR2HSV); KIM = ((_h[..., 0] > 21) & (_h[..., 0] < 75) & (_h[..., 1] > 95) & (_h[..., 2] < 225)).astype(np.uint8); KIM[:int(YANE.shape[0] * .47)] = 0; KIM[540:800, 380:920] = 0; KIM = cv2.GaussianBlur(cv2.morphologyEx(KIM * 255, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), (0, 0), 1.2).astype(np.float32)[..., None] / 255
_x = np.arange(YANE.shape[1]); MURA_ = (0.5 + 0.5 * np.sin(_x * 0.021) * np.sin(_x * 0.0083 + 1))[None, :, None].astype(np.float32)      # 木ごとに色づき方をかえる
AKI = np.clip(YANE * np.array((0.62, 0.66, 1.42), np.float32) * MURA_ + YANE * np.array((0.55, 0.92, 1.38), np.float32) * (1 - MURA_), 0, 255); AKI = (YANE * (1 - KIM) + AKI * KIM).astype(np.uint8)
def yane_e(t):
    k = smooth(seg(t, T_AKI, T_AKI + 1.6)); return YANE if k <= 0 else AKI if k >= 1 else cv2.addWeighted(YANE, 1 - k, AKI, k, 0)
def mura(t, shu=True):
    im, P, z = cam(yane_e(t), *_kc(t)); k = 1 - smooth(seg(t, 0.0, 1.1)); mul = iro_mix((1, 1, 1), S7.YORU_, k)
    im = iro(im, mul, (16 * k, 0, 8 * k)); m2 = mul if k > 0 else None; sodatsu = smooth(seg(t, 0.6, T_AKI)); hiki = smooth(seg(t, T_AKI + 0.2, T_AKI + 1.0))
    for i, (dx, ph) in enumerate(((-78, 0.0), (52, 1.7), (104, 3.1))):      # ひな3羽：巣のふちから首をのばす。夏のあいだに大きくなり、秋には先に発っている
        up = smooth(seg(t, 0.55 + 0.22 * i, 1.15 + 0.22 * i)) * (1 - hiki); j = (0, 1, 3, 2)[int(t * 0.9 + ph) % 4]; sp = HI[j]; s = lerp(0.30, 0.44, sodatsu) * z
        if up > 0.02: x, y = P(NEST[0] + dx, NEST[1] + 14 + 120 * (1 - up)); put(im, (iro(sp[0], m2), sp[1]) if m2 else sp, x, y + 5 * math.sin(t * 5 + ph), s, anchor=(sp[0].shape[1] / 2.0, sp[0].shape[0]))
    w = (cam(S7.SU_MAE, *_kc(t))[0][..., :1].astype(np.float32) / 255); bk = iro(cam(yane_e(t), *_kc(t))[0], mul, (16 * k, 0, 8 * k)); im = (im * (1 - w) + bk * w).astype(np.uint8)      # 巣の手前のふちは、ひなの手前
    if shu and t < T_TATSU:                                              # 親：すわって朝をむかえる → 立つ → ひなへかがむ → 立つ
        L = ((0.75, 5), (1.25, 4), (1.4, 1), (2.1, 0), (2.2, 1), (3.0, 2), (3.12, 1), (9e9, 0)); kk = next(a for b, a in L if t < b); mw = seg(t, T_TATSU - 0.62, T_TATSU - 0.42); shigusa8(im, *P(*NEST), 0.62 * z, kk, 1 if mw < 0.5 else -1, m2, sx=max(abs(1 - 2 * mw), 0.6), sy=1 + 0.010 * math.sin(t * 4), rot=2 * math.sin(t * 9) if kk == 2 else 0)
    return im
def pan(t): return 420 * smooth(seg(t, T_TATSU + 0.25, T_TATSU + 1.55))      # 飛び立つ親を追って、カメラが右へ
def _kc(t): e = smooth(seg(t, 0.2, 2.2)); return lerp(960, 800, e) + pan(t), lerp(540, 470, e), lerp(1.0, 1.42, e)
_K = _kc(T_TATSU); _z = _K[2]; NX, NY = (NEST[0] - _K[0]) * _z + W / 2, (NEST[1] - _K[1]) * _z + H / 2
SORA_T = (240, 184, 136); SS = 0.62 * _z
def hajime(t):                                                          # 4-15 の終わりの夜空 → アマツバメの群れは左上へ飛び去り、下から夏の朝の村が上がってくる
    k = seg(t, 0.05, 1.25); im = noboru_sora(S7.yozora_ue(S7.T_END + t), mura(t), k); return S7.mure(im, S7.T_END + t, (t / 0.62) ** 1.7) if t < 0.9 else im
def shu(im, t, dy=0.0):                                                         # 巣のふちまで助走して右へ飛び立つ（1.26秒）→ カメラと並んで飛ぶ
    u = t - T_TATSU; px = pan(t) * _z
    if u < 1.26: tobidachi(im, NX - px, NY, SS, u, muki=-1); return
    w = u - 1.26; f = FT * SS; x0, y0 = NX + _hashiri(1.26) * SS + 212 * f - px, NY - 133 * f - (150 * 0.62 + 260 * 0.62 ** 2) * SS; e = smooth(seg(w, 0, 1.4)); HK.draw(im, lerp(x0, 1240, e), lerp(y0 - 60 * w * (1 - e), 440, e) + dy, f, w, hz=2.5, ph=0.02, rot=5 * (1 - e), muki=-1)
def tobitatsu(t):
    im = miageru(mura(t, False), seg(t, T_TATSU + 0.6, T_TATSU + 1.45), SORA_T); return im
# ---- 真上から（12月24日のメモ「全部のとりが連動してるのがおかしい」）：1羽ずつ、曲がり始める時・速さ・ふらつき・羽ばたきの速さと休みを変える。体の向きは、その鳥が本当に進んだ向き ----
U12 = bu12('sj28_ue12.png'); UA = soroe(209, 150)
_r = np.random.RandomState(12); GUN = []                                 # 互いに重ならないように並べる
for _t in range(6000):
    _a, _b = _r.uniform(-1, 1), _r.uniform(-1, 1)
    if _a * _a + _b * _b < 1 and all(abs(_a - q['a']) * 330 > 120 or abs(_b - q['b']) * 420 > 105 for q in GUN): GUN.append(dict(zip(('a', 'b', 's', 'ph', 'sd', 'ok', 'v', 'hz', 'nb', 'nd', 'f1', 'f2'), (_a, _b, _r.uniform(0.9, 1.1), _r.uniform(0, 1), -1 if _a < 0 else 1, _r.uniform(0, 0.45), _r.uniform(-1, 1), _r.uniform(2.1, 2.7), _r.randint(3, 8), _r.uniform(1.5, 6), _r.uniform(0.5, 0.9), _r.uniform(0.7, 1.3)))))
    if len(GUN) >= 22: break
def ichi(q, t):
    """前を飛ぶ鳥（b が大きい＝下）から順に曲がり始め、後ろの鳥はそれについて行く"""
    d = 0.75 * (1 - q['b']) * 0.5 + q['ok']; w = smooth(seg(t, T_WARE - 0.45 + d, T_YOKO + 0.25 + d)); u = t - T_UE; p = q['ph'] * 6.28
    return (960 + 330 * q['a'] + q['sd'] * (110 * w + 760 * w ** 1.7) + 30 * math.sin(t * q['f1'] + p) + 14 * q['v'] * u, 470 + 400 * q['b'] + 60 * w + 26 * math.sin(t * q['f2'] + p * 2.3) + 26 * q['v'] * (u - 2.5))
def ue(t, k=1.0, gaku=0.0, sora=None):
    """南（画面の下）へ飛ぶ群れを真上から。地面は上へ流れる。境目で、西（左）の群れと東（右）の群れに割れる。最後はカメラが東の群れへ"""
    u = t - T_UE; e = smooth(seg(t, T_YOKO - 1.1, T_YOKO + 0.4)); im = cam(UE, 960 + 150 * e, 360 + 52 * u, 1.32)[0] if k >= 1 else miorosu(UE, 960 + 150 * e, min(max(360 + 52 * u, 409), 666), 1.32, kaku(k), sora); L = []
    for q in GUN:
        (x0, y0), (x1, y1) = ichi(q, t - 0.12), ichi(q, t + 0.12); x, y = (x0 + x1) / 2, (y0 + y1) / 2; rot = 180 + math.degrees(math.atan2((x1 - x0) / 0.24, 430 + (y1 - y0) / 0.24)); T = (q['nb'] + q['nd']) / q['hz']; c = ((t + q['ph'] * T) % T) * q['hz']; k = int(c * 12) % 12 if c < q['nb'] else 0; L.append((x - 620 * e, y + gaku, 0.42 * q['s'] * (1 + 0.45 * e), rot, k))
    for x, y, s, rot, k in L: put(im, (np.full_like(U12[k][0], (60, 74, 50)), U12[k][1] * 0.32), x + 150, y + 190, s * 0.5, anchor=UA[k], rot=rot)
    for x, y, s, rot, k in sorted(L, key=lambda b: b[2]): put(im, U12[k], x, y, s, anchor=UA[k], rot=rot)
    g1, g2 = smooth(seg(t, M['西へ飛ぶ'], M['西の群れは'] + 1.0)), smooth(seg(t, M['東へ飛ぶ'], T_YOKO + 1.0))
    def f(m, P_): sen(m, P_, RW, g1, w=9); sen(m, P_, RE, 0.5 * g2, w=9); xx, yy = P_(C.XY(*DE)); SH.ten(m, xx, yy, 7)
    return mini2(im, C, (13, 38), 46, f, pop(t, M['西へ飛ぶ'] - 0.25, T_YOKO + 0.2), box=(70, 70, 470, 330))
# ---- 横に並んで飛ぶ ----
RET = [(0, 0, 1.0, 0.0), (230, -150, 0.80, 0.33), (300, 120, 0.86, 0.6), (-260, 150, 0.90, 0.15), (520, -40, 0.72, 0.8), (-330, -140, 0.70, 0.5), (640, 210, 0.78, 0.25), (-560, 20, 0.66, 0.7), (760, -210, 0.56, 0.45), (90, 270, 0.92, 0.9)]
YARI_, SP0 = None, None
def _yari():                                                            # やり1本（穂先は鉄の色）：横向きに長さ 300px
    o = np.zeros((40, 320, 3), np.uint8); a = np.zeros((40, 320), np.float32); cv2.line(o, (6, 20), (262, 20), (62, 92, 134), 8, cv2.LINE_AA); cv2.fillPoly(o, [np.array([(256, 8), (314, 20), (256, 32), (266, 20)], np.int32)], (128, 122, 118), cv2.LINE_AA); a[(o.sum(-1) > 0)] = 1; return o, cv2.GaussianBlur(a, (0, 0), 0.7)
YARI_ = _yari()
def yoko_tori(im, t, x, y, s, ph, yari=False, mul=None):
    hz = 2.2 + 0.5 * ((ph * 7.7) % 1.0); nb = 3 + int(ph * 41) % 5; nd = 1.5 + 4 * ((ph * 3.1) % 1.0); k = HK.k(t, hz, ph, (nb, nd)); sp, an = HK.sp[k], HK.an[k]; yy = y - 6 * s * math.sin(2 * math.pi * k / 12.0) + 9 * math.sin(t * (0.6 + 0.5 * ph) + ph * 20); x += 16 * math.sin(t * (0.45 + 0.4 * ph) + ph * 31); s = s * 1.12      # 1羽ごとに、打つ速さ・休む長さ・ふらつきをかえる
    if yari: put(im, YARI_, x + 96 * s, yy + 6 * s, 0.62 * s, anchor=(150, 20), rot=-58)             # 首のつけ根を通り、穂先が上へ出る（2-3 の絵と同じ向き）
    put(im, sp, x, yy, s, anchor=an)
    if yari:                                                                # 穂先の側だけ、鳥の手前に描く
        o, a = YARI_[0], YARI_[1].copy(); a[:, :168] = 0; put(im, (o, a), x + 96 * s, yy + 6 * s, 0.62 * s, anchor=(150, 20), rot=-58)
def _yc(t): u = seg(t, T_YOKO, T_YARI + 0.6); v = seg(t, T_YARI, T_END); e = 0.25 * u + 0.75 * smooth(u); return lerp(1500, 395, e), lerp(560, 440, smooth(v)), lerp(1.55, 1.75, v)
def yoko(t, kumo_=True):
    im = cam(TABI, *_yc(t))[0]; return yoko_kumo(im, t) if kumo_ else im
def yoko_kumo(im, t, dy=0):
    v = seg(t, T_YARI, T_END)
    for i, (x, y, s) in enumerate(((300, 150, 0.8), (1300, 90, 0.6), (2100, 210, 1.0), (2700, 120, 0.7))): kumo(im, (x + 150 * s * (t - T_YOKO)) % 3000 - 500, y + 130 * smooth(v) + dy, s)
    return im
YARITORI = {0: 0.0, 3: 0.9, 1: 1.7, 5: 2.3, 6: 2.8, 7: 3.3}                 # やりの刺さった鳥（列の番号：T_25 から何秒後に、後ろから追いついて入れかわるか）。0 は 200年前 の所から
def retsu(im, t):
    b = smooth(seg(t, T_YARI - 0.2, T_YARI + 1.2)) * (1 - smooth(seg(t, T_25 - 0.2, T_25 + 1.0))); kita = smooth(seg(t, T_YOKO + 0.05, T_YOKO + 1.35))
    for i, (dx, dy, s, ph) in sorted(enumerate(RET), key=lambda q: q[1][2]):
        z = 1 + 0.55 * b; x = 800 + dx * z + 14 * math.sin(t * 0.8 + ph * 6); y = 470 + dy * z * 0.95 + 10 * math.sin(t * 1.2 + ph * 9) - 620 * (1 - kita); yari = False
        if i == 0: q = smooth(seg(t, T_YARI - 0.6, T_YARI + 0.9)); a = smooth(seg(t, T_YARI - 1.6, T_YARI - 0.5))
        if i in YARITORI:
            t0 = T_YARI - 0.5 if i == 0 else T_25 + YARITORI[i]; g = seg(t, t0 - 0.7, t0 + 0.8); yari = g > 0.5; w = 1 - abs(2 * g - 1)
            if 0 < g < 1: yoko_tori(im, t, x - 1500 * smooth(min(g * 2, 1)), y - 40 * g, s * z * 0.62, ph) if g < 0.5 else None; x += 1700 * (1 - smooth((g - 0.5) * 2)) if g >= 0.5 else -0;
            if 0 < g < 0.5: continue
        yoko_tori(im, t, x, y, s * z * 0.62, ph, yari)
    return im
TMASK = sorakesu(TABI); YSORA = cam(TABI, *_yc(T_YOKO + 0.5))[0][:, 0].copy(); YSORA[330:] = YSORA[330]; T_U0, T_U1, T_Y0 = T_TATSU + 1.45, T_TATSU + 2.75, T_YOKO - 0.55
def frame(t):
    if t < 1.25: return hajime(t)
    if t < T_TATSU: return mura(t)
    if t < T_U1:
        k = seg(t, T_U0, T_U1); im = tobitatsu(t)
        if k > 0: im = ue(t, k, -1500 * (1 - smooth(seg(t, T_U0 + 0.45, T_U1 + 0.5))), im[:, 0].copy())      # 空まで追ったカメラが、そのまま真下へ向く（群れは上から入ってくる）
        lay = im if k <= 0 else im; sh = 1500 * smooth(seg(t, T_U0, T_U0 + 0.95)); shu(im, t, -sh) if sh < 1100 else None; return im
    if t < T_Y0: return ue(t, 1.0, -1500 * (1 - smooth(seg(t, T_U0 + 0.45, T_U1 + 0.5))))
    k = seg(t, T_Y0, T_Y0 + 0.95); v = seg(t, T_Y0 + 0.70, T_Y0 + 1.65)      # 東の群れと一緒に、カメラが水平へ起きる → 空 → 下から旅の景色
    if v < 1:
        im = ue(t, 1 - k, 1500 * smooth(k), YSORA) if k < 1 else np.repeat(YSORA[:, None, :], W, 1).copy()
        if v > 0: yo = yoko(t, False); im = noboru(im, yo, cam(cv2.cvtColor(TMASK, cv2.COLOR_GRAY2BGR), *_yc(t))[0][..., 0], v, 700, chuo=True); im = yoko_kumo(im, t, noboru_d(v, 700))
        im = retsu(im, t)
    else: im = retsu(yoko(t), t)
    g1, g2 = 1.0, lerp(0.2, 1.0, smooth(seg(t, M['東の群れは'], M['アフリカ大陸'] + 1.9)))
    return mini2(im, C, (22, 12), 92, lambda m, P_: sen(m, P_, RE, g2, w=9), pop(t, T_YOKO + 1.1, T_YARI - 0.1), box=(1490, 64, 360, 460))
if __name__ == '__main__': run(frame, T_END, 'sj28')
