# sj09「アフリカから帰ってきた線」
# 言葉と画面
#   ということは、このコウノトリは → sj08 の地図の窓が、画面いっぱいに広がる（槍は左へ出ていく）
#   湖の底にも、月にも             → 幻灯機の影絵の丸が2つ（湖・月）、左上にぽん、ぽんと出る
#   行っておらず                   → 2つとも色がさめて、下へ落ちていく
#   冬のあいだアフリカにいて       → ナイル川の上流の輪の中に、コウノトリが立つ
#   そこで槍を受け                 → 左から槍が飛んできて、首に。鳥がぐらっとゆれる
#   それでも、海と砂漠を越えて     → 飛び立つ。赤い線が北へのびていく（砂漠 → 海）。地図もいっしょに北へ動き、少し引く
#   ドイツまで帰ってきたことになります → 線がドイツの点に着く。鳥が降りて立つ。アフリカからドイツまでの線の全体が見える
# 地図：Natural Earth。文字は入れない。道すじは「東まわり」のおおよその線（要確認：この鳥が実際に通った道は分からない）
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sj08 as S8
import shirushi as SH
import modoru as MO, setsu2 as S2, zenza3 as Z3
from kumi import encode, put
from zenza3 import seg, smooth
from sj01_v6 import catmull
from scipy.interpolate import PchipInterpolator as _P
W, H, FPS = 1920, 1080, 30
N = json.load(open('/tmp/narr_vv/sj09_yukkuri.json'))['all']; LEAD = 0.3
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = max(LEAD + N['dur'] + 0.4, LEAD + N['marks']['帰ってきた'] + 0.25 + 1.35)
NE = S8.NE; L0, L1, B0, B1, PD = -50.0, 92.0, -18.0, 68.0, 30.0; KX = S8.KX
MW, MH = int((L1 - L0) * PD * KX), int((B1 - B0) * PD)
def XY(lon, lat): return ((lon - L0) * PD * KX, (B1 - lat) * PD)
def _fill(mask, geom, v=255):
    for poly in S8._polys(geom):
        ext = poly[0]
        if max(p[0] for p in ext) < L0 - 5 or min(p[0] for p in ext) > L1 + 5 or max(p[1] for p in ext) < B0 - 5 or min(p[1] for p in ext) > B1 + 5: continue
        cv2.fillPoly(mask, [np.array([XY(*p[:2]) for p in ext], np.float32).round().astype(np.int32)], v, cv2.LINE_AA)
        for hole in poly[1:]: cv2.fillPoly(mask, [np.array([XY(*p[:2]) for p in hole], np.float32).round().astype(np.int32)], 0, cv2.LINE_AA)
LAND = np.zeros((MH, MW), np.uint8); AFR = np.zeros((MH, MW), np.uint8)
for f in json.load(open(NE + 'ne_50m_land.geojson'))['features']: _fill(LAND, f['geometry'])
for f in json.load(open(NE + 'ne_50m_lakes.geojson'))['features']:
    if (f['properties'].get('scalerank') or 9) <= 1: _fill(LAND, f['geometry'], 0)
for f in json.load(open(NE + 'ne_110m_admin_0_countries.geojson'))['features']:
    if f['properties']['CONTINENT'] == 'Africa': _fill(AFR, f['geometry'])
