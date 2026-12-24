# sj29「道は生まれつきか」（4-17。2版＝下絵 4-17-1〜3。1版は git の履歴）
# 群れの続き：親のすぐ後ろを若い鳥がついて飛ぶ（親に教わる？）→ カメラが降りると、ひなの箱を載せた貨車が西（左）へ走る → 夏から秋へ。土地の群れが飛び去って、空がからになる → 若鳥が1羽だけ飛び立つ → 迷わず南東へ
#   → 雲の上から見下ろす：小鳥（ズグロムシクイ）の親2羽が南西と南東へ別れ、子はそのまん中をまっすぐ南へ → 子に寄る。体の中の針が南をさす
# 調べた事：1933年、東プロイセンのひなを7月にエッセン（ドイツ西部）へ運び、9月12日に放した。要確認：運んだのが貨車だったか（資料で確かめられていない）／体の中の針は説明のための形
from ryo_b import *
import sj28 as S8B, sj27 as S7
M, T_END = narr('sj29'); NO, UE = art('sj29_no.png')[:936], art('sj29_ue_bg.png')[:936]; NMASK = sorakesu(NO); HI = S8B.HI; HB = [TR.hashi(s) for s in HI[4:]]
ZG = bu('sj29_zuguro.png'); ZA = [(s[0].shape[1] / 2.0, s[0].shape[0] * 0.45) for s in ZG]; C = Chizu(-20.0, 55.0, -36.0, 60.0, 26.0); A0, A1 = (21.0, 54.5), (7.0, 51.5)
HAKOBU = C.michi([A0, (14, 54), A1], n=120); MUKI = C.michi([A1, (11, 47), (17, 41.5)], n=120)
T_ORI, T_AKI, T_HANASU, T_YORU, T_UE = M['東へ渡る'] - 0.35, M['そして秋'] - 0.1, M['放し'] - 0.25, M['それでも'] - 0.1, M['別の小鳥'] - 0.05
E28 = S8B.T_END
_k = dan('sj29_kisha.png', 20000); _k = [fuchi(s) for s in _k]; KIKAN, KASHA = _k[0], _k[-1]
KX0, KY0 = 364, 24                                                      # 機関車の絵の左上（シートの中）
SHARIN = [(652 - KX0, 398 - KY0), (853 - KX0, 398 - KY0), (1047 - KX0, 398 - KY0)]; _o = KIKAN[0]; _rod = ((_o[..., 2] > 140) & (_o[..., 0] > 110)).astype(np.uint8); _rod = cv2.dilate(_rod, np.ones((5, 5), np.uint8)); WHEEL = []
for _x, _y in SHARIN:                                                   # 車輪だけを回す（棒は元のまま上に残す）
    d = _o[_y - 80:_y + 80, _x - 80:_x + 80].copy(); m = _rod[_y - 80:_y + 80, _x - 80:_x + 80]
    for _a in (90, 180, 270): d2 = cv2.warpAffine(d, cv2.getRotationMatrix2D((79.5, 79.5), _a, 1), (160, 160)); m2 = cv2.warpAffine(m, cv2.getRotationMatrix2D((79.5, 79.5), _a, 1), (160, 160)); w = (m > 0) & (m2 == 0); d[w] = d2[w]; m = m * (~w)
    WHEEL.append(d)
_c = np.zeros((160, 160), np.uint8); cv2.circle(_c, (80, 80), 76, 1, -1)
def kikan(deg):
    o = KIKAN[0].copy()
    for (x, y), d in zip(SHARIN, WHEEL): rr = cv2.warpAffine(d, cv2.getRotationMatrix2D((79.5, 79.5), deg, 1), (160, 160), flags=cv2.INTER_LINEAR); q = o[y - 80:y + 80, x - 80:x + 80]; w = (_c > 0) & (_rod[y - 80:y + 80, x - 80:x + 80] == 0); q[w] = rr[w]
    return o, KIKAN[1]
def waka(im, t, x, y, s, ph=0.0, rot=0.0, hz=2.6, muki=1):                # 若いコウノトリ（くちばしが黒い）
    p = (t * hz + ph) % 1.0; k = Tori.HORD[int(p * 6)]; sp, an = HI[4 + k], HB[k]
    if muki < 0: sp = flip(sp); an = (sp[0].shape[1] - an[0], an[1])
    put(im, sp, x, y - 8 * s * math.sin(2 * math.pi * p), s, anchor=an, rot=rot)
