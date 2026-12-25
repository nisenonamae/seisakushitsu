# sj11「記録が集まる・3羽の予告」
# 言葉と画面
#   そうやって集まった記録を、並べてみると → てんびんから地図へ。さっきのツバメの点の道すじ。カメラが引くと、世界じゅうで別の鳥たちの点の道すじが次々にのびる
#   渡りの実際は、月へ行くという空想よりも → 左上に、幻灯機の月の影絵の丸がぽんと出る
#   よほど変わっていました               → 丸が色あせて落ちる。地図が暗くなる
#   10日間、まったく降りない鳥           → 1枚め：昼と夜の海の上を飛ぶシギ
#   飛ぶ前に、自分の内臓を縮める鳥       → 2枚め：体の中の図（脂肪と、小さな胃腸）
#   渡るのを、やめてしまった鳥           → 3枚め：屋根の巣で、仲間を見送るコウノトリ
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sj10 as S10, sj09 as S9, sj08 as S8, zenza3 as Z3
from kumi import load, encode, put, keyG, comps
from zenza3 import seg, smooth
from sj01_v6 import catmull
from scipy.interpolate import PchipInterpolator as _P
W, H, FPS = 1920, 1080, 30
AI = Z3.AI
N = json.load(open('/tmp/narr_vv/sj11_yukkuri.json'))['all']; LEAD = 0.45
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 1.7
# ---- 世界の地図 ----
L0, L1, B0, B1, PD = -180.0, 180.0, -60.0, 78.0, 12.0; KX = S8.KX
MW, MH = int((L1 - L0) * PD * KX), int((B1 - B0) * PD)
def XY(lon, lat): return ((lon - L0) * PD * KX, (B1 - lat) * PD)
LAND = np.zeros((MH, MW), np.uint8)
for f in json.load(open(S8.NE + 'ne_50m_land.geojson'))['features']:
    for poly in S8._polys(f['geometry']):
        if max(p[1] for p in poly[0]) < B0: continue
        cv2.fillPoly(LAND, [np.array([XY(*p[:2]) for p in poly[0]], np.float32).round().astype(np.int32)], 255, cv2.LINE_AA)
ART = S8.CE_.make(L0, L1, B0, B1, PD)
TRK = [(S10.TRK, (70, 50, 235), -9), ([(11, 54), (20, 46), (29, 41), (33, 34), (32, 20), (31, 5), (30, -15), (27, -28)], (255, 80, 200), 0.2),
       ([(143, 43), (147, 28), (150, 8), (149, -14), (146, -37)], (70, 50, 235), 0.7), ([(128, 50), (112, 34), (94, 26), (78, 16), (55, 9), (40, -5), (29, -24)], (40, 30, 40), 1.1),
       ([(-66, 45), (-63, 30), (-60, 16), (-58, 6)], (255, 80, 200), 1.5), ([(-72, 66), (-45, 62), (-18, 58), (-4, 50), (-4, 36), (-8, 16)], (40, 30, 40), 1.9),
       ([(124, 37), (140, 50), (165, 60), (178, 62)], (70, 50, 235), 2.3)]
TPS = [(catmull([XY(*p) for p in pts], n=600)[0], col, t0) for pts, col, t0 in TRK]
s0 = 12.4; KC = [(0.0, 10, 22, s0 / PD), (0.45, 10, 22, s0 / PD), (M['渡り鳥の実際は'] + 0.3, 42, 9, H / MH), (T_END + 1, 42, 9, H / MH)]
_kt = [k[0] for k in KC]; _kc = [_P(_kt, [k[i] for k in KC]) for i in (1, 2)] + [_P(_kt, [math.log(k[3]) for k in KC])]
def chizu(t):
    tt = min(max(t, 0), _kt[-1]); k = math.exp(float(_kc[2](tt))); cx, cy = XY(float(_kc[0](tt)), float(_kc[1](tt)))
    A = np.array([[k, 0, W / 2 - cx * k], [0, k, H / 2 - cy * k]], np.float32)
    land = cv2.warpAffine(LAND, A, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT, borderValue=0).astype(np.float32)[..., None] / 255
    im = cv2.warpAffine(ART, A, (W, H), flags=cv2.INTER_AREA if k < 0.8 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=S8.CE_.SEA)
    for pts, col, t0 in TPS:
        g = seg(t, t0, t0 + 2.2); n = int(g * (len(pts) - 1)); r = max(7 * k ** 0.5, 5)
        for j in range(0, n + 1, 18):
            p = pts[j] * k + np.array([A[0, 2], A[1, 2]]); a = min((n - j) / 18, 1.0)
            S9.SH.dot(im, p[0], p[1], r * a * 0.7, col)
    return im