AFR = cv2.min(cv2.dilate(AFR, np.ones((7, 7), np.uint8)), LAND)
ART = S8.CE_.make(L0, L1, B0, B1, PD)
DE, UP = S8.DE, S8.UP
ROUTE = [UP, (32.4, 12.0), (32.6, 16.5), (31.5, 21.5), (31.6, 26.5), (31.3, 30.6), (33.2, 34.6), (32.3, 37.6), (29.2, 41.0), (24.5, 44.0), (18.0, 48.2), (13.5, 51.5), DE]
RP, RL = catmull([XY(*p) for p in ROUTE], n=1200)
# ---- 時刻 ----
TX = 1.0                                                                # 窓が広がる
T_K1 = T_K2 = T_K3 = T_KX = -99.0   # 3分割はやめた（作り手・2026-12-19「やっぱり3分割はなくていい」）
T_ST = M['冬のあいだ'] + 0.1; T_YA = M['槍を受け'] - 0.3; T_HIT = M['槍を受け'] + 0.05
T_GO = M['それでも'] + 0.25; T_AR = M['帰ってきた'] + 0.25
_e = S8.T_END; _m0 = [float(f(min(_e, S8._mt[-1]))) for f in S8._mc]
MC = [(0.0, _m0[0], _m0[1], _m0[2]), (TX, _m0[0], _m0[1], _m0[2]), (T_ST + 0.3, 27, 11, 24.0), (T_GO, 28, 12, 24.0), (T_AR - 0.2, 20, 32, 15.4), (T_END + 1, 20, 31, 15.0)]
_mt = [k[0] for k in MC]; _mc = [_P(_mt, [k[i] for k in MC]) for i in (1, 2)] + [_P(_mt, [math.log(k[3]) for k in MC])]
PC0 = (S8.PX0 + S8.PW / 2, S8.PY0 + S8.PH / 2)
SR = S2.SR; _dm = np.zeros((2 * SR, 2 * SR), np.float32); cv2.circle(_dm, (SR, SR), SR - 3, 1.0, -1, cv2.LINE_AA)
DISC = [(Z3.SIL[:2 * SR, :2 * SR].astype(np.uint8), _dm), (S2.SIL2.astype(np.uint8), _dm)]
# ---- 3つに割った画面（作り手・2026-12-19「円の絵で済ませず、kurzgesagt の技法＝画面を3分割してそれぞれアニメーション。湖・月・ネズミのコウノトリ」）----
import setsu3 as S3x
PWD = 704
def _fit(img, x0):
    k = 1080.0 / img.shape[0]; im2 = cv2.resize(img, (int(img.shape[1] * k), 1080), interpolation=cv2.INTER_AREA); x0 = int(min(max(x0 * k, 0), im2.shape[1] - PWD)); return im2[:, x0:x0 + PWD].copy(), k, x0
LAKEP, _, _ = _fit(cv2.imread(Z3.AI + 'sj03_A_tate.png'), 160)
MOONP, KM, XM = _fit(S2.YORU, 1205 - 470 / (1080 / 941)); YUKIP, KY, XY0 = _fit(S3x.BG, 330)
ST = MO.LND[6]; STA = MO.LA_[6]; STF = (ST[0][:, ::-1].copy(), ST[1][:, ::-1].copy()); STFA = (ST[0].shape[1] - STA[0], STA[1])
STW = (cv2.addWeighted(ST[0], 0.62, np.full_like(ST[0], (150, 120, 70)), 0.38, 0), ST[1])               # 水の中の色
def _prep2(o, a_, anc, sc):
    CW, CH, AN = 480, 440, (240.0, 424.0); Mx = np.float32([[sc, 0, AN[0] - anc[0] * sc], [0, sc, AN[1] - anc[1] * sc]])
    A_ = cv2.warpAffine(a_, Mx, (CW, CH)); O = cv2.warpAffine(o, Mx, (CW, CH)); m = (A_ > 0.5).astype(np.uint8)
    sd = cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)
    _, lab = cv2.distanceTransformWithLabels(1 - m, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); idx = np.zeros(lab.max() + 1, np.int64); idx[lab[m == 1]] = np.flatnonzero(m.ravel() == 1)
    return sd.astype(np.float32), O.reshape(-1, 3)[idx[lab]].astype(np.float32)
_mA = _prep2(STF[0], STF[1], STFA, 0.92); _mB = _prep2(S3x.CE[6][0], S3x.CE[6][1], S3x.ANC[6], 1.0)
def _morph(f):
    sd = _mA[0] * (1 - f) + _mB[0] * f; return (np.clip(_mA[1] * (1 - f) + _mB[1] * f, 0, 255).astype(np.uint8), np.clip(sd * 0.8 + 0.5, 0, 1))
def _p_lake(u):                                                        # 湖の底へ沈んでいくコウノトリ
    im = LAKEP.copy(); g = 1 - (1 - seg(u, 0.1, 2.0)) ** 2.2; y = 300 + 600 * g; x = 352 + 14 * math.sin(u * 2.1)
    put(im, STW, x, y, 1.0, anchor=STA, rot=5 * math.sin(u * 1.7))
    for i in range(7):
        b = (u * 0.55 + i * 0.37) % 1.0; cv2.circle(im, (int(x - 70 + 12 * math.sin(u * 3 + i)), int(y - 250 - b * 330)), int(4 + 7 * b), (235, 225, 200), 2, cv2.LINE_AA)
    return im