def oyako(t):                                                           # 親のあとを、少し遅れて同じ動きでついて行く
    im = S8B.yoko(E28 + t); g = smooth(seg(t, 0.0, 1.7))
    if g < 1:
        lay = im
        for i, (dx, dy, s, ph) in enumerate(S8B.RET): S8B.yoko_tori(lay, E28 + t, 800 + dx - 1900 * g + 14 * math.sin((E28 + t) * 0.8 + ph * 6), 470 + dy * 0.95 + 10 * math.sin((E28 + t) * 1.2 + ph * 9), s * 0.62, ph, i in S8B.YARITORI)
    e = smooth(seg(t, 0.35, 1.8)); f = lambda q: (18 * math.sin(q * 0.9), 40 * math.sin(q * 1.6)); a, b = f(t), f(t - 0.45); down = -900 * smooth(seg(t, T_ORI - 0.05, T_ORI + 0.62))
    HK.draw(im, lerp(2300, 640, e) + a[0], 400 + a[1] + down, 1.06, t, hz=2.4, utsu=(5, 2), rot=-3 * math.cos(t * 1.6)); waka(im, t - 0.45, lerp(2750, 1130, e) + b[0], 500 + b[1] + down, 0.80, rot=-3 * math.cos((t - 0.45) * 1.6)); return im
# ---- 汽車 ----
RY = 891.0
def noke(t):
    z = lerp(1.35, 1.0, smooth(seg(t, T_AKI - 0.4, T_AKI + 1.4))); return lerp(960, 960, 0), lerp(700, 540, smooth(seg(t, T_AKI - 0.4, T_AKI + 1.4))), z
def no(t):
    im, P, z = cam(NO, *noke(t)); n = 1 - smooth(seg(t, T_AKI - 0.2, T_AKI + 1.6)); 
    if n > 0: w = (cam(cv2.cvtColor(NMASK, cv2.COLOR_GRAY2BGR), *noke(t))[0][..., :1].astype(np.float32) / 255); im = (im * (1 - w) + iro(im, iro_mix((1, 1, 1), (0.92, 1.12, 0.70), n)) * w).astype(np.uint8)
    return im, P, z      # 7月の緑 → 秋の色
