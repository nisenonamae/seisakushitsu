# sj12「頭の上・1羽について行く」（序の終わり → 本編の1羽め・オオジシギへ）
# 作り手（2026-12-19）「『地球を一周してみます』って宣言するのはちょっとしゃばい」→ 宣言しない。「ついて行ってみましょう」で、そのまま草むらへ飛びこむ
# 言葉と画面
#   今夜も、あなたの頭の上を、そういう鳥たちが通っていきます → 3つめの世界から白く抜けて、夜の日本の上空。小さな光の点（鳥）が南へ流れていく
#   そのうちの1羽に                                         → 北海道の上の1つの点が明るくなる。カメラがそちらへ
#   ついて行ってみましょう                                   → その点へ飛びこむ → 白 → 夕方の草むらのオオジシギ（本編の入口）
# レーダーの画面は使わない（説明くさくなるので。餌箱の手本の「外から中へ寄る・飛びこむ」に合わせた）
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sj11 as S11, sj08 as S8
from kumi import load, encode
from zenza3 import seg, smooth
W, H, FPS = 1920, 1080, 30
N = json.load(open('/tmp/narr_vv/sj12_yukkuri.json'))['all']; LEAD = 0.3
M = {w: LEAD + v for w, v in N['marks'].items()}
T_DV = M['ついて'] + 0.55; T_END = T_DV + 1.9                      # 飛びこむ時刻／草むらで3秒
L0, L1, B0, B1, PD = 100.0, 180.0, 12.0, 64.0, 30.0; KX = S8.KX
def XY(lon, lat): return ((lon - L0) * PD * KX, (B1 - lat) * PD)
ART = S8.CE_.make(L0, L1, B0, B1, PD)
NIGHT = np.clip(ART.astype(np.float32) * 0.30 + np.array((88, 32, 28), np.float32) * 0.70, 0, 255).astype(np.uint8)   # sj11 の「夜」と同じ色
KUSA = cv2.resize(load(S11.AI + 'sj12_kusa.png')[..., :3], (W, H), interpolation=cv2.INTER_CUBIC)
PREV = S11.frame(S11.T_END - 0.04)
rng = np.random.RandomState(7)
NB = 90; BL = rng.uniform(112, 172, NB); BB = rng.uniform(20, 66, NB); BV = rng.uniform(1.0, 1.9, NB); BA = rng.uniform(-0.55, 0.15, NB); BR = rng.uniform(2.6, 4.6, NB)
HERO = (143.4, 43.6)                                              # 北海道の東（要確認：追跡された鳥の出発地はおおよそ）
def cam(t):
    g = smooth(seg(t, 0.2, T_DV)); h = smooth(seg(t, M['そのうちの'] - 0.2, T_DV))
    lon, lat = 139 + (HERO[0] - 139) * h, 36.5 + (HERO[1] - 36.5) * h; k = 1.12 + 0.2 * g + 0.5 * h
    return lon, lat, k
