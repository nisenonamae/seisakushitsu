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
from kumi import load, encode, put
from zenza3 import seg, smooth
W, H, FPS = 1920, 1080, 30
N = json.load(open('/tmp/narr_vv/sj12_yukkuri.json'))['all']; LEAD = 0.3
M = {w: LEAD + v for w, v in N['marks'].items()}
T_DV = LEAD + N['dur'] + 0.15; T_END = T_DV + 1.9   # 飛びこむのは語りを言い終えてから（前は「ましょう」の途中で場面が終わって声が切れた・作り手 2026-12-21）                      # 飛びこむ時刻／草むらで3秒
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
    for i in range(0):                                             # 南へ流れる光の点は、やめた（作り手・12月22日「雪みたいなのが降ってるけど別になくていい」）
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
import tori as TR
MURA = cv2.resize(cv2.imread(S11.AI + 'sj12_machi_bg.png'), (W, H), interpolation=cv2.INTER_CUBIC)   # 今の日本の夜の町（人のいない版。人は下で動かして重ねる）
_h = TR.kiru(S11.AI + 'sj12_hito.png', minA=3000); ARUKU, SUMAHO, JITEN = _h[:6], _h[6:10], _h[10:12]            # 歩く6コマ・スマホを見て歩く4コマ・自転車2コマ
_b = TR.kiru(S11.AI + 'sj13_tori2.png'); HANE = _b[:4]; HORD = [0, 1, 2, 3, 2, 1]                              # オオジシギの羽ばたき4コマ（上 → 下 → 上）
YORU = np.array((120, 70, 62), np.float32)
def yoruiro(sp, k=0.5): return (np.clip(sp[0].astype(np.float32) * (1 - k) + YORU * k, 0, 255).astype(np.uint8), sp[1])   # 月明かりの夜の色に寄せる
HANE = [yoruiro(x, 0.42) for x in HANE]; HA = [TR.hashi(x) for x in HANE]
def hito(im, fr, x, y, sc, flip=False):
    ax, ay = TR.atama(fr)
    if flip: fr = (fr[0][:, ::-1], fr[1][:, ::-1]); ax = fr[0].shape[1] - ax
    put(im, fr, x, y, sc, anchor=(ax, ay))
# 空の鳥：一般的な影絵（特定の種にしない・作り手 2026-12-21）。モデルは中くらいのシギ・チドリ類：羽ばたきつづけて、まっすぐ、同じ速さで渡る。
#   1秒に約6回の羽ばたき（1羽ずつ少しずつちがう）、ゆるい斜めの列、列の中の間は体の4〜6倍。高い所なので、見かけはゆっくり（画面を約8秒で横切る速さ）
# 作り手・12月22日「鳥の飛んでる速度がおかしい。現実とおなじ速度にして」→ 前は体の長さの5倍/秒（現実の1割）。シギ・チドリの渡りは秒速15メートルほど＝体（約30センチ）の50倍/秒。
#   その速さだと、近くに大きく描くと一瞬で消えるので、高い所を飛ぶ小さな影にして（体 20〜26px）、3つの群れが時間をずらして次々に横切る形に
_r = np.random.RandomState(5); MURE = []; SOKU = 50.0
for t0, gy, n_, L in ((0.15, 250, 6, 24), (0.95, 130, 9, 20), (1.75, 330, 5, 26), (2.5, 200, 7, 22)):
    for j in range(n_): d = (j + 1) // 2; sgn = 1 if j % 2 else -1; MURE.append((t0, (150 + 30 * (j % 3)) * d * L / 46 + _r.uniform(-9, 9), gy + sgn * 44 * d * L / 46 + _r.uniform(-6, 6), SOKU * L, _r.uniform(0, 1), _r.uniform(0.94, 1.06), L))
def mura(t):
    im = MURA.copy()
    fl = 0.5 + 0.5 * math.sin(t * 9) * math.sin(t * 3.7)                                                        # 2階の窓でテレビの光がちらつく
    w0 = im[742:800, 392:498].astype(np.float32); im[742:800, 392:498] = np.clip(w0 * (0.9 + 0.1 * fl) + np.array((40, 10, -10), np.float32) * fl, 0, 255).astype(np.uint8)
    hito(im, ARUKU[int(t * 6.4) % 6], 150 + 118 * t, 1056, 0.47)                                                 # かばんを持って歩いて帰る人
    hito(im, SUMAHO[int(t * 5.0) % 4], 500 + 84 * t, 1050, 0.47)                                                 # スマホを見ながら歩く人（少し遅い）
    hito(im, JITEN[int(t * 5) % 2], 820 + 300 * t, 1052, 0.42)                                                   # 自転車が追いこしていく
    hito(im, ARUKU[int(t * 6.4 + 3) % 6], 1745 - 62 * t, 1034, 0.27, flip=True)                                  # 店から出てくる人（遠いので小さい）
    for t0, dx, y0, v, ph, hz, L in MURE:
        x = W + 60 + dx - v * (t - t0); p = (t * 6.0 * hz + ph) % 1.0
        y = y0 - 0.06 * v * (t - t0) - 0.035 * L * math.sin(2 * math.pi * (p - 0.3))                               # 打ちおろしで体がわずかに上がる
        if -120 < x < W + 120: TR.kage(im, x, y, L, p, (214, 196, 178), rot=-3)
    return im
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