def kisha(im, t, P, z):
    u = t - T_ORI; x0 = 1950 - 1090 * u; s = 0.62 * z
    if u < 0 or x0 < -2100: return
    y = P(0, RY)[1]; lw = KIKAN[0].shape[1] * s; ww = KASHA[0].shape[1] * s; by = 2.0 * abs(math.sin(t * 16))
    for i in range(9):                                                  # 煙：後ろへ流れて、うすくなって消える
        q = (t * 1.5 + i / 9.0) % 1.0; r = (16 + 62 * q) * z; c = tuple(int(v) for v in np.array((236, 232, 228)) * (1 - 0.1 * q)); lay_x, lay_y = x0 + lw * 0.2 + 560 * q * z, y - KIKAN[0].shape[0] * s - (18 + 92 * q ** 0.7) * z
        if q < 0.93: cv2.circle(im, (int(lay_x), int(lay_y)), int(r * (1 - max(q - 0.7, 0) * 3)), c, -1, cv2.LINE_AA) if r * (1 - max(q - 0.7, 0) * 3) > 1 else None
    for j in range(1):
        xw = x0 + lw + 6 * z + j * (ww + 10 * z); hh = KASHA[0].shape[0] * s
        for m in range(6):                                              # 箱から顔を出すひな
            kx = xw + ww * ((0.205, 0.5, 0.795)[m // 2] + (-0.052, 0.052)[m % 2]); sp = HI[(0, 1, 2, 3, 1, 0)[(m + int(t * 1.3 + m * 0.7) + j) % 6]]; up = 0.5 + 0.5 * math.sin(t * 2.1 + m * 1.9 + j); put(im, sp, kx, y - hh * 0.72 + 46 * s * (1 - up) + by, 0.52 * s, anchor=(sp[0].shape[1] / 2.0, sp[0].shape[0]), rot=4 * math.sin(t * 3 + m))
        put(im, KASHA, xw, y + by, s, anchor=(0, KASHA[0].shape[0]))
    put(im, kikan(math.degrees(1090 * u / (78 * 0.62 * z))), x0, y - by * 0.5, s, anchor=(0, KIKAN[0].shape[0]))
_r = np.random.RandomState(4); TOCHI = [(_r.uniform(300, 1700), _r.uniform(160, 520), _r.uniform(0.7, 1.1), _r.uniform(0, 1)) for _ in range(11)]
def tochi(im, t):                                                       # 土地のコウノトリが、遠くへ飛び去っていく
    u = seg(t, T_AKI + 0.1, T_HANASU + 0.1)
    if 0 < u < 1:
        for i, (x, y, s, ph) in enumerate(TOCHI): g = min(max(u * 1.35 - 0.03 * i, 0), 1); e = g ** 1.15; ss = lerp(0.62, 0.05, e ** 0.7) * s; xx, yy = lerp(x + 900 * (1 - smooth(seg(t, T_AKI - 0.2 + 0.05 * i, T_AKI + 0.8 + 0.05 * i))), 420 + 0.12 * (x - 900), e), lerp(y, 470 + 0.06 * y, e); (HK.draw(im, xx, yy, ss * 1.12, t, ph=ph, hz=2.2 + 0.5 * ph, utsu=(3 + i % 4, 1.5 + i % 3)) if ss > 0.07 else None)
def waka_pos(t):
    u = t - T_HANASU; e = smooth(seg(u, 0, 2.2)); f = smooth(seg(t, T_YORU, T_YORU + 1.2)); x, y = lerp(560, 1000, e) + 30 * math.sin(u * 0.9), lerp(1230, 420, e) - 60 * math.sin(math.pi * e) + 16 * math.sin(u * 1.5); return lerp(x, 1230, f), lerp(y, 470, f) + 10 * math.sin(t * 1.4) * f, lerp(0.55, 0.95, f)
def hitori(t, ki=True, waka_=True):
    im, P, z = no(t); kisha(im, t, P, z) if ki else None; tochi(im, t); f = smooth(seg(t, T_YORU, T_YORU + 1.4))
    if t > T_YORU - 0.1:                                                # 迷わず進む：景色が右へ流れる
        g = t - T_YORU; im, P, z = cam(NO, lerp(960, 760, f) + 150 * max(g, 0) * f, lerp(540, 480, f), lerp(1.0, 1.45, f)); [kumo(im, x - 330 * s * max(g, 0), y, s, (250, 246, 242), (238, 226, 214)) for x, y, s in ((2150, 130, 0.9), (2100, 290, 0.6), (2620, 90, 0.7)) if f > 0.02]
    if t > T_HANASU and waka_:
        x, y, s = waka_pos(t); mayou = smooth(seg(t, T_HANASU + 1.3, T_HANASU + 1.6)) * (1 - smooth(seg(t, T_YORU - 0.5, T_YORU - 0.2))); u = t - T_HANASU; waka(im, t, x, y, s, rot=-16 * (1 - seg(u, 0.4, 1.8)) - 7 * mayou * math.sin(t * 4), hz=2.9 if u < 1.5 else 2.4, muki=-1)
    g2 = smooth(seg(t, T_YORU + 0.4, M['生まれた群れ'] + 0.5))
    def fn(m, P_): sen(m, P_, HAKOBU, 1.0, w=5, dot=False); sen(m, P_, MUKI, max(g2, 0.02), w=10)
    g1 = smooth(seg(t, M['東へ渡る'] + 0.6, M['運んで'] + 0.6)); im = mini2(im, C, (14, 51), 18, lambda m, P_: sen(m, P_, HAKOBU, max(g1, 0.02), w=10), pop(t, M['東へ渡る'] + 0.7, T_AKI - 0.1), box=(70, 70, 470, 330))
    return mini2(im, C, (14, 48), 19, fn, pop(t, T_YORU + 0.35, T_UE - 0.85), box=(70, 64, 450, 330))
# ---- 真上から：親2羽と子 ----
def zu(im, t, x, y, s, rot, ko, ph=0.0, kage=True):
    c = (t * 1.3 + ph) % 1.0; k = (0, 1, 2, 3)[int(t * 7 * 4 + ph * 4) % 4] if c < 0.72 else 2; k += 4 if ko else 0
    if kage: put(im, (np.full_like(ZG[k][0], (30, 44, 40)), ZG[k][1] * 0.30), x + 120 * s, y + 170 * s, s * 0.5, anchor=ZA[k], rot=rot)
    return lambda: put(im, ZG[k], x, y, s, anchor=ZA[k], rot=rot)
def ato(im, p0, p1, col, a=0.75, w=9):                                    # 飛んだあとの線（点々）
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); n = int(L / 34)
    for i in range(n): q0, q1 = i * 34 / L, (i * 34 + 18) / L; cv2.line(im, (int(lerp(p0[0], p1[0], q0)), int(lerp(p0[1], p1[1], q0))), (int(lerp(p0[0], p1[0], q1)), int(lerp(p0[1], p1[1], q1))), col, w, cv2.LINE_AA)
def ue(t, k=1.0, gaku=0.0, sora=None):
    u = t - T_UE; f = smooth(seg(t, M['進む向き'] - 0.4, M['進む向き'] + 0.8)); _c = (960, 400 + 14 * u + 60 * f * seg(t, M['進む向き'], T_END), lerp(1.12, 1.5, f)); im = cam(UE, *_c)[0] if k >= 1 else miorosu(UE, 960, max(_c[1], 482), _c[2], kaku(k), sora); O = (960.0, 90.0 + gaku)
    a = smooth(seg(u, 0.35, 2.9)); b = seg(t, M['掛け合わせ'] + 0.1, M['真南'] + 0.7); b = b ** 0.85; L = 780 * a + 26 * max(u - 2.9, 0) + 900 * f; th = math.radians(45); D = []
    for sd, ph in ((-1, 0.0), (1, 0.4)):
        x, y = O[0] + sd * L * math.sin(th) * 1.05, O[1] + L * math.cos(th) + 40; (ato(im, (O[0] + sd * 40, O[1] + 60), (x - sd * 70, y - 70), (250, 250, 250), w=int(9 * (1 - f)) + 1) if f < 0.9 else None); D.append(zu(im, t, x, y, 0.62, 180 - sd * 45, sd > 0, ph))
    if b > 0:
        y = lerp(O[1] - 160, 560, smooth(b)); s = lerp(0.62, 1.25, f)
        if f < 0.9 and y > O[1] + 90: ato(im, (O[0], O[1] + 30), (O[0], y - 90), tuple(int(v) for v in (130, 226, 252)), w=int(12 * (1 - f)) + 1)
        D.append(zu(im, t, O[0] + 6 * math.sin(t * 2), y + 10 * math.sin(t * 1.7), s, 180, True, 0.2))
    [d() for d in D]
    if f > 0:                                                             # 体の中の針：南（下）をさしてゆれる
        x, y = O[0] + 6 * math.sin(t * 2), 560 + 10 * math.sin(t * 1.7); r = 40 * f; w = math.radians(9 * math.sin((t - M['進む向き']) * 6) * math.exp(-(t - M['進む向き']) * 1.2) if t > M['進む向き'] else 0); y -= 14 * f; cv2.circle(im, (int(x), int(y)), int(r * 1.5), (236, 244, 250), -1, cv2.LINE_AA); cv2.circle(im, (int(x), int(y)), int(r * 1.5), (92, 104, 128), max(int(7 * f), 1), cv2.LINE_AA)
        c, n = math.cos(w), math.sin(w); R_ = lambda p, q: (int(x + p * c - q * n), int(y + p * n + q * c)); cv2.fillPoly(im, [np.array([R_(-12 * f, 0), R_(0, r * 1.25), R_(12 * f, 0)], np.int32)], (90, 110, 240), cv2.LINE_AA); cv2.fillPoly(im, [np.array([R_(-12 * f, 0), R_(0, -r * 1.2), R_(12 * f, 0)], np.int32)], (150, 140, 132), cv2.LINE_AA); cv2.circle(im, (int(x), int(y)), int(6 * f) + 1, (70, 70, 80), -1, cv2.LINE_AA)
    return im
ROT = 1
def frame(t):
    if t < T_ORI: return oyako(t)
    k = seg(t, T_ORI, T_ORI + 0.95)
    if k < 1:
        d = 860 * (1 - k) ** 2.4; im = noboru(oyako(t), hitori(t, False), cam(cv2.cvtColor(NMASK, cv2.COLOR_GRAY2BGR), *noke(t))[0][..., 0], k, 860); P, z = cam(NO, *noke(t))[1:]; kisha(im, t, lambda x, y: (P(x, y)[0], P(x, y)[1] + int(d)), z); return im
    T0 = T_UE - 0.75
    if t < T0: return hitori(t)
    if t < T0 + 2.0:                                                       # 若鳥を追って見上げる → 空 → カメラがそのまま真下へ向くと、秋の森
        a = seg(t, T0, T0 + 0.75); k = seg(t, T0 + 0.7, T0 + 2.0); im = miageru(hitori(t, True, False), a, (228, 190, 150))
        if k > 0: im = ue(t, k, -900 * (1 - smooth(seg(t, T0 + 1.2, T0 + 2.3))), im[:, 0].copy())
        q = smooth(seg(t, T0 + 0.55, T0 + 1.4)); x, y, s = waka_pos(t)
        if q < 0.95: waka(im, t, x + 500 * q, y - 1100 * q, s, rot=-14 * smooth(a), hz=2.5, muki=-1)
        return im
    return ue(t, 1.0, -900 * (1 - smooth(seg(t, T0 + 1.2, T0 + 2.3))))
if __name__ == '__main__': run(frame, T_END, 'sj29')