def _p_moon(u):                                                        # 月へ飛んでいくコウノトリ
    im = MOONP.copy(); g = smooth(seg(u, 0.05, 2.3)); mx, my = (1205 * KM - XM), 375 * KM
    x = 110 + (mx - 6 - 110) * g; y = 960 + (my + 6 - 960) * g - 90 * math.sin(math.pi * g); sc = 0.52 * (1 - g) ** 1.4 + 0.035
    c = int(u * 2.4 * 12) % 12; sp = MO.FLP[c]; fa = MO.FA[c]
    put(im, (sp[0][:, ::-1].copy(), sp[1][:, ::-1].copy()), x, y, sc, anchor=(sp[0].shape[1] - fa[0], fa[1]), rot=-24)
    return im
def _p_mouse(u):                                                       # ネズミに変わっていくコウノトリ
    im = YUKIP.copy(); f = smooth(seg(u, 0.3, 1.15)); put(im, _morph(f), 350, 985, 1.15, anchor=(240.0, 424.0))
    for i in range(22):
        yy = (i * 97 + u * (60 + i * 3)) % 1080; cv2.circle(im, (int((i * 211) % PWD + 8 * math.sin(u + i)), int(yy)), 3, (255, 250, 250), -1, cv2.LINE_AA)
    return im
