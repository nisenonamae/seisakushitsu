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
N = json.load(open('/tmp/narr_vv/sj12_yukkuri.json'))['all']; LEAD = 0.5
M = {w: LEAD + v for w, v in N['marks'].items()}
T_DV = M['ついて'] + 0.55; T_END = T_DV + 3.0                      # 飛びこむ時刻／草むらで3秒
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
def kusa(u):
    z = 1.42 - 0.3 * smooth(seg(u, 0, 2.4)); cx, cy = 1190 - 170 * smooth(seg(u, 0, 2.4)), 660 - 90 * smooth(seg(u, 0, 2.4))
    cx = min(max(cx, W / 2 / z), W - W / 2 / z); cy = min(max(cy, H / 2 / z), H - H / 2 / z)
    im = cv2.warpAffine(KUSA, np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    fl = 1 - seg(u, 0, 0.35)
    if fl > 0: im = cv2.addWeighted(im, 1 - fl, np.full_like(im, 255), fl, 0)
    return im
T_IN = 0.45
def frame(t):
    if t >= T_DV: return kusa(t - T_DV)
    if t < T_IN:                                                   # 前の世界（夕焼けの巣）から、ぐっと寄って白く抜ける
        v = seg(t, 0, T_IN); z = 1 + 2.2 * v ** 2.4
        fr = cv2.warpAffine(PREV, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        return cv2.addWeighted(fr, 1 - v ** 2, np.full_like(fr, 255), v ** 2, 0)
    im = yoru(t); fl = 1 - seg(t, T_IN, T_IN + 0.35)
    if fl > 0: im = cv2.addWeighted(im, 1 - fl, np.full_like(im, 255), fl, 0)
    return im
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj12_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else: encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