# ---- これから出てくる鳥が、一気に出る（作り手・2026-12-19「3-2 で先の展開をネタバラシするのは良くない。これから紹介する鳥を一気に出すやつがワクワクした」）----
#   3つの世界へ飛びこむ場面（10日間降りない鳥…）と「今までの空想」の丸は、やめた。地図 → 図鑑の紙の色に変わって、鳥が次々にぽんぽんと出る。文字は出さない
ZK = cv2.resize(cv2.imread(AI + 'tori_zukan.png'), (W, H), interpolation=cv2.INTER_CUBIC); KAMI = np.median(ZK[:40].reshape(-1, 3), axis=0)
_d = (np.abs(ZK.astype(np.int16) - KAMI).max(2) > 14).astype(np.uint8); _n, _l, _s, _c = cv2.connectedComponentsWithStats(cv2.dilate(_d, np.ones((31, 31), np.uint8)))
TORI = sorted([tuple(int(v) for v in _s[i][:4]) for i in range(1, _n) if _s[i][4] > 9000], key=lambda r: (r[1] + r[3] / 2 > H / 2, r[0]))
T_ZK = 1e9; T_END = LEAD + N['dur'] + 0.35   # 鳥の一覧はやめた（作り手・2026-12-19「とり一覧の場面を無くして」）
_m = np.zeros((H, W), np.uint8); _cs, _ = cv2.findContours(cv2.dilate(_d, np.ones((13, 13), np.uint8)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(_m, _cs, -1, 255, -1)
ZM = cv2.GaussianBlur(_m, (0, 0), 5).astype(np.float32)[..., None] / 255          # 鳥の形だけを切り出す（白い体の中もうめる）。四角い跡を出さない
ZS = 0.84                                                                           # 全体を少し小さく置く（端の鳥が切れないように）
def zukan(t):
    im = np.full((H, W, 3), KAMI, np.float32); zz = ZS
    for i, (x, y, w, h) in enumerate(TORI):
        a = seg(t, T_ZK + 0.3 + 0.07 * i, T_ZK + 0.3 + 0.07 * i + 0.26)
        if a <= 0: continue
        sc = zz * (0.72 + 0.28 * (a + 0.28 * math.sin(a * math.pi))); nw, nh = max(int(w * sc), 2), max(int(h * sc), 2)
        p = cv2.resize(ZK[y:y + h, x:x + w], (nw, nh), interpolation=cv2.INTER_AREA).astype(np.float32); m = cv2.resize(ZM[y:y + h, x:x + w], (nw, nh), interpolation=cv2.INTER_AREA)[..., None] * min(a * 1.6, 1)
        cx, cy = W / 2 + (x + w / 2 - W / 2) * zz, H / 2 + (y + h / 2 - H / 2) * zz + 26 * (1 - a)
        x0, y0 = int(cx - nw / 2), int(cy - nh / 2); xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + nw, W), min(y0 + nh, H)
        mm = m[ya - y0:yb - y0, xa - x0:xb - x0]; im[ya:yb, xa:xb] = im[ya:yb, xa:xb] * (1 - mm) + p[ya - y0:yb - y0, xa - x0:xb - x0] * mm
    return im.astype(np.uint8)
def frame(t):
    if t >= T_ZK + 0.3: return zukan(t)
    im = chizu(t)
    k = seg(t, T_ZK, T_ZK + 0.3)
    if k > 0: im = cv2.addWeighted(im, 1 - k, np.full_like(im, KAMI.astype(np.uint8)), k, 0)
    if t < 0.4: kk = smooth(seg(t, 0, 0.4)); return cv2.addWeighted(PREV, 1 - kk, im, kk, 0)
    return im
PREV = S10.frame(S10.T_END - 0.04)
# ==== 5版（作り手・2026-12-25・下絵 OK）====  3-1 と同じ1枚の世界の地図（sekai）の中を引いていく。鳥たちが実際に動いて、あとに線を残す → 東から夜が来る → 夜の日本へ降りていく
import sekai as SK
LEAD = 0.45; T_END = LEAD + N['dur'] + 0.30; _lg = math.log
def _keys(L): t_ = [k[0] for k in L]; f = [_P(t_, [k[i] for k in L]) for i in range(1, len(L[0]))]; return lambda t: [float(g(min(max(t, t_[0]), t_[-1]))) for g in f]
T_Y0, T_Y1 = M['今までの'] - 0.1, M['変わって'] + 0.15; T_OR = M['変わって'] - 0.05        # 夜が来る・日本へ降りはじめる
_c0 = S10._ks(S10.T_END); _kc5 = _keys([(0, *_c0[:3]), (0.45, 10, 24, _lg(12.0)), (M['渡り鳥の実際は'] + 0.2, 40, 11, _lg(8.0)), (T_OR, 46, 12, _lg(8.05)), (T_OR + 0.75, 118, 30, _lg(14)), (T_END, 138.5, 36.3, _lg(46))])
def _mi(p, n=700): return catmull([SK.XY(*q) for q in p], n=n)[0]
# 道すじは、この動画に出てくる鳥のおおよその道（要確認：線は説明のための形）。(点, 色, 出る時刻, かかる秒, 真上から見た絵)
AO, AKA, KI, MO_ = (255, 236, 150), (120, 130, 255), (120, 235, 255), (255, 200, 240)
MI5 = [(_mi([(11, 54), (20, 46), (29, 41), (33, 34), (32, 20), (31, 5), (30, -15), (27, -28)]), AKA, 0.35, 3.1, 4), (_mi([(143, 43), (147, 28), (150, 8), (149, -14), (146, -37)]), AO, 0.9, 2.6, 5),
       (_mi([(128, 50), (112, 36), (94, 26), (78, 16), (60, 8), (42, -5), (30, -24)]), MO_, 1.15, 3.0, 5), (_mi([(-66, 45), (-63, 30), (-60, 16), (-57, 5)]), KI, 1.4, 2.2, 0),
       (_mi([(-45, 66), (-30, 50), (-28, 25), (-25, 0), (-28, -25), (-30, -50)]), AO, 0.75, 3.4, 7), (_mi([(100, 58), (98, 44), (90, 29), (80, 20)]), KI, 1.6, 2.4, 6), (_mi([(178, 60), (178, 30), (176, 0), (175, -34)]), AKA, 1.5, 2.8, 5)]
_xx = np.arange(0, W, 4, dtype=np.float32)[None, :]; _yy = np.arange(0, H, 4, dtype=np.float32)[:, None]
def yoru_men(t, P):                                                      # 夜の側：地図の経度に沿って、東から西へ動く
    if t < T_Y0: return 0.0
    g = seg(t, T_Y0, T_Y1)
    if g >= 1: return 1.0
    lo = 215 - 330 * (g ** 1.15); x0, y0 = P(lo, 11); x1, _ = P(lo + 34, 11); hab = max(x1 - x0, 60); d = (_xx - x0 + (_yy - y0) * .28 - 50 * np.sin(_yy / 190)) / hab
    n = np.clip(d, 0, 1).astype(np.float32); n = n * n * (3 - 2 * n); return cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
def frame(t):
    lon, lat, ls = _kc5(t); s = math.exp(ls); hom = SK._hom(lon, lat, s, 90)
    def P0(lo, la): x, y = SK.XY(lo, la); v = hom @ np.array([x, y, 1.0]); return float(v[0] / v[2]), float(v[1] / v[2])
    ny = yoru_men(t, P0); im, P = SK.chizu(lon, lat, s, 90, yoru=ny); a_ = 1 - smooth(seg(t, T_OR + 0.15, T_OR + 0.6)); lay = im.copy()
    Q = lambda p: (p[0] * hom[0, 0] + hom[0, 2], p[1] * hom[1, 1] + hom[1, 2]); kd = hom[2, 2]; Q = (lambda p, k=kd: ((p[0] * hom[0, 0] + hom[0, 2]) / k, (p[1] * hom[1, 1] + hom[1, 2]) / k))
    if a_ > 0:
        p0, mk = S10.tabi(lay, P, S10.T_END + t, s); tori_ = [(p0, mk, 0)]
        for pts, col, t0, du, kd_ in MI5:
            g = seg(t, t0, t0 + du); n = int(g * (len(pts) - 1))
            if g <= 0: continue
            seglen = max(int(95 * len(pts) / max(float(np.abs(np.diff(pts, axis=0)).sum()), 1)), 1)
            for j in range(0, n + 1, seglen): q = Q(pts[j]); a = min((n - j) / seglen, 1.0); S9.SH.dot(lay, q[0], q[1], 5.4 * a, col)
            q0, q1 = Q(pts[n]), Q(pts[min(n + 12, len(pts) - 1)]) if n < len(pts) - 2 else Q(pts[n]); qb = Q(pts[max(n - 12, 0)]); tori_.append((q0, math.degrees(math.atan2(q1[1] - qb[1], q1[0] - qb[0])), kd_))
        for i, (q, mk, k_) in enumerate(tori_): S10.ue(lay, (int((t * 7.5 + i * .37) * 4) % 4 if k_ == 0 else k_), q[0], q[1], S10._UES * (1.2 + .05 * math.sin(t * 9 + i)), mk)
        im = lay if a_ >= 1 else cv2.addWeighted(lay, a_, im, 1 - a_, 0)
    return im
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj11_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (255, 255, 255), 3); cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (60, 30, 60), 2)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else: encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
