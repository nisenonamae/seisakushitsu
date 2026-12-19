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
# ---- 3つの世界へ飛びこむ（作り手・2026-12-19「kurzgesagt の旅動画は、惑星から惑星に移ったり別の世界に行ったりインパクトが大きい。この説明だとインパクトとワクワク感が足りない」）----
#   カードを並べるのをやめる。地図の1点へ急に寄って、白く光って、画面いっぱいの「別の世界」に出る。それを3回（大洋のまん中 → 鳥の体の中 → 夕焼けの空）
UMI, NAKA, MURE = (load(AI + n) for n in ('sj11_umi.png', 'sj11_naka.png', 'sj11_mure.png'))
PT = [M['10日間'] - 0.25, M['飛ぶ前に'] - 0.25, M['渡るのを'] - 0.25]; T_DK = M['変わって'] + 0.3
DIVE = [(165.0, 22.0), (122.0, 36.0), (-5.0, 39.5)]                      # 飛びこむ先：太平洋のまん中／黄海／スペイン
def _warp(img, z, cx, cy): return cv2.warpAffine(img, np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def w_umi(u):                                                          # 昼と夜が何度もめぐる。鳥はずっと飛んでいる
    z = 1.34 - 0.16 * smooth(seg(u, 0, 2.6)); im = _warp(UMI, z, 760 + 26 * u, 470 + 6 * math.sin(u * 2.2)).astype(np.float32)
    ph = 0.12 + u * 1.25; n = min(max(0.5 - 1.6 * math.sin(ph * 2 * math.pi), 0), 1)   # 0＝昼・1＝夜
    im = im * (1 - 0.74 * n) + np.array((92, 34, 30), np.float32) * 0.74 * n
    a = ph * 2 * math.pi; sx, sy = 960 - 1180 * math.cos(a), 640 - 560 * math.sin(a); mx, my = 960 + 1180 * math.cos(a), 640 + 560 * math.sin(a)
    im = np.clip(im, 0, 255).astype(np.uint8)
    if sy < 650: cv2.circle(im, (int(sx), int(sy)), 62, (120, 225, 255), -1, cv2.LINE_AA)
    if my < 650: cv2.circle(im, (int(mx), int(my)), 50, (226, 240, 250), -1, cv2.LINE_AA); cv2.circle(im, (int(mx + 22), int(my - 10)), 44, tuple(int(v) for v in im[max(int(my) - 120, 0), int(min(max(mx, 0), W - 1))]), -1, cv2.LINE_AA)
    if n > 0.5:
        for i in range(40): cv2.circle(im, ((i * 397) % W, (i * 173) % 560), 2, (240, 240, 250), -1, cv2.LINE_AA)
    return im
def w_naka(u):                                                         # 脂肪の洞くつの奥、小さな胃腸へ
    g = smooth(seg(u, 0, 2.3)); z = 1.2 + 1.5 * g ** 1.6; return _warp(NAKA, z, 836 + 4 * math.sin(u * 3), 470 + 26 * g)
def w_mure(u):                                                         # 飛び去る群れ → 巣に残った1羽
    g = smooth(seg(u, 0.1, 2.2)); z = 1.9 - 0.72 * g; return _warp(MURE, z, 1180 - 330 * g, 300 + 160 * g)
WFN = [w_umi, w_naka, w_mure]
def frame(t):
    i = max([j for j in range(3) if t >= PT[j]] or [-1])
    if i >= 0 and t >= PT[i]:
        u = t - PT[i]; fr = WFN[i](u); fl = 1 - seg(u, 0, 0.3)                  # 別の世界に出る（白い光が引いていく）
        if fl > 0: fr = cv2.addWeighted(fr, 1 - fl, np.full_like(fr, 255), fl, 0)
        if i < 2:
            v = seg(t, PT[i + 1] - 0.4, PT[i + 1])                       # 次の世界へ：ぐっと寄って白く光る
            if v > 0: z = 1 + 2.2 * v ** 2.4; fr = cv2.warpAffine(fr, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); fr = cv2.addWeighted(fr, 1 - v ** 2, np.full_like(fr, 255), v ** 2, 0)
        return fr
    im = chizu(t)
    t0 = M['今までの'] - 0.1; tx = M['変わって'] - 0.15                    # 今までの空想のしるし（湖・月・ネズミの丸が左から順にぽん）。作り手・2026-12-19「今までの空想に負けないくらい」
    if t0 <= t < tx + 1.3:
        for j in range(3):
            a = seg(t, t0 + 0.16 * j, t0 + 0.16 * j + 0.25)
            if a <= 0: continue
            sc = 0.62 * (a + 0.18 * math.sin(a * math.pi)); f = seg(t, tx + 0.08 * j, tx + 0.08 * j + 0.9); y = 300 + 1000 * f ** 2; x = 300 + 330 * j; o, m = KUU[j]
            if f > 0: o = cv2.addWeighted(o, 1 - 0.55 * min(f * 4, 1), np.full_like(o, (150, 140, 150)), 0.55 * min(f * 4, 1), 0)
            cv2.circle(im, (x, int(y)), int(SR * sc + 9), (76, 37, 67), -1, cv2.LINE_AA); put(im, (o, m), x, y, sc, rot=10 * f * 3 * (j - 1))
    if t >= PT[0] - 0.55:                                               # 地図の1点へ急に寄って、白く光る
        i = 0; v = seg(t, PT[0] - 0.55, PT[0]); k = math.exp(float(_kc[2](_kt[-1]))); cx, cy = XY(float(_kc[0](_kt[-1])), float(_kc[1](_kt[-1])))
        px, py = XY(*DIVE[i]); sx, sy = (px - cx) * k + W / 2, (py - cy) * k + H / 2; z = 1 + 13 * v ** 2.6
        im = cv2.warpAffine(im, np.float32([[z, 0, W / 2 - (sx + (W / 2 - sx) * 0) * z + (W / 2 - sx) * (1 - v) * 0], [0, z, H / 2 - sy * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) if False else cv2.warpAffine(im, np.float32([[z, 0, (sx + (W / 2 - sx) * smooth(v)) - sx * z], [0, z, (sy + (H / 2 - sy) * smooth(v)) - sy * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        fl = seg(v, 0.55, 1.0) ** 2; im = cv2.addWeighted(im, 1 - fl, np.full_like(im, 255), fl, 0)
    if t < 0.4: kk = smooth(seg(t, 0, 0.4)); return cv2.addWeighted(PREV, 1 - kk, im, kk, 0)
    return im
SR = S9.SR
KUU = [(cv2.resize(S9.PIM[j][y0:y0 + 800], (2 * SR, 2 * SR), interpolation=cv2.INTER_AREA), S9._dm) for j, y0 in enumerate((400, 110, 300))]   # 2-5 の3分割の絵（湖・月・ネズミ）を丸く切った物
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
