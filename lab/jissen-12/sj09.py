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
import modoru as MO, setsu2 as S2, zenza3 as Z3
from kumi import encode, put
from zenza3 import seg, smooth
from sj01_v6 import catmull
from scipy.interpolate import PchipInterpolator as _P
W, H, FPS = 1920, 1080, 30
N = json.load(open('/tmp/narr_vv/sj09_yukkuri.json'))['all']; LEAD = 0.3
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 1.0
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
T_K1, T_K2, T_KX = M['湖の底にも'] - 0.05, M['月にも'] - 0.05, M['行っておらず'] + 0.05
T_ST = M['冬のあいだ'] + 0.1; T_YA = M['槍を受け'] - 0.3; T_HIT = M['槍を受け'] + 0.05
T_GO = M['それでも'] + 0.25; T_AR = M['帰ってきた'] + 0.25
_e = S8.T_END; _m0 = [float(f(min(_e, S8._mt[-1]))) for f in S8._mc]
MC = [(0.0, _m0[0], _m0[1], _m0[2]), (TX, _m0[0], _m0[1], _m0[2]), (T_ST + 0.3, 27, 11, 24.0), (T_GO, 28, 12, 24.0), (T_AR - 0.2, 20, 32, 15.4), (T_END + 1, 20, 31, 15.0)]
_mt = [k[0] for k in MC]; _mc = [_P(_mt, [k[i] for k in MC]) for i in (1, 2)] + [_P(_mt, [math.log(k[3]) for k in MC])]
PC0 = (S8.PX0 + S8.PW / 2, S8.PY0 + S8.PH / 2)
SR = S2.SR; _dm = np.zeros((2 * SR, 2 * SR), np.float32); cv2.circle(_dm, (SR, SR), SR - 3, 1.0, -1, cv2.LINE_AA)
DISC = [(Z3.SIL[:2 * SR, :2 * SR].astype(np.uint8), _dm), (S2.SIL2.astype(np.uint8), _dm)]
def frame(t):
    tt = min(max(t, _mt[0]), _mt[-1]); lon, lat = float(_mc[0](tt)), float(_mc[1](tt)); s = math.exp(float(_mc[2](tt))); k = s / PD
    e = smooth(seg(t, 0.05, TX)); pcx = PC0[0] + (W / 2 - PC0[0]) * e; pcy = PC0[1] + (H / 2 - PC0[1]) * e
    cx, cy = XY(lon, lat); A = np.array([[k, 0, pcx - cx * k], [0, k, pcy - cy * k]], np.float32)
    wp = lambda m: cv2.warpAffine(m, A, (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0).astype(np.float32)[..., None] / 255
    land, afr = wp(LAND), wp(AFR)
    im = cv2.warpAffine(ART, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=S8.CE_.SEA).astype(np.float32); im = np.clip(im, 0, 255).astype(np.uint8)
    P = lambda lon_, lat_: (XY(lon_, lat_)[0] * k + A[0, 2], XY(lon_, lat_)[1] * k + A[1, 2])
    for line in S8.NILE: cv2.polylines(im, [np.array([P(*p) for p in line], np.float32).round().astype(np.int32)], False, S8.CN.tolist(), max(int(5 * s / 17), 3), cv2.LINE_AA)
    ux, uy = P(*UP); pul = 1 + 0.08 * math.sin((t + 3) * 3.2); rr = 5.2 * s * pul; ra = 1 - 0.6 * smooth(seg(t, T_GO, T_GO + 0.8))
    ov = im.copy(); cv2.circle(ov, (int(ux), int(uy)), int(rr), (120, 190, 255), -1, cv2.LINE_AA); cv2.addWeighted(ov, 0.38 * ra, im, 1 - 0.38 * ra, 0, im)
    cv2.circle(im, (int(ux), int(uy)), int(rr), (90, 160, 250), max(int(5 * ra), 2), cv2.LINE_AA)
    # 道すじの線
    g = seg(t, T_GO, T_AR); d = smooth(g) * 0.3 + g * 0.7; n = int(d * (len(RP) - 1))
    if n > 1:
        pts = (RP[:n + 1] * k + np.array([A[0, 2], A[1, 2]])).round().astype(np.int32)
        cv2.polylines(im, [pts], False, (255, 255, 255), max(int(13 * s / 17), 9), cv2.LINE_AA); cv2.polylines(im, [pts], False, (80, 92, 226), max(int(7 * s / 17), 5), cv2.LINE_AA)
    dx, dy = P(*DE); ar = smooth(seg(t, T_AR, T_AR + 0.4)); dp = 1 + 0.5 * ar * (1 + 0.25 * math.sin((t - T_AR) * 4))
    cv2.circle(im, (int(dx), int(dy)), int(13 * dp), (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(im, (int(dx), int(dy)), int(8 * dp), (95, 80, 210), -1, cv2.LINE_AA)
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
            MO.bird(im, MO.LND[6], MO.LA_[6], dx + 4, dy - 16, bs * 1.25, MO.LNECK[6])
    # 影絵の丸（湖・月）
    for i, (t0, x0) in enumerate(((T_K1, 300), (T_K2, 640))):
        if t >= t0 and t < T_KX + 1.2:
            a = seg(t, t0, t0 + 0.25); sc = 0.62 * (a + 0.18 * math.sin(a * math.pi)); f = seg(t, T_KX + 0.12 * i, T_KX + 0.9 + 0.12 * i)
            y = 300 + 1000 * f ** 2; o, m = DISC[i]
            if f > 0: o = cv2.addWeighted(o, 1 - 0.55 * min(f * 4, 1), np.full_like(o, (150, 140, 150)), 0.55 * min(f * 4, 1), 0)
            sh = im.copy(); cv2.circle(sh, (int(x0 + 8), int(y + 12)), int(SR * sc + 6), (120, 95, 110), -1, cv2.LINE_AA); cv2.addWeighted(sh, 0.35, im, 0.65, 0, im)
            cv2.circle(im, (int(x0), int(y)), int(SR * sc + 9), (76, 37, 67), -1, cv2.LINE_AA)
            put(im, (o, m), x0, y, sc, rot=(8 if i else -6) * f * 3)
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
