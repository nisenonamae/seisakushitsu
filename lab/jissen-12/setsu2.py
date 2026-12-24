# 説②「月まで飛んでいって冬を越す」：湖の場面から部屋へ戻る → スライドが送られる → 月の影絵へ寄って入る → 月の場面
#   作り手（2026-12-16）：部屋に一度戻ってスライドを送る形でよい。語りは「次に、…」で始める
# 言葉と画面
#   （語りの前）   → 湖の景色が丸の中へ縮み、幻灯機の部屋に戻る。影絵が横へ送られ、月の影絵に替わる
#   次に           → 月の影絵へ寄る。影絵が色のついた夜の景色に変わる
#   月まで飛んでいって → 村の上の夜空を、ツバメが3羽、上へ上へ飛んでいく（カメラも上へ）
#   冬を越すのだ   → 大きな月。月の上の巣で眠るツバメたち。飛んできた3羽が月へ着く
#   と考える人     → 月の巣にゆっくり寄る
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['SS_FUDA'] = ''; os.environ['SS_LEAD3'] = '-0.2'
import zenza3 as Z3, sj03 as S3
from kumi import load, encode
from zenza3 import seg, smooth
W, H, FPS = 1920, 1080, 30
AI = Z3.AI
N = json.load(open('/tmp/narr_vv/sj04_yukkuri.json'))['all']
TA, TB, TP = 0.6, 0.4, 0.8                                          # 戻る・スライドを送る・寄る
T_IN = TA + TB + TP; LEAD = TA + TB + 0.15                            # 月の場面の始まり・語りの頭
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.35