def yoru(t):
    lon, lat, k = cam(t); cx, cy = XY(lon, lat); v = seg(t, T_DV - 0.6, T_DV); z = k * (1 + 13 * v ** 2.6)
    A = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])
    im = cv2.warpAffine(NIGHT, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    lay = np.zeros((H, W, 3), np.uint8)
    for i in range(NB):                                            # 南へ流れる光の点（度/秒。緯度は上から下へ回る）
        b = 66 - ((66 - BB[i]) + BV[i] * 0.9 * t) % 50; l = BL[i] + BA[i] * BV[i] * 0.9 * t
        x, y = XY(l, b); x, y = x * z + A[0, 2], y * z + A[1, 2]
        if -20 < x < W + 20 and -20 < y < H + 20: cv2.circle(lay, (int(x), int(y)), int(round(BR[i] * (z / 1.2) ** 0.4)), (200, 236, 255), -1, cv2.LINE_AA)
    hx, hy = XY(HERO[0] + 0.05 * math.sin(t), HERO[1] - 0.12 * t * 0); hx, hy = hx * z + A[0, 2], hy * z + A[1, 2]
    hh = smooth(seg(t, M['そのうちの'] - 0.1, M['そのうちの'] + 0.5)); r = 4 + 7 * hh + 1.2 * hh * math.sin(t * 7)
    cv2.circle(lay, (int(hx), int(hy)), int(round(r * (z / 1.2) ** 0.5)), (225, 246, 255), -1, cv2.LINE_AA)
    if hh > 0:                                                     # ほかの点は少し沈む
        m = np.zeros((H, W), np.uint8); cv2.circle(m, (int(hx), int(hy)), int(40 * (z / 1.2)), 255, -1); keep = cv2.merge([m, m, m]) > 0
        lay = np.where(keep, lay, (lay * (1 - 0.45 * hh)).astype(np.uint8))
    gl = cv2.resize(cv2.GaussianBlur(cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 5), (W, H))
    im = cv2.add(cv2.add(im, cv2.addWeighted(gl, 1.3, gl, 0, 0)), lay)
    fl = seg(v, 0.55, 1.0) ** 2
    if fl > 0: im = cv2.addWeighted(im, 1 - fl, np.full_like(im, 255), fl, 0)
    return im
KZ0, KC0 = 2.5, (384.0, 640.0)                                    # 草むらに降りた所（鳥はまだ画面の外。次の sj13 がここから始まる）
def kusa_view(z, cx, cy, img=None):
    cx = min(max(cx, W / 2 / z), W - W / 2 / z); cy = min(max(cy, H / 2 / z), H - H / 2 / z)
    return cv2.warpAffine(KUSA if img is None else img, np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def kusa(u):
    im = kusa_view(KZ0 + 0.7 * (1 - smooth(seg(u, 0, 1.7))), *KC0)
    fl = 1 - seg(u, 0, 0.35)
    if fl > 0: im = cv2.addWeighted(im, 1 - fl, np.full_like(im, 255), fl, 0)
    return im
# ---- 夜の村の空（作り手・2026-12-19「あなたたちの頭の上にも今こうして渡り鳥が…を戻して、その場面を洗練させて。前の旅への流入は良かった」）----
#   鳥の一覧 → 夜の村と月（sj04 の夜の絵）。高い空を、月明かりの鳥の群れが右から左へ渡っていく（月の前を横切る）→ 夜の日本の上空 → 北海道の1点 → 飛びこむ → 白
MURA = cv2.resize(cv2.imread(S11.AI + 'sj12_machi.png'), (W, H), interpolation=cv2.INTER_CUBIC)   # 今の日本の夜の町（構図は ChatGPT。歩いて帰る人・スマホ・自転車・窓・店の前。空が広い）
_s = cv2.imread(S11.AI + 'sj13_tori.png'); _g = ((_s[..., 1] > 150) & (_s[..., 2] < 110) & (_s[..., 0] < 150)).astype(np.uint8); _a = cv2.erode(1 - _g, np.ones((3, 3), np.uint8))
_n, _l, _st, _c = cv2.connectedComponentsWithStats(cv2.dilate(_a, np.ones((15, 15), np.uint8))); _bx = sorted([tuple(int(v) for v in _st[i][:4]) for i in range(1, _n) if _st[i][4] > 8000], key=lambda r: r[0])
KAGE = [cv2.resize(_a[y:y + h, x:x + w].astype(np.float32), None, fx=0.15, fy=0.15, interpolation=cv2.INTER_AREA) for x, y, w, h in _bx[1:3]]   # 羽ばたきの2コマ（影の形だけ使う）
_r = np.random.RandomState(3); MURE = []
for gx, gy, n_, v in ((2050, 150, 7, 330), (2500, 330, 5, 290), (2950, 90, 9, 360), (3500, 260, 6, 310), (2250, 470, 4, 270)):   # くの字の群れ
    for j in range(n_): d = (j + 1) // 2; sgn = 1 if j % 2 else -1; MURE.append((gx + 62 * d, gy + sgn * 30 * d + _r.uniform(-6, 6), v, _r.uniform(0, 1)))
def mura(t):
    im = MURA.astype(np.float32); col = np.array((236, 226, 214), np.float32)
    for x0, y0, v, ph in MURE:
        x = x0 - v * (t + 2.2); y = y0 - 0.03 * v * (t + 2.2) + 5 * math.sin(t * 2 + ph * 6)
        if not (-80 < x < W + 20): continue
        k = KAGE[int((t * 7 + ph) * 2) % 2]; h, w = k.shape; xa, ya = int(x), int(y)
        if xa < 0 or ya < 0 or xa + w > W or ya + h > H: continue
        m = k[..., None] * 0.9; im[ya:ya + h, xa:xa + w] = im[ya:ya + h, xa:xa + w] * (1 - m) + col * m
    return im.astype(np.uint8)
T_IN = 0.5; T_MAP = M['そのうちの'] - 0.4; T_END = T_DV + 0.15
def frame(t):
    if t >= T_DV: return np.full((H, W, 3), 255, np.uint8)
    if t < T_IN: k = smooth(seg(t, 0, T_IN)); return cv2.addWeighted(PREV, 1 - k, mura(t), k, 0)   # 鳥の一覧から、夜の村の空へ
    if t < T_MAP: return mura(t)
    k = smooth(seg(t, T_MAP, T_MAP + 0.5))                                                          # 町から空へ上がる（町が下へ流れて、夜の日本の上空に変わる）
    if k >= 1: return yoru(t)
    m = cv2.warpAffine(mura(t), np.float32([[1, 0, 0], [0, 1, 620 * k]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(m, 1 - k, yoru(t), k, 0)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj12_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else: encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
