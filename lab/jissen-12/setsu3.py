# 説③「冬のあいだだけネズミに姿を変えている」：月の場面から部屋へ戻る → スライドが送られる → ネズミの影絵へ寄って入る → 雪の野原
# 言葉と画面
#   （語りの前）     → 月の景色が丸の中へ縮み、幻灯機の部屋に戻る。影絵が横へ送られ、ネズミの影絵に替わる
#   （12月25日・ログ F が下絵 `shitae_f.py`「それで進めてみていいよ」で作り直し）
#   さらには         → ネズミの影絵へ寄る。影絵が色のついた雪の野原に変わる。切り株も村もはじめから見えている
#   冬のあいだだけ   → ツバメへぐっと寄る。背中に雪がつもって、ふるえる
#   ネズミに姿を変えているのだ → 体をぶるっと3回ふる。ふるたびに雪が飛び、耳が出る・しっぽが伸びる・灰色になる（跳ねない）
#   と言う人まで     → 引いて、切り株の根元の巣穴へ走りこむ
#   （次の 2-1「笑ってしまいますが」の頭まで続く）→ 穴のまわりから雪がとけて春になり、穴からツバメが飛び出す（haru_e）
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import setsu2 as S2
import zenza3 as Z3, sj03 as S3
from kumi import load, encode, put, cells, blend
from zenza3 import seg, smooth
from scipy.interpolate import PchipInterpolator as _P
W, H, FPS = 1920, 1080, 30
AI = Z3.AI
N = json.load(open('/tmp/narr_vv/sj05_yukkuri.json'))['all']
TA, TB, TP = 0.6, 0.4, 0.8
T_IN = TA + TB + TP; LEAD = TA + TB + 0.15
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.65

# ---- 雪の野原 ----
BG = load(AI + 'sj05_yukihara.png'); BW, BH = BG.shape[1], BG.shape[0]
CE = cells(load(AI + 'sj05_henshin.png'), 4, 3)
def _anc(sp):                                                         # 足もと（下の端の、まん中）を基準に置く
    o, a, off = sp; h = a.shape[0]; xs = np.where(a[int(h * 0.9):].max(axis=0) > 0.3)[0]
    return (float(xs.mean()), h - 2.0)
