# sj10「記録計と1円玉」（人の手は出さない。作り手：人が入るとAIっぽくなるので、できるだけ人を入れない）
# 言葉と画面
#   それから200年           → 地図から、コウノトリが降りたあの野原へ。左から右へ光がなでるように、同じ場所の「今」に変わる（屋根のパネル・遠くの風車・柵）
#   槍に頼らなくても、今は → 柵の杭に止まっているツバメへ、カメラが寄っていく
#   鳥の背中に、1グラムほどの記録計を → ツバメの大写し。背中に小さな記録計がぽんと付く。光がきらり
#   付けておけば           → ツバメがまばたき
#   どこをどう飛んだのかが、後から分かります → 地図。ドイツからアフリカの南へ、点が1つずつ打たれていく（地図も南へ動いて引く）
#   1円玉、1枚ぶんの重さです → 暗い台の上のてんびん。左の皿に記録計がのって傾き、右の皿に1円玉がのって、つり合う
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import os
import sj09 as S9, sj08 as S8, modoru as MO, zenza3 as Z3
import nen as NEN
from kumi import load, encode, put, keyG, comps
from zenza3 import seg, smooth
from sj01_v6 import catmull
from scipy.interpolate import PchipInterpolator as _P
W, H, FPS = 1920, 1080, 30
AI = Z3.AI
N = json.load(open('/tmp/narr_vv/sj10_yukkuri.json'))['all']; LEAD = 0.6   # 年の札を見せる間を、語りの前に少し取る
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.35
HARU = MO.HARU; IMA = load(AI + 'sj10_ima.png')
# ---- ツバメの大写し・記録計・1円玉 ----
_o, _a = keyG(load(AI + 'sj10_tsubame_yori.png')); _o, _a = _o[:, :768], _a[:, :768].copy()
_n, _lab, _st, _ = cv2.connectedComponentsWithStats((_a > 0.3).astype(np.uint8)); _k = 1 + int(np.argmax(_st[1:, 4])); _a = _a * (_lab == _k)
_ys, _xs = np.where(_a > 0.3); TB = (_o[_ys.min():_ys.max() + 1, _xs.min():_xs.max() + 1].copy(), _a[_ys.min():_ys.max() + 1, _xs.min():_xs.max() + 1].copy()); _ox, _oy = _xs.min(), _ys.min()
_fy = TB[1].shape[0]; _fxs = np.where(TB[1][int(_fy * 0.75):int(_fy * 0.82)].max(axis=0) > 0.3)[0]
_dk = (TB[0].astype(int).sum(axis=2) < 110) & (TB[1] > 0.8); _dk[:, :TB[0].shape[1] // 2] = False; _dk[TB[0].shape[0] // 3:] = False
_ey, _ex = np.where(_dk); EYE = (int(_ex.mean()), int(_ey.mean()))
TB2 = (TB[0].copy(), TB[1]); _hc = TB[0][EYE[1] - 30, EYE[0] - 6].tolist(); cv2.circle(TB2[0], EYE, 19, _hc, -1, cv2.LINE_AA); cv2.line(TB2[0], (EYE[0] - 13, EYE[1] + 2), (EYE[0] + 13, EYE[1] + 2), (40, 16, 34), 5, cv2.LINE_AA)
_fa = np.where(TB[1][-6:].max(axis=0) > 0.3)[0]; _legs = np.where((TB[1][int(_fy * 0.80):] > 0.3).any(axis=1))[0]
FEET = (430.0 - _ox, 632.0 - _oy)                                       # 足のうら（シートで読んだ位置）
BACK = (392.0 - _ox, 398.0 - _oy)                                       # 背中のまん中
_do, _da = keyG(load(AI + 'sj10_dougu.png')); _cs = comps(_do, _da, minA=3000)
KEI, COIN = _cs[0], _cs[1]
# ---- てんびん ----
_to, _ta = keyG(load(AI + 'sj10_tenbin.png')); _n, _lab, _st, _cen = cv2.connectedComponentsWithStats(cv2.dilate((_ta > 0.3).astype(np.uint8), np.ones((9, 9), np.uint8)))
def _part(pt):
    k = _lab[pt[1], pt[0]]; m = (_lab == k); ys, xs = np.where(m); return (_to[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy(), (_ta * m)[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()), (xs.min(), ys.min())
(DAI, _d0), (SAO, _s0), (SARA, _r0) = _part((356, 500)), _part((1053, 200)), _part((1051, 830))
DAI_P = (356 - _d0[0], 179 - _d0[1]); SAO_P = (1053 - _s0[0], 200 - _s0[1]); SAO_L = 379.0; SAO_D = 44.0; SARA_T = (SARA[0].shape[1] / 2, 12.0); SARA_S = 385.0
# さおの傾き：左に記録計がのる → 左が下がる → 右に1円玉 → ゆれて水平に（ばねの式で、少しゆれてから止まる）
T_S0 = M['1円玉'] - 0.75; T_K = M['1円玉'] - 0.1; T_C = M['1枚ぶん'] - 0.1
_ts = np.arange(0, T_END + 2, 1 / 240); _th = np.zeros_like(_ts); _v = 0.0; _x = 0.0
for i, t_ in enumerate(_ts):
    tgt = 0.0 if t_ < T_K + 0.28 else (-13.0 if t_ < T_C + 0.28 else 0.0)
    _v += ((tgt - _x) * 60 - _v * 6.5) / 240; _x += _v / 240; _th[i] = _x
def tenbin(t):
    fr = S8.BASE.copy(); q = 0.86; ap = smooth(seg(t, T_S0, T_S0 + 0.45)); P = (W / 2, 250 + 60 * (1 - ap))
    th = float(np.interp(t, _ts, _th)); c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
    lay = fr.copy()
    put(lay, DAI, P[0], P[1], q, anchor=DAI_P)
    hooks = []
    for sg in (-1, 1):
        hx, hy = P[0] + (sg * SAO_L * c - SAO_D * s) * q, P[1] + (sg * SAO_L * s + SAO_D * c) * q; hooks.append((hx, hy))
        put(lay, SARA, hx, hy, q, anchor=SARA_T)
    put(lay, SAO, P[0], P[1], q, anchor=SAO_P, rot=th)
    for i, (sp, t0, wd) in enumerate(((KEI, T_K, 150.0), (COIN, T_C, 205.0))):
        if t < t0: continue
        f = seg(t, t0, t0 + 0.28) ** 2; hx, hy = hooks[i]; k = wd / sp[0].shape[1] * q
        yb = hy + (SARA_S + 6) * q; y = -200 + (yb - (-200)) * f
        put(lay, sp, hx, y, k, anchor=(sp[0].shape[1] / 2, sp[0].shape[0] if i else sp[0].shape[0] * 0.62))
    return cv2.addWeighted(lay, ap, fr, 1 - ap, 0) if ap < 1 else lay
# ---- 野原（昔 → 今）とツバメ ----
POST = (1224.0, 668.0); KS = 0.105                                      # 杭のてっぺん・遠くのツバメの大きさ
T_W0, T_W1 = M['200年'] - 0.15, M['200年'] + 0.75
FC = [(0.0, 836, 470.5, 1.17), (M['槍に'] + 0.1, 850, 480, 1.2), (M['鳥の背中に'] - 0.2, POST[0] - 14, POST[1] - 20, 5.2), (M['どこを'] + 0.5, POST[0] - 10, POST[1] - 22, 5.6)]
_ft = [k[0] for k in FC]; _f = [_P(_ft, [k[i] for k in FC]) for i in (1, 2)] + [_P(_ft, [math.log(k[3]) for k in FC])]
T_KEI = M['1グラム'] - 0.1; BLINK = [M['付けて'] + 0.1, M['槍に'] + 0.9]
_wx = np.arange(1672, dtype=np.float32)[None, :, None]
def nohara(t):
    tt = min(max(t, 0), _ft[-1]); z = math.exp(float(_f[2](tt))); cx, cy = float(_f[0](tt)), float(_f[1](tt))
    cx = min(max(cx, W / 2 / z), 1672 - W / 2 / z); cy = min(max(cy, H / 2 / z), 941 - H / 2 / z)
    g = seg(t, T_W0, T_W1)
    if g <= 0: img = HARU
    elif g >= 1: img = IMA
    else:
        m = np.clip((g * (1672 + 500) - 250 - _wx) / 250 + 0.5, 0, 1); img = (IMA * m + HARU * (1 - m)); img += 60 * np.clip(1 - np.abs(m - 0.5) * 2, 0, 1) ; img = np.clip(img, 0, 255).astype(np.uint8)
    Mo = np.array([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]], np.float32)
    fr = cv2.warpAffine(img, Mo, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    px, py = Mo[0, 0] * POST[0] + Mo[0, 2], Mo[1, 1] * POST[1] + Mo[1, 2]
    if g > 0.75:
        sc = KS * z; al = smooth(seg(g, 0.75, 1.0)); br = 1 + 0.012 * math.sin(t * 2.4)
        sp = TB2 if any(0 <= t - b < 0.13 for b in BLINK) else TB
        put(fr, sp, px, py + 2, sc, anchor=FEET, alpha=al, sy=br)
        if False:
            a = seg(t, T_KEI, T_KEI + 0.3); pop = a * (1 + 0.35 * math.sin(a * math.pi)); kk = 150.0 / KEI[0].shape[1] * sc
            bx, by = px + (BACK[0] - FEET[0]) * sc, py + 2 + (BACK[1] - FEET[1]) * sc * br
            put(fr, KEI, bx - 4 * sc, by - 6 * sc - (1 - a) * 60, kk * pop, rot=-38)
            gl = seg(t, M['記録計'] - 0.05, M['記録計'] + 0.5)
            if 0 < gl < 1:
                ov = fr.copy(); r = int((10 + 70 * gl) * sc / 0.9); cv2.circle(ov, (int(bx), int(by - 20 * sc)), r, (255, 255, 255), max(int(8 * (1 - gl)), 1), cv2.LINE_AA); cv2.addWeighted(ov, 0.8 * (1 - gl), fr, 1 - 0.8 * (1 - gl), 0, fr)
    # 年の札：1822 と出て、光がなでるのに合わせて 2022 まで数え上がり、閉じる
    NEN.draw(fr, 1822 + 200 * smooth(seg(t, T_W0 + 0.05, T_W1 + 0.1)), 960, 150, NEN.op(t, 0.4, M['槍に'] + 0.55)); return fr
# ---- 地図：点の道すじ ----
# 広く引くので、sj09 より広い範囲の地図を作る（端で陸が切れて見えないように）
GL0, GL1, GB0, GB1, GPD = -95.0, 125.0, -42.0, 72.0, 22.0
GW, GH = int((GL1 - GL0) * GPD * S8.KX), int((GB1 - GB0) * GPD)
def GXY(lon, lat): return ((lon - GL0) * GPD * S8.KX, (GB1 - lat) * GPD)
LAND10 = np.zeros((GH, GW), np.uint8)
def _gfill(geom, v):
    for poly in S8._polys(geom):
        ext = poly[0]
        if max(p[0] for p in ext) < GL0 - 5 or min(p[0] for p in ext) > GL1 + 5 or max(p[1] for p in ext) < GB0 - 5: continue
        cv2.fillPoly(LAND10, [np.array([GXY(*p[:2]) for p in ext], np.float32).round().astype(np.int32)], v, cv2.LINE_AA)
        for hole in poly[1:]: cv2.fillPoly(LAND10, [np.array([GXY(*p[:2]) for p in hole], np.float32).round().astype(np.int32)], 0, cv2.LINE_AA)
for f in json.load(open(S8.NE + 'ne_50m_land.geojson'))['features']: _gfill(f['geometry'], 255)
for f in json.load(open(S8.NE + 'ne_50m_lakes.geojson'))['features']:
    if (f['properties'].get('scalerank') or 9) <= 1: _gfill(f['geometry'], 0)
ART10 = S8.CE_.make(GL0, GL1, GB0, GB1, GPD)
TRK = [S9.DE, (6.5, 47.5), (1.5, 42.5), (-3.0, 37.0), (-4.0, 31.0), (0.0, 22.0), (5.0, 13.0), (11.0, 5.0), (16.0, -3.0), (21.0, -11.0)]
TP, TL = catmull([GXY(*p) for p in TRK], n=900); ND = 34
T_M0 = M['これで'] - 0.15; T_D0, T_D1 = M['これで'] + 0.3, T_END - 0.6
KC = [(T_M0 - 0.2, 9, 47, 19.0), (T_D0, 9, 46, 19.0), (T_D1, 10, 23, 12.6), (T_END + 1, 10, 22, 12.4)]
_kt = [k[0] for k in KC]; _kc = [_P(_kt, [k[i] for k in KC]) for i in (1, 2)] + [_P(_kt, [math.log(k[3]) for k in KC])]
def chizu(t):
    tt = min(max(t, _kt[0]), _kt[-1]); lon, lat = float(_kc[0](tt)), float(_kc[1](tt)); s = math.exp(float(_kc[2](tt))); k = s / GPD
    cx, cy = GXY(lon, lat); A = np.array([[k, 0, W / 2 - cx * k], [0, k, H / 2 - cy * k]], np.float32)
    land = cv2.warpAffine(LAND10, A, (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0).astype(np.float32)[..., None] / 255
    im = cv2.warpAffine(ART10, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=S8.CE_.SEA)
    g = seg(t, T_D0, T_D1); nd = g * ND
    for i in range(ND):
        if i > nd: break
        a = min(nd - i, 1.0); p = TP[int(i / (ND - 1) * (len(TP) - 1))] * k + np.array([A[0, 2], A[1, 2]]); r = max(9 * s / 14, 6) * (a + 0.4 * math.sin(a * math.pi))
        S8.SH.dot(im, p[0], p[1], r, (120, 235, 255))
    p0 = TP[0] * k + np.array([A[0, 2], A[1, 2]]); put(im, TB, p0[0], p0[1] - 14, 0.16 * (s / 14) ** 0.5, anchor=FEET)
    return im
import sj09b as S9B
MAP_END = S9B.frame(S9B.T_END - 0.04)                                   # 前の場面（はく製）の終わりの絵
TXB = M['これで'] - 0.15
GEO = load(AI + 'sj10_geo.png'); T_G0 = M['鳥の背中に'] - 0.35
# 3版（作り手・2026-12-19「完全に止まってほしい。光るのは1個前のに戻して。てんびんはやめて 3-1 に統合：左上に1円玉を出す。ぐいっと寄るのはやめる。1円玉はリアルに」）
GEOF = cv2.warpAffine(GEO, np.float32([[1.16, 0, W / 2 - 836 * 1.16], [0, 1.16, H / 2 - 470 * 1.16]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)   # 動かさない
_xs = np.arange(W, dtype=np.float32)[None, :] + np.arange(H, dtype=np.float32)[:, None] * 0.4
_gm = np.zeros((H, W), np.float32); cv2.ellipse(_gm, (883, 581), (174, 81), 0, 0, 360, 1.0, -1); _gm = cv2.GaussianBlur(_gm, (0, 0), 20)
def _coin():
    p = AI + 'sj10_1en.png'
    if not os.path.exists(p): return None
    o = load(p); g = ((o[..., 1] > 170) & (o[..., 2] < 110) & (o[..., 0] < 110)).astype(np.uint8); a_ = cv2.GaussianBlur(cv2.erode(1 - g, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.0); ys, xs = np.where(a_ > 0.3); return (o[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy(), a_[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy())
EN1 = _coin(); T_EN = M['1円玉'] - 0.15
def geo(t):
    fr = GEOF.copy(); w = seg(t, M['記録計'] - 0.1, M['記録計'] + 0.7)
    if 0 < w < 1:                                                      # 記録計の上を光がすべる（1個前の形）
        g2 = (np.exp(-((_xs - (500 + 1300 * w)) / 60) ** 2) * _gm * 0.6)[..., None]; fr = (fr * (1 - g2) + 255 * g2).astype(np.uint8)
    if EN1 is not None and t >= T_EN:                                   # 左上に1円玉
        a = seg(t, T_EN, T_EN + 0.3); pop = a + 0.18 * math.sin(a * math.pi); k = 330.0 / EN1[0].shape[1] * pop; cx, cy = 330, 290
        sh = fr.copy(); cv2.ellipse(sh, (cx + 14, cy + 20), (int(165 * pop), int(165 * pop)), 0, 0, 360, (60, 40, 50), -1, cv2.LINE_AA); cv2.addWeighted(sh, 0.3, fr, 0.7, 0, fr)
        put(fr, EN1, cx, cy, k)
    return fr
def frame(t):
    if t < 0.5: k = smooth(seg(t, 0.0, 0.5)); return cv2.addWeighted(MAP_END, 1 - k, nohara(t), k, 0)
    if t < T_G0: return nohara(t)
    if t < T_G0 + 0.4: k = smooth(seg(t, T_G0, T_G0 + 0.4)); return cv2.addWeighted(nohara(t), 1 - k, geo(t), k, 0)
    if t < TXB: return geo(t)
    if t < TXB + 0.35: k = smooth(seg(t, TXB, TXB + 0.35)); return cv2.addWeighted(geo(t), 1 - k, chizu(t), k, 0)
    return chizu(t)                                                    # てんびんの場面はやめた
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj10_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (255, 255, 255), 3); cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (60, 30, 60), 2)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else: encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
