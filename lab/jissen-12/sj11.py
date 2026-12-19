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
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.9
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
s0 = 12.4; KC = [(0.0, 10, 22, s0 / PD), (0.45, 10, 22, s0 / PD), (M['渡りの実際は'] + 0.3, 42, 9, H / MH), (T_END + 1, 42, 9, H / MH)]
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
            cv2.circle(im, (int(p[0]), int(p[1])), int((r + 3) * a), (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(im, (int(p[0]), int(p[1])), int(r * a), col, -1, cv2.LINE_AA)
    return im
# ---- 3枚の絵 ----
_o, _a = keyG(load(AI + 'sj11_3mai.png')); PAN = sorted(comps(_o, _a, minA=50000), key=lambda s: 0)[:3]
PT = [M['10日間'] - 0.15, M['飛ぶ前に'] - 0.15, M['渡るのを'] - 0.15]; T_DK = M['変わって'] + 0.3
SR = S9.SR
def frame(t):
    im = chizu(t)
    t0 = M['月へ行く'] - 0.1; tx = M['よほど'] + 0.05                     # 月の影絵
    if t0 <= t < tx + 1.2:
        a = seg(t, t0, t0 + 0.25); sc = 0.8 * (a + 0.18 * math.sin(a * math.pi)); f = seg(t, tx, tx + 0.9); y = 330 + 1000 * f ** 2; o, m = S9.DISC[1]
        if f > 0: o = cv2.addWeighted(o, 1 - 0.55 * min(f * 4, 1), np.full_like(o, (150, 140, 150)), 0.55 * min(f * 4, 1), 0)
        cv2.circle(im, (360, int(y)), int(SR * sc + 10), (76, 37, 67), -1, cv2.LINE_AA); put(im, (o, m), 360, y, sc, rot=10 * f * 3)
    d = smooth(seg(t, T_DK, T_DK + 0.6))
    if d > 0: im = cv2.addWeighted(im, 1 - 0.62 * d, np.full_like(im, (70, 34, 62)), 0.62 * d, 0)
    for i, sp in enumerate(PAN):
        if t < PT[i]: continue
        a = seg(t, PT[i], PT[i] + 0.4); e = 1 - (1 - a) ** 3; sc = (0.9 + 0.1 * e + 0.035 * math.sin(a * math.pi)) * (1 + 0.012 * seg(t, PT[i], T_END))
        x = 960 + (i - 1) * 598; y = 545 + (1 - e) * 260 + 5 * math.sin(t * 1.1 + i * 2)
        sh = im.copy(); put(sh, (np.full_like(sp[0], (48, 20, 42)), sp[1]), x + 10, y + 16, sc, alpha=e); cv2.addWeighted(sh, 0.5, im, 0.5, 0, im)
        put(im, sp, x, y, sc, alpha=min(a * 3, 1))
    if t < 0.4: k = smooth(seg(t, 0, 0.4)); return cv2.addWeighted(PREV, 1 - k, im, k, 0)
    return im
PREV = S10.frame(S10.T_END - 0.04)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj11_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (255, 255, 255), 3); cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (60, 30, 60), 2)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else: encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