ANC = [_anc(s) for s in CE]; ANC[0] = (162.0, 175.0); ANC[1] = (150.0, 157.0)   # ツバメの2コマは、尾の先が足より下にあるので、足の裏の場所を目で読んだ（12月25日・ログ F：影が尾の下に出て、足が浮いていた）
KS = 0.66                                                             # シートの絵 → 野原の絵の大きさ
X0, Y0 = 880.0, 885.0; HOLE = (1424.0, 790.0); PM = (1405.0, 886.0)   # 走る道すじ：手前を右へ → 穴の前で奥へ曲がる
# なめらかな変身：コマとコマの間を、形の「ふちからの距離」を混ぜてつなぐ（輪郭が少しずつ動く）。色は溶かす
MCW, MCH = 440, 440; MANC = (220.0, 384.0)
def _prep(i):
    o, a_ = CE[i][:2]; Mx = np.float32([[1, 0, MANC[0] - ANC[i][0]], [0, 1, MANC[1] - ANC[i][1]]])
    A = cv2.warpAffine(a_, Mx, (MCW, MCH)); O = cv2.warpAffine(o, Mx, (MCW, MCH)); m = (A > 0.5).astype(np.uint8)
    sd = cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)
    _, lab = cv2.distanceTransformWithLabels(1 - m, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    idx = np.zeros(lab.max() + 1, np.int64); idx[lab[m == 1]] = np.flatnonzero(m.ravel() == 1)
    return sd.astype(np.float32), O.reshape(-1, 3)[idx[lab]].astype(np.float32)   # 距離の場・外まで塗りのばした色
MOR = {i: _prep(i) for i in range(0, 8)}
def henshin(p):
    i = min(int(p), 6); f = min(max(p - i, 0.0), 1.0); (s0, c0), (s1, c1) = MOR[i], MOR[i + 1]
    sd = s0 * (1 - f) + s1 * f; fc = smooth(seg(f, 0.38, 0.62)); return (np.clip(c0 * (1 - fc) + c1 * fc, 0, 255).astype(np.uint8), np.clip(sd * 0.8 + 0.5, 0, 1))
EYE0, EYE1 = (48.0, -158.0), (63.0, -137.0)                             # 足の裏から見た目の場所（コマ0・1）
def chijimu(f):
    """身をちぢめる（コマ0 → 1）：2枚とも、足は動かさず目が同じ所に来るように傾け、形がほぼ同じになった所で入れかえる（混ぜると目や尾が二重に見える）"""
    ex, ey = (EYE0[i] * (1 - f) + EYE1[i] * f for i in (0, 1)); r = []
    for i, (qx, qy) in ((0, EYE0), (1, EYE1)):
        ky = ey / qy; kx = (ex - qx) / qy; A = np.float32([[1, kx, -kx * MANC[1]], [0, ky, MANC[1] * (1 - ky)]])
        r.append((cv2.warpAffine(MOR[i][0], A, (MCW, MCH), borderMode=cv2.BORDER_REPLICATE), cv2.warpAffine(MOR[i][1], A, (MCW, MCH), borderMode=cv2.BORDER_REPLICATE)))
    return r[f >= 0.5][1].astype(np.uint8), np.clip(r[f >= 0.5][0] * 0.8 + 0.5, 0, 1)
SW = [M['ネズミに'] - 0.02 + 0.25 * i for i in range(5)]               # 変身のコマを送る時刻（コマ 2→3→4→5→6→7）
# ---- 巣穴に入る（作り手・12月22日「入っていく専用のアニメーションも欲しい。今は入っていく時ふしぜん」）----
#   横向きの走り → 奥へ曲がる所から後ろ姿の走り（ai/sj05_hairu.png の上の段）→ 穴の前で身をかがめる → 飛びこむ → おしりと後ろ足 → しっぽだけ（下の段）。穴のふちより外（切り株の木の所）は隠す
def _dan(fn, minA=6000):                                              # マゼンタの地の部品の絵を切り出す（dougu.dan と同じ。dougu を読むと輪になるので写した）
    t_ = cv2.imread(AI + fn).astype(np.float32); al = np.clip(1 - (np.minimum(t_[..., 0], t_[..., 2]) - t_[..., 1]) / 110.0, 0, 1); m = (al > 0.5).astype(np.uint8)
    n, l, st, c = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((15, 15), np.uint8))); hh = t_.shape[0]
    bx = sorted([tuple(int(v) for v in st[i][:4]) for i in range(1, n) if st[i][4] > minA], key=lambda r: (r[1] + r[3] / 2 > hh / 2, r[0]))
    col = np.clip((t_ - (1 - al[..., None]) * np.array((255, 0, 255), np.float32)) / np.maximum(al[..., None], 0.3), 0, 255).astype(np.uint8)
    return [(col[y:y + h, x:x + w].copy(), cv2.GaussianBlur(al[y:y + h, x:x + w], (0, 0), 0.7)) for x, y, w, h in bx]
HR = _dan('sj05_hairu.png', minA=1500); assert len(HR) == 8, len(HR)
def _iro():                                                           # 新しい部品の灰色を、前のネズミの色に合わせる
    o, a_ = CE[8][:2]; g0 = np.median(o[(a_ > 0.9) & (np.ptp(o.astype(int), axis=2) < 40)], axis=0); o1, a1 = HR[0]; g1 = np.median(o1[(a1 > 0.9) & (np.ptp(o1.astype(int), axis=2) < 25)], axis=0); return g0 - g1
_d = _iro()
def _nuri(sp):
    o, a_ = sp; gm = (np.ptp(o.astype(int), axis=2) < 25)[..., None]; return (np.clip(o.astype(np.float32) + _d * gm, 0, 255).astype(np.uint8), a_)