# ---- 月の場面 2版（作り手・2026-12-16「月に飛んでいく動きがおかしい」「月の上にでかい燕を置くのではなく、宇宙の月で過ごしている燕を映す」）
#   夜の村：ツバメが右上の月へまっすぐ飛び去って点になる（前座と同じ、後ろ姿で遠ざかる形）→ 月へ寄る → 月の地面で冬を過ごすツバメたち
from kumi import put, cells
YORU = load(AI + 'sj04_yoru.png'); CHI = load(AI + 'sj04_tsuki_chijou.png'); MOON = (1219, 379, 60)
_sf = load(AI + 'sj01_flap.png'); SIDE = cells(_sf); SCW, SCH = _sf.shape[1] / 4, _sf.shape[0] / 3
T_FLY0, T_FLY1 = T_IN - 0.35, M['冬を越すのだ'] + 0.15
T_Z0, T_Z1 = M['冬を越すのだ'] - 0.15, M['冬を越すのだ'] + 0.85              # 月へ寄りきる
T_X0, T_X1 = T_Z1 - 0.4, T_Z1                                             # 月の色から、月の地面へ
PACK = [(0, 0, 1.0, 0.0), (-190, 120, 0.8, 0.12), (-60, 210, 0.7, 0.2)]
def night(t):
    k = smooth(seg(t, T_Z0, T_Z1)); Z = math.exp(math.log(Z3.FULL * (1 + 0.1 * seg(t, T_IN - 1, T_Z0))) * (1 - k) + math.log(22.0) * k)
    cx = 836 + (MOON[0] - 836) * (0.12 * seg(t, T_IN - 1, T_Z0) * (1 - k) + k); cy = 470.5 + (MOON[1] - 470.5) * (0.12 * seg(t, T_IN - 1, T_Z0) * (1 - k) + k)
    vx, vy = cx - W / 2 / Z, cy - H / 2 / Z
    if Z < 3: vx = min(max(vx, 0), 1672 - W / Z); vy = min(max(vy, 0), 941 - H / Z)
    Mx = np.array([[Z, 0, -vx * Z], [0, Z, -vy * Z]], np.float32)
    fr = cv2.warpAffine(YORU, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    for dx, dy, s0, dl in PACK:
        g = seg(t, T_FLY0 + dl, T_FLY1 + dl); d = (1 - g) ** 2.4
        if g >= 1: continue
        x = MOON[0] + (430 + dx - MOON[0]) * d; y = MOON[1] + (600 + dy - MOON[1]) * d - 14 * math.sin(t * 6.0 * 2 * math.pi) * d
        o, a, off = Z3.FL[Z3.flap_cell(t, dl * 3)]
        put(fr, (o, a), Mx[0, 0] * x + Mx[0, 2], Mx[1, 1] * y + Mx[1, 2], s0 * (1.25 * d + 0.015) * Z, anchor=(Z3.BC[0] / 2 - off[0], Z3.BC[1] / 2 - off[1]), alpha=min((1 - g) * 8, 1))
    return fr
CAMC = [(T_X0 - 0.1, 1130, 760, 2.5), (M['17世紀'] + 0.2, 860, 520, Z3.FULL * 1.02), (T_END + 1, 800, 480, Z3.FULL)]
from scipy.interpolate import PchipInterpolator as _P
_ct = [k[0] for k in CAMC]; _c = [_P(_ct, [k[i] for k in CAMC]) for i in (1, 2)]; _cz = _P(_ct, [math.log(k[3]) for k in CAMC])
# 月の空を飛ぶ仲間（作り手・2026-12-16「一番最初みたいに飛んでればいいだけ」）：sj01 の Flight をそのまま使う。
#   現実の速さ（体の大きさから換算）・羽ばたきと滑空の切り替え・目の位置で置く・道すじに合わせて体を傾ける。ゆっくり漂わせない（羽ばたいているのに進まない、になる）
os.environ.setdefault('SS_NARR', '/tmp/narr_vv/sj01_yukkuri.json')
import sj01_v6 as S1
_ta, _tb = M['17世紀'] - 0.25, M['計算した'] - 0.3
FLS = [S1.Flight(_ta, [(-220, 340), (300, 255), (800, 300), (1250, 205), (1950, 110)], speed=[(0, 5.5), (9, 5.5)], scale=[(0, 0.45), (1, 0.45)], flaps=[(0, 0.4), (0.62, 0.95), (1.2, 9)]),
       S1.Flight(_ta + 0.22, [(-220, 440), (300, 350), (820, 385), (1280, 295), (1950, 215)], speed=[(0, 5.5), (9, 5.5)], scale=[(0, 0.36), (1, 0.36)], flaps=[(0, 0.3), (0.5, 0.9), (1.15, 9)], ph=4),
       S1.Flight(_tb, [(1950, 170), (1420, 120), (1020, 235), (740, 390), (575, 470)], speed=[(0, 5.5), (9, 5.5)], brake=9, vend=1.2, scale=[(0, 0.42), (0.55, 0.26), (1, 0.06)], flaps=[(0, 0.45), (0.7, 9)])]   # 遠くのクレーターの巣へ帰っていく
rngm = np.random.RandomState(3); TW = [(rngm.uniform(0, 1672), rngm.uniform(0, 430), rngm.uniform(0, 6.28)) for _ in range(26)]
def chijou(t):
    Z = max(math.exp(float(_cz(t))), Z3.FULL); cx, cy = float(_c[0](t)), float(_c[1](t))
    vx = min(max(cx - W / 2 / Z, 0), 1672 - W / Z); vy = min(max(cy - H / 2 / Z, 0), 941 - H / Z)
    Mx = np.array([[Z, 0, -vx * Z], [0, Z, -vy * Z]], np.float32)
    fr = cv2.warpAffine(CHI, Mx, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    for x, y, ph in TW:                                                   # 星がまたたく
        b = 0.5 + 0.5 * math.sin(t * 2.2 + ph); sx, sy = Mx[0, 0] * x + Mx[0, 2], Mx[1, 1] * y + Mx[1, 2]
        if 0 < sx < W and 0 < sy < H and CHI[int(y), int(x)].sum() < 200: cv2.circle(fr, (int(sx), int(sy)), 3, (int(150 + 90 * b),) * 3, -1, cv2.LINE_AA)
    for f in FLS:                                                     # 仲間が空を横切っていく（4版：1場面めのツバメとまったく同じ飛ばし方）
        if not (f.t0 <= t < f.t0 + f.T - 0.02): continue
        p, th, sc, prog = f.at(t); flip = math.cos(math.radians(th)) < 0; k = f.frame(t); sp = S1.FL[k]; pv = S1.eye(sp) or S1.centre(sp)
        lift = -3 * sc * Z * math.sin(2 * math.pi * k / 12) if f.flapping(t - f.t0) else 0
        S1.draw(fr, sp, pv, Mx[0, 0] * p[0] + Mx[0, 2], Mx[1, 1] * p[1] + Mx[1, 2] + lift, sc * S1.K['FL'] * Z, rot=S1.rot_for(th, flip, f.lim), flip=flip, alpha=min((1 - prog) * 12, 1))
    return fr
# ---- 月の場面 5版（作り手・2026-12-25 下絵 OK）：主役は1羽。カメラが後ろからついて行き、夜空の月がそのまま大きくなって地面になる（透かし・切り替えなし。1つの寄り）
#   → 同じ1羽が空いている巣に降りて眠る → 見上げると、空の地球が2回 満ち欠けする（月から見た地球の満ち欠けは1回 約29.5日。2回で 約60日）あいだに、仲間が遠くから近づいてくる
#   大きさは全部 CHI（月の地面の絵）の座標。月の丸＝半径 RW の円、夜の村の絵はその月に合わせて 150 倍で置く
RW = 9000.0; DC = (836.0, 528.0 + RW); KB = RW / MOON[2]; NES = (1171.0, 772.0)
NAVY = np.array((83, 26, 14), np.float32); CREAM = np.array((158, 214, 250), np.float32)
def _chi2():
    im = CHI.copy(); y0, y1, x0, x1 = 731, 806, 1084, 1262; r = im[y0:y1, x0:x1].astype(np.int16); b, g, rr = r[..., 0], r[..., 1], r[..., 2]
    pur = (b > rr - 12) & (rr < 135); ora = (rr > 185) & (rr - b > 110) & (g < 178); cre = (rr > 225) & (g > 196); eye = r.sum(2) < 190
    m = ((pur | ora | cre | eye)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); n, l, st, _ = cv2.connectedComponentsWithStats(m); m = (l == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    bird = (im[y0:y1, x0:x1].copy(), cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.6)); mm = cv2.dilate(m, np.ones((15, 15), np.uint8)); bg = np.empty_like(im[y0:y1, x0:x1]); bg[:] = np.median(im[715:728, 1100:1250].reshape(-1, 3), axis=0)
    cv2.ellipse(bg, (int(1171 - x0), int(782 - y0)), (80, 20), 0, 0, 360, (72, 66, 118), -1, cv2.LINE_AA); br = np.median(im[815:835, 1130:1210].reshape(-1, 3), axis=0)
    nst = (np.abs(r - br).sum(2) < 60) & (m == 0); keep = np.repeat((mm == 0)[..., None] | nst[..., None], 3, 2); im[y0:y1, x0:x1] = np.where(keep, im[y0:y1, x0:x1], bg)
    ex, ey, er = 219, 151, 60; e = im[ey - 64:ey + 64, ex - 64:ex + 64].copy(); cv2.circle(im, (ex, ey), 66, tuple(int(v) for v in im[ey, ex + 90]), -1); return im, bird, (x0, y0), e
CHI2, NEB, NEP, _ea = _chi2(); EARTH = (219.0, 170.0); ER = 88.0
_q = 4; _ea = cv2.resize(_ea, None, fx=_q, fy=_q, interpolation=cv2.INTER_CUBIC); _ea = cv2.medianBlur(_ea, 9); _n = _ea.shape[0]; _u = (np.arange(_n, dtype=np.float32) - _n / 2) / (59.0 * _q); _ux, _uy = np.meshgrid(_u, _u); _rr = np.hypot(_ux, _uy); EAA = np.clip((1 - _rr) * 59 * _q / 2 + 0.5, 0, 1)
_w = np.sqrt(np.clip(1 - _uy ** 2, 0, 1))
def chikyuu(ph):                                                       # ph：0＝新月のように暗い → π＝まんまる → 2π
    ph %= 2 * math.pi; d = (_ux - math.cos(ph) * _w) if ph < math.pi else (-math.cos(ph) * _w - _ux); lit = np.clip(d * 30 + 0.5, 0, 1)[..., None]
    return ((_ea * (0.2 + 0.8 * lit) + np.array((60, 26, 18), np.float32) * (1 - lit) * 0.8).astype(np.uint8), EAA)
_hh, _hw = CHI2.shape[:2]; _gx, _gy = np.meshgrid(np.arange(_hw, dtype=np.float32), np.arange(_hh, dtype=np.float32)); _maru = 528 + (_gx - 836) ** 2 / (2 * RW)
_fe = np.clip(np.minimum(np.minimum(_gx, _hw - 1 - _gx) / 70, (_hh - 1 - _gy) / 50), 0, 1); _sky = (np.abs(CHI2.astype(np.float32) - NAVY).sum(2) < 75).astype(np.float32); CHIA = (_fe * _fe * (3 - 2 * _fe)).astype(np.float32)
_ed = np.clip(np.minimum(_gx, _hw - 1 - _gx) / 210, 0, 1); _g = cv2.dilate((_sky < 0.5).astype(np.uint8), np.ones((7, 7), np.uint8)); SKYA = (_g == 0).astype(np.float32); CHIA *= np.where((_g > 0) & (_gy < _maru + 6), np.clip((_gy - (_maru + 4 - 90 * _ed * _ed * (3 - 2 * _ed))) / 1.5, 0, 1), 1).astype(np.float32)
def _iki2(cx, cy, hw, hh): return np.clip(1 - np.abs(_gx - cx) / hw, 0, 1) * np.clip((cy + hh - _gy) / (2 * hh), 0, 1) * np.clip((_gy - (cy - hh * 1.5)) / (hh * 0.5), 0, 1)
IK = [(_iki2(905, 765, 95, 40), 0.0), (_iki2(1437, 765, 95, 40), 1.1), (_iki2(290, 690, 80, 90), 2.0), (_iki2(415, 720, 80, 90), 3.1)]
_rc = np.random.RandomState(8); CRA = []                               # 月の面のクレーター（近づくまでに見える、もっと手前の面）。大きさも場所もばらばら
for _ in range(900):
    a_, d_ = _rc.uniform(0, 2 * math.pi), RW * math.sqrt(_rc.uniform(0, 1)) * 0.97; r_ = min(90 * _rc.pareto(1.25) + 110, 1500); px_, py_ = DC[0] + d_ * math.cos(a_), DC[1] + d_ * math.sin(a_)
    if d_ + r_ * 0.4 > RW * 0.985 or (abs(px_ - 836) < 836 + r_ and py_ < 1000 + r_): continue
    if all(math.hypot(px_ - q[0], py_ - q[1]) > (r_ + q[2]) * 1.12 for q in CRA): CRA.append((px_, py_, r_, d_, a_))
T_LA = M['と考える'] - 0.05                                              # 巣に降りる時刻
T_UE0, T_UE1 = M['17世紀'] - 0.3, M['17世紀'] + 0.55                       # 見上げる
_ANC = (1171.0, 700.0); _KZ = [(0.0, 0.0096), (T_IN - 0.1, 0.0102), (T_LA - 0.15, 1.5), (T_UE0, 1.58), (T_UE1, 1.52), (T_END + 1, 1.6)]
def cam5(t):
    def ke(ks):
        for (a, x), (b, y) in zip(ks, ks[1:]):
            if t <= b: return math.log(x) + (math.log(y) - math.log(x)) * smooth(seg(t, a, b))
        return math.log(ks[-1][1])
    z = math.exp(ke(_KZ)); k = smooth(seg(t, T_IN - 0.1, T_LA - 0.15)); u = smooth(seg(t, T_UE0, T_UE1))
    sx, sy = 1262 + (1180 - 1262) * k, 318 + (640 - 318) * k; x0, y0 = _ANC[0] - sx / z, _ANC[1] - sy / z      # 画面の左上が、世界のどこか
    if u > 0: x0 += (EARTH[0] - 350 / z - x0) * u; y0 += (EARTH[1] - 330 / z - y0) * u
    return x0, y0, z
def _oku(fr, im, al, x, y, s, x0, y0, z):                               # 絵を世界の (x, y)・1px＝s で置く
    A = np.float32([[s * z, 0, (x - x0) * z], [0, s * z, (y - y0) * z]]); fl = cv2.INTER_AREA if s * z < 0.7 else cv2.INTER_LINEAR
    if al is None: return cv2.warpAffine(im, A, (W, H), flags=cv2.INTER_CUBIC if 1 < s * z < 2.5 else fl, borderMode=cv2.BORDER_REPLICATE)
    a_ = cv2.warpAffine(al, A, (W, H), flags=fl)[..., None]; o = cv2.warpAffine(im, A, (W, H), flags=fl, borderMode=cv2.BORDER_REPLICATE); return (o * a_ + fr * (1 - a_)).astype(np.uint8)
def ushiro(fr, k, x, y, sc, rot=0.0):
    o, a, off = Z3.FL[k]; put(fr, (o, a), x, y, sc, anchor=(Z3.BC[0] / 2 - off[0], Z3.BC[1] / 2 - off[1]), rot=rot)
NAKAMA = [(0, 0, 1.0, 0.0), (70, -34, 0.86, 0.3), (-62, -58, 0.8, 0.55), (120, 40, 0.92, 0.8), (-120, 22, 0.76, 0.15)]
def tsuki5(t):
    x0, y0, z = cam5(t); P = lambda x, y: ((x - x0) * z, (y - y0) * z)
    fr = np.empty((H, W, 3), np.uint8); fr[:] = NAVY
    if KB * z < 16:
        kn = smooth(seg(KB * z, 3.0, 15.0)); fr = (_oku(fr, YORU, None, DC[0] - MOON[0] * KB, DC[1] - MOON[1] * KB, KB, x0, y0, z) * (1 - kn) + NAVY * kn).astype(np.uint8)     # 光のにじみは、近づくほど消えていく
    R = RW * z; c = P(*DC); im = np.zeros((H, W), np.uint8)
    if R > 100:                                                        # 月の丸（近いときは大きすぎるので、多角形で）
        an = np.linspace(-math.pi, math.pi, 721) if R < 4000 else np.linspace(-math.pi / 2 - 1.2 * W / R, -math.pi / 2 + 1.2 * W / R, 400); pts = np.stack([c[0] + R * np.cos(an), c[1] + R * np.sin(an)], 1)
        if R >= 4000: pts = np.vstack([pts, [[W * 2, H * 3], [-W, H * 3]]])
        cv2.fillPoly(im, [np.round(np.clip(pts, -30000, 30000) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); m = im[..., None].astype(np.float32) / 255; fr = (CREAM * m + fr * (1 - m)).astype(np.uint8)
        for px_, py_, r_, d_, a_ in CRA:                                 # ふちに近いほど平たくつぶれる
            q = P(px_, py_); r = r_ * z
            if r < 5 or not (-r < q[0] < W + r and -r < q[1] < H + r): continue
            fs = math.sqrt(max(1 - (d_ / RW) ** 2, 0.03)); an_ = math.degrees(a_)
            cv2.ellipse(fr, (int(q[0]), int(q[1])), (max(int(r * fs), 1), int(r)), an_, 0, 360, (184, 229, 253), -1, cv2.LINE_AA); cv2.ellipse(fr, (int(q[0]), int(q[1] + r * 0.02)), (max(int(r * fs * 0.86), 1), int(r * 0.88)), an_, 0, 360, (134, 184, 224), -1, cv2.LINE_AA)
    if z > 0.03:                                                       # 月の地面の絵（同じ寄りの中で、地平線の小さな点から大きくなる）
        src = CHI2
        if z > 0.5:
            my = _gy.copy()
            for g_, ph in IK: my += 3.2 * (0.5 + 0.5 * math.sin(t * 2.6 + ph)) * g_
            src = cv2.remap(CHI2, _gx, my, cv2.INTER_LINEAR)
            if t >= T_LA:                                              # 降りた1羽（ふわっと沈んで、息をする）
                b = 1 + 0.16 * math.exp(-(t - T_LA) * 9) * math.cos((t - T_LA) * 20) + 0.014 * math.sin((t - T_LA) * 2.7); hh = NEB[0].shape[0]; put(src, NEB, NEP[0] + NEB[0].shape[1] / 2, NEP[1] + hh, 1.0, anchor=(NEB[0].shape[1] / 2, hh), sy=b)
        fr = _oku(fr, src, CHIA if z > 0.4 else CHIA * (1 - SKYA * (1 - smooth(seg(math.log(z), math.log(0.09), math.log(0.38))))), 0, 0, 1.0, x0, y0, z)
        g = smooth(seg(t, M['片道'] - 0.1, T_END - 0.15)); ph = math.pi + 4 * math.pi * seg(t, M['片道'] - 0.05, T_END - 0.2)
        s = 2 * ER / (2 * 59.0 * _q); o, a = chikyuu(ph); fr = _oku(fr, o, a, EARTH[0] - _n / 2 * s, EARTH[1] - _n / 2 * s, s, x0, y0, z)
        for x, y, p_ in TW:                                            # 星がまたたく
            if CHI2[int(y), int(x)].sum() < 200 and math.hypot(x - EARTH[0], y - EARTH[1]) > ER + 12:
                q = P(x, y); bb = 0.5 + 0.5 * math.sin(t * 2.2 + p_)
                if 0 < q[0] < W and 0 < q[1] < H and z > 0.3: cv2.circle(fr, (int(q[0]), int(q[1])), 3, (int(110 + 130 * bb),) * 3, -1, cv2.LINE_AA)
        if t > M['17世紀']:                                             # 仲間：地球のそばの点から、満ち欠け2回ぶんかけて近づいてくる
            v = seg(t, M['17世紀'], T_END + 0.1); s0, s1 = 0.035, 1.0; sc = s0 * (s1 / s0) ** (v ** 0.9); k = (sc - s0) / (s1 - s0)
            for i, (dx, dy, ds, p_) in enumerate(NAKAMA):
                q = P(EARTH[0] + 70 + (900 - EARTH[0] - 70) * k ** 0.8 + dx * 2.1 * sc / s1 + 6 * math.sin(t * 2 + p_ * 9), EARTH[1] + 10 + (300 - EARTH[1]) * k + dy * 1.7 * sc / s1 + 8 * math.sin(t * 1.6 + p_ * 7))
                w_ = (t * 0.8 + p_) % 1.0; c_ = 3 if w_ > 0.7 else int((t * 6.5 + p_) * 12) % 12; o_, a__, _o = SIDE[c_]; put(fr, (o_, a__), q[0], q[1], sc * ds * 1.15, rot=9 + 3 * math.sin(t * 1.6 + p_ * 7))
    if t < T_LA:                                                       # 主役の1羽：はじめは目の前、月が大きくなると先へ進み、巣へ降りる
        v = seg(t, T_IN + 0.25, T_LA); d = (1 / (1 + 3.2 * v) - 1 / 4.2) / (1 - 1 / 4.2); q = P(NES[0], NES[1] - 34); k = smooth(v); cc = Z3.flap_cell(t); sw = math.sin(t * 3.3)
        x = (790 + 34 * sw) * (1 - k) + q[0] * k; y = (640 - 18 * math.sin(t * 12 * math.pi)) * (1 - k) + (q[1] - 210 * (1 - v)) * k; ro = (-7 * math.cos(t * 3.3)) * (1 - k) + 72 * k * (1 - smooth(seg(v, 0.84, 0.97)))
        if v > 0.86: cc = (1, 0, 0, 1)[min(int((v - 0.86) / 0.035), 3)]            # 翼を立ててブレーキ
        ushiro(fr, cc, x, y, 0.62 + (1.9 - 0.62) * d, ro)
    return kuu(fr)
kuu = S3.kuusou
def moon_frame(t): return tsuki5(t)

# ---- 部屋：影絵を2枚（湖 → 月）。スライドを送ると、古い影絵が左へ出て、新しい影絵が右から入る ----
_g = load(AI + 'zenza_gentou.png'); _k = Z3.CIR[2] / 152
def _sil(cx):
    s = cv2.resize(_g[352 - 160:352 + 160, cx - 160:cx + 160], None, fx=_k, fy=_k, interpolation=cv2.INTER_CUBIC).astype(np.float32); r = s.shape[0] // 2; s = s[:2 * r, :2 * r]
    kk = np.clip((s.mean(axis=2, keepdims=True) - 150) / 70, 0, 1); return np.array((178, 224, 253), np.float32) * kk + np.array((92, 52, 84), np.float32) * (1 - kk)
SIL2 = _sil(1158); SR = SIL2.shape[0] // 2
def room_img(e):
    """e=0：湖の影絵 → e=1：月の影絵"""
    fr = Z3.ON.copy(); x0c = Z3.CIR[0] - SR; y0 = Z3.CIR[1] - SR
    for sil, dx in ((Z3.SIL, -int(e * 2.1 * Z3.CIR[2])), (SIL2, int((1 - e) * 2.1 * Z3.CIR[2]))):
        x0 = x0c + dx; xa, xb = max(x0, 0), min(x0 + 2 * SR, Z3.IW)
        if xb <= xa: continue
        lay = np.zeros_like(fr); mk = np.zeros((Z3.IH, Z3.IW, 1), np.float32); lay[y0:y0 + 2 * SR, xa:xb] = sil[:, xa - x0:xb - x0]; mk[y0:y0 + 2 * SR, xa:xb] = 1
        k = Z3.CM * mk; fr = fr * (1 - k) + lay * k
    return fr
def room_shot(t, e_zoom, e_sil, inner, a_in, hiraku=None):
    """e_zoom：0＝部屋全体、1＝丸が画面いっぱい。inner：丸の中に出す色つきの景色、a_in：その濃さ。hiraku（0〜1）を渡すと、透かさずに、まん中から丸く広がる（5版）"""
    tz = Z3.T_END + 6 + t; e = e_zoom
    Z = math.exp(math.log(Z3.FULL) + (math.log(5.3) - math.log(Z3.FULL)) * e)
    cx = 836 + (Z3.CIR[0] - 836) * min(e * 1.5, 1); cy = 470.5 + (Z3.CIR[1] - 470.5) * min(e * 1.5, 1)
    vx = min(max(cx - W / 2 / Z, 0), Z3.IW - W / Z); vy = min(max(cy - H / 2 / Z, 0), Z3.IH - H / Z)
    if e > 0.75: vx = cx - W / 2 / Z; vy = cy - H / 2 / Z
    Mr = np.array([[Z, 0, -vx * Z], [0, Z, -vy * Z]], np.float32)
    fr = Z3.outside(tz, vx, vy, Z)
    src = np.clip(Z3.ambient(room_img(e_sil), tz), 0, 255).astype(np.uint8)
    rc = cv2.warpAffine(src, Mr, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    ra = cv2.warpAffine(Z3.ROOM_A, Mr, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None]
    fr = (rc * ra + fr * (1 - ra)).astype(np.uint8)
    if a_in > 0:
        sx, sy = (Z3.CIR[0] - vx) * Z, (Z3.CIR[1] - vy) * Z; rad = (Z3.CIR[2] - 6) * Z
        c0 = 2 * Z3.CIR[2] * Z3.FULL / H * 1.05; c = c0 + (1 - c0) * e
        Mc = np.array([[c, 0, sx - W / 2 * c], [0, c, sy - H / 2 * c]], np.float32)
        if hiraku is not None: c = max(c, min(rad, H / 2 + abs(sy - H / 2)) / (H / 2))
        Mc = np.array([[c, 0, sx - W / 2 * c], [0, c, sy - H / 2 * c]], np.float32)
        inn = cv2.warpAffine(inner, Mc, (W, H), flags=cv2.INTER_AREA if c < 0.7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        m = np.zeros((H, W), np.float32); cv2.circle(m, (int(sx), int(sy)), int(rad if hiraku is None else rad * hiraku), 1.0, -1, cv2.LINE_AA); m = (m * a_in)[..., None]
        fr = (fr * (1 - m) + inn * m).astype(np.uint8)
    return fr
LAKE_END = S3.frame(S3.T_END - 0.04)
def frame(t):
    if t < TA:                                                        # 湖の景色が丸の中へ縮み、影絵にもどる
        e = 1 - smooth(seg(t, 0, TA)); return room_shot(t, e, 0.0, S3.frame(S3.T_END - 0.04 + t), 1.0 if t < TA * 0.93 else 0, hiraku=1 - smooth(seg(t, TA * 0.2, TA * 0.95)))
    if t < TA + TB: return room_shot(t, 0.0, smooth(seg(t, TA + 0.05, TA + TB - 0.05)), LAKE_END, 0)     # スライドを送る
    if t < T_IN:
        u = t - TA - TB; return room_shot(t, smooth(seg(u, 0, TP)), 1.0, moon_frame(t), 1.0, hiraku=max(smooth(seg(u, 0.08, 0.6)), 0.002))
    return moon_frame(t)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/setsu2_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (255, 255, 255), 2)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else:
        def fmb(t):
            a = frame(t - 1 / 240).astype(np.uint16) + frame(t).astype(np.uint16) + frame(t + 1 / 240).astype(np.uint16); return (a // 3).astype(np.uint8)
        encode(fmb, int(T_END * FPS), out); print(out, T_END, LEAD)