PFN = [_p_lake, _p_moon, _p_mouse]
def panels(im, t):
    T0 = [T_K1 - 0.4, T_K2 - 0.35, T_K2 + 0.15]
    for i in range(3):
        if t < T0[i]: continue
        ex = smooth(seg(t, T_KX + 0.3 + 0.08 * i, T_KX + 0.8 + 0.08 * i))
        if ex >= 1: continue
        en = 1 - (1 - seg(t, T0[i], T0[i] + 0.45)) ** 3; dr = 1 if i % 2 == 0 else -1; oy = int(-dr * 1100 * (1 - en) + dr * 1150 * ex)
        c = PFN[i](t - T0[i]); gy = smooth(seg(t, T_KX + 0.02, T_KX + 0.25))
        if gy > 0: c = cv2.addWeighted(c, 1 - 0.8 * gy, cv2.cvtColor(cv2.cvtColor(c, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR), 0.8 * gy, 0); c = cv2.addWeighted(c, 1 - 0.25 * gy, np.full_like(c, SH.OUT), 0.25 * gy, 0)
        x0, x1, sl = i * 640 + 10 - (60 if i == 0 else 0), (i + 1) * 640 - 10 + (60 if i == 2 else 0), 26
        quad = np.array([(x0 + sl, -20 + oy), (x1 + sl, -20 + oy), (x1 - sl, 1100 + oy), (x0 - sl, 1100 + oy)], np.int32)
        mk = np.zeros((H, W), np.uint8); cv2.fillPoly(mk, [quad], 255, cv2.LINE_AA)
        full = np.zeros_like(im); cx0 = i * 640 - 32; Mx = np.float32([[1, 0, cx0], [0, 1, oy]]); full = cv2.warpAffine(c, Mx, (W, H), borderMode=cv2.BORDER_REPLICATE)
        cv2.copyTo(full, mk, im); cv2.polylines(im, [quad], True, SH.OUT, 16, cv2.LINE_AA)
# ---- 3分割 2版（作り手・2026-12-19「右からぞろぞろ出てくる。構図や画力でインパクト。月をでかく、湖も芸術的に、ネズミも拡大してリアルに。過ぎたら左へなくなる」）----
#   絵は ChatGPT に構図から考えさせて描かせた縦長の3枚（ai/sj09_p1〜3.png）。語りに合わせて右から1枚ずつ入り、「ありません」のあと左へ順に出ていく
PIM = [cv2.resize(cv2.imread(Z3.AI + 'sj09_p%d.png' % i), (800, 1200), interpolation=cv2.INTER_AREA) for i in (1, 2, 3)] if os.path.exists(Z3.AI + 'sj09_p3.png') else None
def panels(im, t):
    """3版（作り手・2026-12-19「ぞろぞろ＝個別ではなく、つながって右から出てくる。隙間も気になる」）：3枚がすき間なくつながった1本の帯で、右から入り、左へ抜ける"""
    if PIM is None: return
    T0 = T_K1 - 0.5
    if t < T0: return
    ex = seg(t, T_KX, T_KX + 0.75) ** 2
    if ex >= 1: return
    en = 1 - (1 - seg(t, T0, T0 + 0.85)) ** 3; ox = int(2050 * (1 - en) - 2050 * ex); u = t - T0; z = 1.0 + 0.04 * min(u / 6.0, 1)
    for i in range(3):
        c = cv2.warpAffine(PIM[i], np.float32([[z * 0.9, 0, 352 - 400 * z * 0.9], [0, z * 0.9, 540 - 600 * z * 0.9 - 20 * min(u / 6.0, 1)]]), (704, 1080), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        x0, x1, sl = i * 640 - (60 if i == 0 else 0), (i + 1) * 640 + (60 if i == 2 else 0), 26
        quad = np.array([(x0 + sl + ox, -20), (x1 + sl + ox, -20), (x1 - sl + ox, 1100), (x0 - sl + ox, 1100)], np.int32)
        mk = np.zeros((H, W), np.uint8); cv2.fillPoly(mk, [quad], 255)
        full = cv2.warpAffine(c, np.float32([[1, 0, i * 640 - 32 + ox], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REPLICATE); cv2.copyTo(full, mk, im)
    for i in (0, 1, 2, 3):                                              # 仕切りは細い線1本だけ（すき間なし）
        if i in (0, 3) and abs(ox) < 4: continue
        xx = i * 640 + ox + (-60 if i == 0 else 60 if i == 3 else 0); cv2.line(im, (xx + 26, -20), (xx - 26, 1100), SH.OUT, 7, cv2.LINE_AA)
def frame(t):
    tt = min(max(t, _mt[0]), _mt[-1]); lon, lat = float(_mc[0](tt)), float(_mc[1](tt)); s = math.exp(float(_mc[2](tt))); k = s / PD
    e = smooth(seg(t, 0.05, TX)); pcx = PC0[0] + (W / 2 - PC0[0]) * e; pcy = PC0[1] + (H / 2 - PC0[1]) * e
    cx, cy = XY(lon, lat); A = np.array([[k, 0, pcx - cx * k], [0, k, pcy - cy * k]], np.float32)
    wp = lambda m: cv2.warpAffine(m, A, (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0).astype(np.float32)[..., None] / 255
    land, afr = wp(LAND), wp(AFR)
    im = cv2.warpAffine(ART, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=S8.CE_.SEA).astype(np.float32); im = np.clip(im, 0, 255).astype(np.uint8)
    P = lambda lon_, lat_: (XY(lon_, lat_)[0] * k + A[0, 2], XY(lon_, lat_)[1] * k + A[1, 2])
    for line in S8.NILE: cv2.polylines(im, [np.array([P(*p) for p in line], np.float32).round().astype(np.int32)], False, S8.CN.tolist(), max(int(5 * s / 17), 3), cv2.LINE_AA)
    ux, uy = P(*UP); rr = 5.2 * s
    SH.wa(im, ux, uy, 5.2 * s * (1 + 0.08 * math.sin((t + 3) * 3.2)), 1 - 0.6 * smooth(seg(t, T_GO, T_GO + 0.8)))    # 上流のピン（コウノトリが出たら引っこむ）
    # 道すじの線
    g = seg(t, T_GO, T_AR); d = smooth(g) * 0.3 + g * 0.7; n = int(d * (len(RP) - 1))
    if n > 1:
        pts = (RP[:n + 1] * k + np.array([A[0, 2], A[1, 2]])).round().astype(np.int32)
        SH.sen(im, pts, w=max(int(11 * k), 7))                 # 角の丸い破線（ただの線はやめた）
    dx, dy = P(*DE); ar = smooth(seg(t, T_AR, T_AR + 0.4)); dp = 1 + 0.5 * ar * (1 + 0.25 * math.sin((t - T_AR) * 4))
    SH.ten(im, dx, dy, 14 * (1 + 0.3 * math.exp(-max(t - T_AR, 0) * 5) * math.sin(max(t - T_AR, 0) * 20) * (t > T_AR)))          # ドイツのピン（着いたときに はずむ）
    # コウノトリ
    bs = 0.52 * (s / 17) ** 0.5
    if T_ST <= t < T_GO:
        a = seg(t, T_ST, T_ST + 0.3); pop = min(a * 1.15, 1.0) if a < 1 else 1.0; pop = pop * (1 + 0.15 * math.sin(a * math.pi))
        sp, anc = MO.LND[6], MO.LA_[6]; wob = 9 * math.exp(-(t - T_HIT) * 5) * math.sin((t - T_HIT) * 26) if t >= T_HIT else 0
        if t >= T_HIT: MO.bird(im, sp, anc, ux, uy + rr * 0.45, bs, MO.LNECK[6], rot=wob)
        else:
            put(im, sp, ux, uy + rr * 0.45, bs * pop, anchor=anc)
            if t >= T_YA:                                              # 槍が左から飛んでくる
                q = seg(t, T_YA, T_HIT) ** 1.5; (nx, ny) = MO.LNECK[6][0]; tx = ux + (nx - anc[0]) * bs; ty = uy + rr * 0.45 + (ny - anc[1]) * bs
                put(im, MO.YARI, tx - (1 - q) * 900, ty + (1 - q) * 160, MO.YK * bs, anchor=MO.YPIV, rot=-12, sy=2.2)
    elif t >= T_GO:
        if g < 1:
            i = min(n, len(RP) - 1); p = RP[i] * k + np.array([A[0, 2], A[1, 2]]); j, q0 = min(i + 25, len(RP) - 1), max(i - 25, 0); tg = RP[j] - RP[q0]; th = math.degrees(math.atan2(tg[1], tg[0]))
            c = int((t - T_GO) * 2.6 * 12) % 12; sp, anc = MO.FLP[c], MO.FA[c]
            right = math.cos(math.radians(th)) > 0.05; flip = getattr(frame, 'fl', 0.0); flip += (0.14 if right else -0.14); flip = min(max(flip, 0.0), 1.0); frame.fl = flip   # 向きを変えるときは、ぱたんと裏返る
            sx = 1 - 2 * smooth(flip)
            rot = max(-40, min(40, th if sx < 0 else ((th - 180) + 180) % 360 - 180))
            if sx > 0.9: MO.bird(im, sp, anc, p[0], p[1] - 10, bs * 1.2, MO.FNECK[c], rot=rot)
            elif sx < -0.9:                                            # 右向き：絵を裏返して、槍の向きも裏返す
                w_ = sp[0].shape[1]; (nx, ny), (ddx, ddy) = MO.FNECK[c]
                MO.bird(im, (sp[0][:, ::-1].copy(), sp[1][:, ::-1].copy()), (w_ - anc[0], anc[1]), p[0], p[1] - 10, bs * 1.2, ((w_ - nx, ny), (-ddx, ddy)), rot=rot, turn=-MO.YTURN)
            elif abs(sx) > 0.08: put(im, sp, p[0], p[1] - 10, bs * 1.2, anchor=anc, rot=rot, sx=sx)
        else:
            u = seg(t, T_AR, T_AR + 1.0)                                # 着陸（作り手・2026-12-19「たどり着く時の切り替わりが急すぎる。定位置に着くまでのアニメーションが欲しい」）
            if u < 1:                                                  # 道の終わりから、ふわっと浮いて、脚を下ろして、定位置へ
                pe = RP[-1] * k + np.array([A[0, 2], A[1, 2]]); v = smooth(u); i6 = min(int(u * 7), 6)
                x_ = pe[0] + (dx + 4 - pe[0]) * v; y_ = (pe[1] - 10) + (dy - 22 - (pe[1] - 10)) * v - 46 * math.sin(math.pi * u) * (1 - u) ** 0.6
                MO.bird(im, MO.LND[i6], MO.LA_[i6], x_, y_, bs * (1.2 + 0.05 * v), MO.LNECK[i6])
            else: MO.bird(im, MO.LND[6], MO.LA_[6], dx + 4, dy - 22, bs * 1.25, MO.LNECK[6])
    if e >= 1: return im
    # 窓が広がる（sj08 の終わりから）
    fr = S8.BASE.copy(); x0 = S8.PX0 * (1 - e); y0 = S8.PY0 * (1 - e); x1 = (S8.PX0 + S8.PW) + (W - S8.PX0 - S8.PW) * e; y1 = (S8.PY0 + S8.PH) + (H - S8.PY0 - S8.PH) * e
    c8, z8, a8 = S8.spear_pose(S8.T_END, S8.mapview(S8.T_END)[1]); ox = -1100 * smooth(seg(t, 0.0, TX * 0.8))
    put(fr, MO.YARI, c8[0] + ox, c8[1], z8, anchor=(S8.YL / 2, S8.YH / 2), rot=a8 - 180, sy=1.6)
    m = np.zeros((H, W), np.float32); r = int(28 * (1 - e)) + 1
    cv2.rectangle(m, (int(x0) + r, int(y0) + r), (int(x1) - r, int(y1) - r), 1.0, -1); m = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))), (0, 0), 1.2)[..., None]
    return (im * m + fr * (1 - m)).astype(np.uint8)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj09_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]; ims = []
        for t in ts:
            frame.fl = 0.0 if t < 9.6 else 0.0
            for q in np.arange(max(T_GO, t - 1.2), t, 1 / 30): frame(q) if t > T_GO and t < T_AR else None
            ims.append(cv2.resize(frame(t), (640, 360)))
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (60, 30, 60), 2)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else: encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