HR = [_nuri(s) for s in HR]; HANC = [(s[0].shape[1] / 2.0, s[0].shape[0] * fy) for s, fy in zip(HR, (0.97, 0.97, 0.97, 0.97, 0.80, 0.74, 0.60, 0.02))]; HK = 0.62   # 足もと（しっぽは下へはみ出す）。HK＝前のネズミと大きさを合わせる
_hb = BG[700:800, 1380:1500].astype(np.float32); _hm = (np.linalg.norm(_hb - _hb[62, 60], axis=2) < 26).astype(np.uint8)
_n, _l, _st, _c = cv2.connectedComponentsWithStats(_hm); _k = _l[62, 60]; ANA = np.zeros((BH, BW), np.uint8); ANA[700:800, 1380:1500] = (_l == _k) * 255
AX0, AY0, AW, AH = _st[_k][0] + 1380, _st[_k][1] + 700, _st[_k][2], _st[_k][3]; ACX = AX0 + AW / 2.0; ABOT = AY0 + AH
MIERU = ANA.copy(); MIERU[int(ABOT) - 1:, :] = 255; MIERU = cv2.GaussianBlur(MIERU, (0, 0), 1.0)     # 見えてよい所：穴の中と、穴の下の線より手前（雪の上）
ANA_C = BG[int(AY0 + AH * 0.5), int(ACX)].astype(np.float32)
T_SHV = M['冬のあいだ'] + 0.3; T_M0 = M['ネズミに'] - 0.02; T_M1 = M['と言う人'] - 0.06; T_BIK = T_M1 + 0.2; T_R0 = M['と言う人'] + 0.05; T_R1 = T_R0 + 0.95; T_H = T_R1 + 0.62
CAM = [(T_IN - 1.2, 1000, 566, 1.40), (M['冬のあいだ'] - 0.1, 1000, 566, 1.42), (M['ネズミに'] - 0.05, 893, 826, 4.0), (T_R0 - 0.1, 893, 824, 4.2), (T_R1 - 0.12, 1190, 712, 2.05), (T_H + 0.1, 1240, 692, 1.95), (T_H + 1.4, 1215, 640, 1.72)]
# ---- 背中の雪と、体をぶるっとふる所 ----
BURU = [(T_M0 + 0.02 + k * (T_M1 - T_M0 - 0.02) / 3, 0.34) for k in range(3)]     # 3回（始まり・長さ）
def kage(dst, x, y, rx, ry, al, col):                                 # 足もとの影（kumi.shadow は、大きく寄るとぼけの端が四角く切れるので、まわりを広く取る）
    p = int(ry * 1.6) + 4; lay = np.zeros((int(ry * 2) + 2 * p, int(rx * 2) + 2 * p), np.float32); cv2.ellipse(lay, (lay.shape[1] // 2, lay.shape[0] // 2), (int(rx), int(ry)), 0, 0, 360, 1, -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), max(ry * 0.4, 1)); c = np.empty(lay.shape + (3,), np.uint8); c[:] = col; blend(dst, c, lay * al, int(x - lay.shape[1] / 2), int(y - lay.shape[0] / 2))
def buru(t):                                                          # ふっている強さ 0〜1 と、体の傾き（度）
    for a_, d_ in BURU:
        if a_ <= t < a_ + d_: q = (t - a_) / d_; e = math.sin(math.pi * q); return e, 6.5 * e * math.sin(2 * math.pi * 11 * (t - a_))
    return 0.0, 0.0
def sugata(t):                                                        # 変身の進み：ふっているあいだだけ進む（コマ 1 → 6）
    return 1 + sum((5 / 3.0) * smooth(seg(t, a_ + 0.03, a_ + d_)) for a_, d_ in BURU)
def yuki_ryo(t):                                                      # 背中の雪の厚さ 0〜1
    v = smooth(seg(t, T_IN - 0.5, T_M0))
    for (a_, d_), n in zip(BURU, (0.45, 0.16, 0.0)): v = v + (n - v) * smooth(seg(t, a_ + 0.04, a_ + 0.2)) if t > a_ else v
    return v
def yuki_noseru(sp, ryo):                                             # 頭と背中の上のふちに沿って、雪を置く（MANC の大きさの絵にだけ使う）
    if ryo <= 0.02: return sp
    o, a_ = sp; m = a_ > 0.5; top = np.where(m.any(axis=0), m.argmax(axis=0), 9999); xs = np.where(top < 9999)[0]; hx = xs.max()
    xs = np.arange(max(xs.min(), hx - 190), hx - 34); tp = cv2.GaussianBlur(top[xs].astype(np.float32)[None], (0, 0), 3)[0]; u = (xs - xs[0]) / max(len(xs) - 1, 1)
    th = ryo * np.clip(np.sin(np.pi * u) ** 0.45, 0, 1) * (13 + 4 * np.sin(xs * 0.11) + 2.5 * np.sin(xs * 0.27 + 1)); k = tp < 330          # 尾の先のほうには積もらない
    if k.sum() < 8: return sp
    up = np.stack([xs[k], tp[k] - th[k]], 1); lo = np.stack([xs[k], tp[k] + 5 + 3 * np.sin(xs[k] * 0.19)], 1); lay = np.zeros((MCH, MCW), np.uint8); cv2.fillPoly(lay, [np.int32(np.round(np.vstack([up, lo[::-1]]) * 8))], 255, cv2.LINE_AA, 3)
    al = (lay.astype(np.float32) / 255)[..., None]; sh = np.roll(al, -4, axis=0); col = np.float32((255, 248, 246)) * sh + np.float32((236, 214, 214)) * (1 - sh)
    return ((o * (1 - al) + col * al).astype(np.uint8), np.maximum(a_, al[..., 0]))
_rb = np.random.RandomState(8); TOBI = [(k, _rb.uniform(-60, 45), _rb.uniform(-115, -60), _rb.uniform(-1, 1), _rb.uniform(0.35, 1.0), _rb.uniform(2.2, 6.0), _rb.uniform(0, 0.16)) for k in range(3) for _ in range((30, 18, 10)[k])]
def yuki_tobi(fr, t, S, Z):                                           # ふり飛ばされた雪のかたまり（放物線で落ちる）
    for k, ox, oy, vx_, vy_, r_, dl in TOBI:
        w = t - BURU[k][0] - 0.03 - dl
        if not 0 < w < 0.75: continue
        x = X0 + ox * KS + vx_ * 190 * w; y = Y0 + oy * KS - vy_ * 150 * w + 0.5 * 620 * w * w
        if y > Y0 + 8: continue
        px, py = S(x, y); cv2.circle(fr, (int(px), int(py)), max(int(r_ * KS * Z * 0.75), 2), (255, 249, 247), -1, cv2.LINE_AA)
_ct = [k[0] for k in CAM]; _c = [_P(_ct, [k[i] for k in CAM]) for i in (1, 2)]; _cz = _P(_ct, [math.log(k[3]) for k in CAM])
rng = np.random.RandomState(5); FLK = [(rng.uniform(0, BW), rng.uniform(0, BH), rng.uniform(22, 48), rng.uniform(1.6, 3.6), rng.uniform(0, 6.28)) for _ in range(70)]
# ---- 春（2-1「笑ってしまいますが」）：穴のまわりから雪がとけていき、穴からツバメが飛び出す ----
HRU = load(AI + 'sj05_haru.png'); T_HARU = T_H - 0.12; T_HARU1 = T_HARU + 0.8; T_DE = T_H + 0.38
_yy, _xx = np.mgrid[0:BH, 0:BW].astype(np.float32); HD = np.hypot(_xx - 1440.0, (_yy - 800.0) * 1.25)
HD = HD + np.clip(HD / 300, 0, 1) * (30 * np.sin(_xx * 0.017 + 1) * np.cos(_yy * 0.023) + 14 * np.sin(_xx * 0.05 + _yy * 0.04))     # とける境目は、まっすぐな丸にしない
def haru_e(t):
    if t <= T_HARU: return BG
    k = seg(t, T_HARU, T_HARU1)
    if k >= 1: return HRU
    R_ = 1650 * (0.35 * k + 0.65 * k * k); a = np.clip((R_ - HD) / 26 + 0.5, 0, 1); f = np.clip(1 - np.abs(R_ - HD + 6) / 9, 0, 1) * 0.6
    a = a[..., None]; f = f[..., None]; return (BG * (1 - a) * (1 - f) + HRU * a * (1 - f) + np.float32((255, 246, 240)) * f).astype(np.uint8)   # 境目に、とけかけの白いふち
SIDE = cells(load(AI + 'sj01_flap.png'))
def _me(sp):                                                          # 目の場所（コマごとに体がずれない基準）
    o, a_ = sp[:2]; h, w = a_.shape; m = (o.astype(int).sum(axis=2) < 130) & (a_ > 0.9); m[:, :int(w * 0.62)] = False; ys, xs = np.where(m); return (float(np.median(xs)), float(np.median(ys))) if len(xs) > 4 else (w * 0.86, h * 0.2)
SME = [_me(s_) for s_ in SIDE]
def tsubame(fr, t, S, Z):
    """穴から飛び出して、手前へ回りながら左上へ。速さははじめから出ている"""
    u = (t - T_DE) / 0.95
    if u >= 1.25: return
    x = ACX - 640 * u - 120 * u * u; y = ABOT - 26 - 80 * u - 560 * u ** 1.7; sc = 0.6 + 1.9 * min(u, 1.2) ** 0.8; al = min(u / 0.05, 1.0)
    dx = -640 - 240 * u; dy = -80 - 952 * u ** 0.7; ang = math.degrees(math.atan2(-dy, -dx)); k = int((t - T_DE) * 8.5 * 12 + 1) % 12; o, a_ = SIDE[k][:2]; o = o[:, ::-1]; a_ = a_[:, ::-1]; e = SME[k]
    sx, sy = S(x, y); put(fr, (np.ascontiguousarray(o), np.ascontiguousarray(a_)), sx, sy, KS * sc * Z * 0.62, anchor=(a_.shape[1] - 1 - e[0], e[1]), rot=-(ang * 0.55) + 14, alpha=al)
def field(t):
    tt = min(max(t, _ct[0]), _ct[-1]); Z = math.exp(float(_cz(tt))); cx, cy = float(_c[0](tt)), float(_c[1](tt))
    vx = min(max(cx - W / 2 / Z, 0), BW - W / Z); vy = min(max(cy - H / 2 / Z, 0), BH - H / Z)
    Mx = np.array([[Z, 0, -vx * Z], [0, Z, -vy * Z]], np.float32)
    fr = cv2.warpAffine(haru_e(t), Mx, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    S = lambda x, y: ((x - vx) * Z, (y - vy) * Z)
    # --- 主役 ---（2版：作り手・2026-12-19「もっとぬるぬるっと。跳ねるやつをやめて」→ 跳ねない。形は少しずつ変わり、色は溶ける）
    x, y, sc, al = X0, Y0, 1.0, 1.0; sp, anc = None, None; hide = False; kura = 0.0
    rot = 0.0
    if t < T_SHV: sp, anc = yuki_noseru(chijimu(smooth(seg(t, T_SHV - 0.4, T_SHV))), yuki_ryo(t)), MANC
    elif t < T_M0: sp, anc = yuki_noseru(chijimu(1.0), yuki_ryo(t)), MANC; x += 1.1 * math.sin(t * 52)                                  # 寒さでふるえる
    elif t < T_M1: sp, anc = yuki_noseru(henshin(sugata(t)), yuki_ryo(t)), MANC; b_, rot = buru(t); x += 1.4 * b_ * math.sin(t * 95)
    elif t < T_R0: sp, anc = henshin(6.0), MANC                         # 白目でびっくりするコマは使わない（作り手・2026-12-19）
    else:
        u = seg(t, T_R0, T_R1); d = u ** 1.5; ex, ey = ACX, ABOT + 3.0
        x = (1 - d) ** 2 * X0 + 2 * d * (1 - d) * PM[0] + d * d * ex; y = (1 - d) ** 2 * Y0 + 2 * d * (1 - d) * PM[1] + d * d * ey
        sc = 1 - 0.4 * d ** 2.0
        if d < 0.66: i = 8 + int(d * 17) % 4
        elif t < T_R1: k = int(d * 17) % 4; sp, anc = HR[k], HANC[k]; sc *= HK
        else:
            w = (t - T_R1) / (T_H - T_R1); hide = True
            if w < 0.16: k = 4; dy = 0; kura = 0
            elif w < 0.42: k = 5; e = smooth((w - 0.16) / 0.26); dy = -AH * 0.22 * e; sc *= 1 - 0.1 * e; kura = 0.2 * e
            elif w < 0.72: k = 6; e = smooth((w - 0.42) / 0.30); dy = -AH * (0.22 + 0.16 * e); sc *= 0.9 - 0.14 * e; kura = 0.2 + 0.4 * e
            else: k = 7; e = (w - 0.72) / 0.28; dy = -AH * (0.5 + 0.25 * e); sc *= 0.76 - 0.3 * e; kura = 0.6 + 0.3 * e; al = 1 - seg(e, 0.5, 1.0)
            sp, anc = HR[k], HANC[k]; y = ey + dy; sc *= HK
            if w >= 1: al = 0
    if sp is None: sp, anc = CE[i][:2], ANC[i]
    sx, sy = S(x, y)
    if al > 0 and not hide:
        kage(fr, sx, sy + 2 * Z, 46 * KS * Z * sc * 1.6, 7 * KS * Z * sc * 1.6, 0.3 * al, col=(150, 105, 125))
        put(fr, sp, sx, sy, KS * sc * Z, anchor=anc, alpha=al, rot=rot)
        if T_M0 < t < T_M1 + 0.8: yuki_tobi(fr, t, S, Z)
    elif al > 0:
        lay = fr.copy(); put(lay, sp, sx, sy, KS * sc * Z, anchor=anc, alpha=al)
        mk = cv2.warpAffine(MIERU, Mx, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255; an = cv2.warpAffine(ANA, Mx, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
        lay = lay.astype(np.float32); lay = lay * (1 - kura * an) + ANA_C * (kura * an)                    # 穴の中に入った分は、穴の暗さへ
        fr[:] = (fr * (1 - mk) + lay * mk).astype(np.uint8)
    if t > T_DE: tsubame(fr, t, S, Z)
    # --- 雪 ---
    ov = fr.copy(); yamu = seg(t, T_HARU - 0.5, T_HARU + 0.35)          # 春になると、雪は上から順にやむ
    for fx, fy, v, r, ph in FLK:
        if yamu >= 1: break
        yy = (fy + v * t) % BH; r = r * (1 - yamu)
        if r < 0.4: continue
        xx = fx + 9 * math.sin(t * 0.9 + ph); px, py = S(xx, yy)
        if -5 < px < W + 5 and -5 < py < H + 5: cv2.circle(ov, (int(px), int(py)), max(int(r * Z * 0.55), 1), (255, 250, 250), -1, cv2.LINE_AA)
    cv2.addWeighted(ov, 0.8, fr, 0.2, 0, fr)
    return fr
def mouse_frame(t): return S3.kuusou(field(t))

# ---- 部屋：影絵を2枚（月 → ネズミ） ----
SIL3 = S2._sil(1477); SR = S2.SR
def room_img(e):
    fr = Z3.ON.copy(); x0c = Z3.CIR[0] - SR; y0 = Z3.CIR[1] - SR
    for sil, dx in ((S2.SIL2, -int(e * 2.1 * Z3.CIR[2])), (SIL3, int((1 - e) * 2.1 * Z3.CIR[2]))):
        x0 = x0c + dx; xa, xb = max(x0, 0), min(x0 + 2 * SR, Z3.IW)
        if xb <= xa: continue
        lay = np.zeros_like(fr); mk = np.zeros((Z3.IH, Z3.IW, 1), np.float32); lay[y0:y0 + 2 * SR, xa:xb] = sil[:, xa - x0:xb - x0]; mk[y0:y0 + 2 * SR, xa:xb] = 1
        k = Z3.CM * mk; fr = fr * (1 - k) + lay * k
    return fr
S2.room_img = room_img
MOON_END = S2.moon_frame(S2.T_END - 0.04)
# 12月25日（ログ F）：1-5 がログ C の5版になったので頭を合わせた。影絵と色の絵は透かさず、まん中から丸く広がる・閉じる（1-4・1-5 と同じ形）
def frame(t):
    if t < TA:
        e = 1 - smooth(seg(t, 0, TA)); return S2.room_shot(t, e, 0.0, S2.moon_frame(S2.T_END - 0.04 + t), 1.0 if t < TA * 0.93 else 0, hiraku=1 - smooth(seg(t, TA * 0.2, TA * 0.95)))
    if t < TA + TB: return S2.room_shot(t, 0.0, smooth(seg(t, TA + 0.05, TA + TB - 0.05)), MOON_END, 0)
    if t < T_IN:
        u = t - TA - TB; return S2.room_shot(t, smooth(seg(u, 0, TP)), 1.0, mouse_frame(t), 1.0, hiraku=max(smooth(seg(u, 0.08, 0.6)), 0.002))
    return mouse_frame(t)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/setsu3_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (255, 255, 255), 2)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else:
        def fmb(t):
            if t < T_IN: a = frame(t - 1 / 240).astype(np.uint16) + frame(t).astype(np.uint16) + frame(t + 1 / 240).astype(np.uint16); return (a // 3).astype(np.uint8)
            return frame(t)
        encode(fmb, int(T_END * FPS), out); print(out, T_END, LEAD)
