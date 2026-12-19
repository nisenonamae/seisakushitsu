# sj13「オオジシギ・牧草地の鳥」（本編の1つめ。2版）
# 作り手（2026-12-19）「4-1 は動きが少なすぎる。もっと具体的にどういう所かをまず知りたい」→ 生息地を調べて作り直した（環境省レッドデータブック 2026・日本野鳥の会の資料）
# 言葉と画面
#   出発は北海道にします。どこまでも続く牧草地   → 春の牧草地（柵・電柱・遠い丘・広い空）。電柱のてっぺんに鳥。画面は動かさない
#   春、電柱のてっぺんに物差しくらいの長さの鳥が → 電柱のてっぺんに切り替え（寄りの絵）。鳥の上に物差し
#   この鳥は空高く舞い上がると                   → 引きの絵に戻る。羽ばたいて左上の空へ
#   おばねを広げて一気に急降下し、風を切る大きな音 → 尾羽を扇に広げて左下へ急降下。尾の後ろに音の弧
#   ところが夏の終わりになると草の中にもぐって…   → 夕方の草むら（鳥は見えない）
#   重さは200グラムほど。缶コーヒー1本と          → 右へ動くと草の中に鳥。横に缶（同じ縮尺・文字なし）
# 要確認：全長 約30センチ・缶の高さ 約10センチ（縮尺の目安）。急降下の向き・高さは絵としての形
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sj12 as S12, sj11 as S11
from kumi import encode, put
from zenza3 import seg, smooth
from sj01_v6 import catmull
W, H, FPS = 1920, 1080, 30
N = json.load(open('/tmp/narr_vv/sj13_yukkuri.json'))['all']; LEAD = 0.3
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.4
BK = cv2.resize(cv2.imread(S11.AI + 'sj13_bokujou.png'), (W, H), interpolation=cv2.INTER_CUBIC)
_s = cv2.imread(S11.AI + 'sj13_tori.png'); _g = ((_s[..., 1] > 150) & (_s[..., 2] < 110) & (_s[..., 0] < 150)).astype(np.uint8)
_a = cv2.erode(1 - _g, np.ones((3, 3), np.uint8)); _n, _l, _st, _c = cv2.connectedComponentsWithStats(cv2.dilate(_a, np.ones((15, 15), np.uint8)))
_bx = sorted([tuple(int(v) for v in _st[i][:4]) for i in range(1, _n) if _st[i][4] > 8000], key=lambda r: r[0])
SP = [(_s[y:y + h, x:x + w].copy(), cv2.GaussianBlur(_a[y:y + h, x:x + w].astype(np.float32), (0, 0), 0.8)) for x, y, w, h in _bx]   # 0 止まる・1 つばさ上・2 つばさ下・3 急降下
assert len(SP) == 4, len(SP)
SC = 190.0 / SP[0][0].shape[1]; POLE = (1442.0, 441.0)
T_CUT, T_BACK = M['電柱の'] - 0.15, M['この鳥は'] - 0.1
T_UP, T_DV, T_PULL, T_OUT = M['舞い上がる'] - 0.45, M['急降下'] - 0.25, M['鳴らします'] - 0.1, M['ところが'] - 0.2
T_FIND, T_CAN = M['重さは'] - 0.3, M['缶コーヒー'] - 0.1
UPP = catmull([(POLE[0], POLE[1] - 70), (1330, 330), (1140, 230), (930, 150), (760, 120)], n=200)[0]
DVP = catmull([(760, 120), (640, 190), (520, 400), (400, 640), (300, 760)], n=200)[0]
OUTP = catmull([(300, 760), (200, 790), (40, 730), (-200, 620)], n=200)[0]
def at(P, g):
    i = min(max(int(g * (len(P) - 1)), 0), len(P) - 1); a, b = P[max(i - 6, 0)], P[min(i + 6, len(P) - 1)]
    return P[i], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
nrm = lambda d: (d + 180) % 360 - 180
def bokujou(t):
    cut = T_CUT <= t < T_BACK; z, cx, cy = (2.3, POLE[0] - 40, POLE[1] - 40) if cut else (1.0, W / 2, H / 2)
    P = lambda x, y: ((x - cx) * z + W / 2, (y - cy) * z + H / 2)
    im = BK.copy() if z == 1 else cv2.warpAffine(BK, np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if t < T_UP:                                                    # 電柱のてっぺんに止まっている
        x, y = P(*POLE); s0 = SP[0]; put(im, s0, x, y, SC * z, anchor=(s0[0].shape[1] * 0.55, s0[0].shape[0]))
        a = smooth(seg(t, M['物差し'] - 0.15, M['物差し'] + 0.25)) if cut else 0
        if a > 0:                                                  # 物差し（30センチ＝鳥の長さ）
            x0, y0 = P(POLE[0] - 0.55 * 190, POLE[1] - 190); x1 = x0 + 190 * z; y0 = y0 - 40 * (1 - a); lay = im.copy(); hh = int(20 * z)
            cv2.rectangle(lay, (int(x0), int(y0)), (int(x1), int(y0) + hh), (206, 232, 246), -1, cv2.LINE_AA)
            for i in range(31):
                xx = int(x0 + 6 + (x1 - x0 - 12) * i / 30); cv2.line(lay, (xx, int(y0) + hh), (xx, int(y0) + hh - int(hh * (0.62 if i % 10 == 0 else 0.45 if i % 5 == 0 else 0.28))), (60, 70, 110), 2, cv2.LINE_AA)
            im = cv2.addWeighted(im, 1 - a, lay, a, 0)
        return im
    fl = SP[1 + int(t * 14) % 2]                                    # 羽ばたき（1秒に7回）
    if t < T_DV: (p, th) = at(UPP, smooth(seg(t, T_UP, T_DV))); put(im, fl, p[0], p[1], SC * 1.05, rot=max(-45, min(45, nrm(th - 180))))
    elif t < T_PULL:
        g = seg(t, T_DV, T_PULL) ** 1.25; (p, th) = at(DVP, g)
        for j in range(1, 5):                                      # 尾の後ろの音の弧
            q, th2 = at(DVP, g - 0.045 * j - 0.03); 
            if g - 0.05 * j <= 0.04: continue
            lay = im.copy(); cv2.ellipse(lay, (int(q[0]), int(q[1])), (int(34 + 16 * j), int(34 + 16 * j)), th2, 135, 225, (150, 96, 110), 7, cv2.LINE_AA); im = cv2.addWeighted(im, 1 - 0.85 / j, lay, 0.85 / j, 0)
        put(im, SP[3], p[0], p[1], SC * 1.05, rot=nrm(th - 135))
    else: (p, th) = at(OUTP, seg(t, T_PULL, T_OUT + 0.5)); put(im, fl, p[0], p[1], SC * 1.05, rot=max(-45, min(45, nrm(th - 180))))
    return im
def kusa(t):
    g = smooth(seg(t, T_FIND, T_FIND + 0.9)); z = S12.KZ0 + (1.3 - S12.KZ0) * g; cx = S12.KC0[0] + (1130 - S12.KC0[0]) * g; cy = S12.KC0[1] + (650 - S12.KC0[1]) * g
    c = seg(t, T_CAN, T_CAN + 0.3)
    if c <= 0: return S12.kusa_view(z, cx, cy)
    im = S12.KUSA.copy(); p = c + 0.2 * math.sin(c * math.pi); hh = int(285 * p); ww = 146; x0, yb = 560, 912; lay = im.copy()
    cv2.rectangle(lay, (x0, yb - hh), (x0 + ww, yb), (50, 74, 124), -1, cv2.LINE_AA); cv2.rectangle(lay, (x0 + int(ww * 0.62), yb - hh), (x0 + ww, yb), (40, 58, 100), -1)
    cv2.rectangle(lay, (x0, yb - int(hh * 0.62)), (x0 + ww, yb - int(hh * 0.36)), (190, 222, 240), -1); cv2.rectangle(lay, (x0 + int(ww * 0.62), yb - int(hh * 0.62)), (x0 + ww, yb - int(hh * 0.36)), (160, 196, 220), -1)
    cv2.rectangle(lay, (x0 - 3, yb - hh - 10), (x0 + ww + 3, yb - hh + 8), (200, 204, 210), -1, cv2.LINE_AA); cv2.rectangle(lay, (x0 - 3, yb - 12), (x0 + ww + 3, yb + 4), (170, 176, 184), -1, cv2.LINE_AA)
    return S12.kusa_view(z, cx, cy, cv2.addWeighted(im, 1 - min(c * 2, 1), lay, min(c * 2, 1), 0))
# ---- はじめに牧草地の風景（作り手・2026-12-19「アニメとは言っても手抜き感がある。凝ってるという感じがない。まずは牧草地の風景を見せる感じで」）----
#   奥（丘・防風林・牛舎とサイロ・道・雪の山）／雲／手前の草と花、の3層。ゆっくり横へ動いて、層ごとに動く量を変える（奥行き）。手前の草は風でゆれる
FK = cv2.resize(cv2.imread(S11.AI + 'sj13_fukei.png'), (int(W * 1.14), int(H * 1.14)), interpolation=cv2.INTER_CUBIC)
_t = cv2.imread(S11.AI + 'sj13_temae.png').astype(np.float32); _al = np.clip(1 - (np.minimum(_t[..., 0], _t[..., 2]) - _t[..., 1]) / 120.0, 0, 1)
_col = np.clip((_t - (1 - _al[..., None]) * np.array((255, 0, 255), np.float32)) / np.maximum(_al[..., None], 0.25), 0, 255)
_sc = W * 1.3 / _t.shape[1]; TE = cv2.resize(_col, None, fx=_sc, fy=_sc, interpolation=cv2.INTER_CUBIC); TA = cv2.GaussianBlur(cv2.resize(_al, None, fx=_sc, fy=_sc, interpolation=cv2.INTER_CUBIC), (0, 0), 0.8)
def kumo(im, x, y, s):
    lay = im.copy(); base = tuple(int(v) for v in im[int(y + 75 * s), int(min(max(x, 0), W - 1))])
    for dx, dy, r in ((0, 0, 46), (58, -18, 60), (126, -6, 50), (182, 8, 36), (-52, 10, 32)): cv2.circle(lay, (int(x + dx * s), int(y + dy * s)), int(r * s), (246, 250, 255), -1, cv2.LINE_AA)
    cv2.rectangle(lay, (int(x - 90 * s), int(y + 16 * s)), (int(x + 224 * s), int(y + 62 * s)), base, -1)
    return cv2.addWeighted(im, 0.08, lay, 0.92, 0)
T_POLE = M['春'] - 0.25
def fukei(t):
    g = t / max(T_POLE, 1); px = -70 + 140 * g                                                   # ゆっくり右へ
    x0 = int((FK.shape[1] - W) / 2 + px * 0.5); y0 = int((FK.shape[0] - H) * 0.55); im = FK[y0:y0 + H, x0:x0 + W].copy()
    for cx, cy, s, v in ((300, 150, 1.0, 16), (1050, 95, 0.7, 11), (1650, 210, 1.25, 20)): im = kumo(im, cx - v * t - px * 0.25, cy, s)
    th, tw = TE.shape[:2]; sx = int((tw - W) / 2 + px * 1.5); yy = H - th + 70
    sh = 9 * math.sin(t * 1.7)                                                                    # 手前の草が風でゆれる（上ほど大きく）
    Msh = np.float32([[1, -sh / th, sh - sx], [0, 1, 0]]); col = cv2.warpAffine(TE, Msh, (W, th), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); al = cv2.warpAffine(TA, Msh, (W, th), flags=cv2.INTER_LINEAR, borderValue=0)[..., None]
    y1 = min(yy + th, H); reg = im[yy:y1].astype(np.float32); im[yy:y1] = (reg * (1 - al[:y1 - yy]) + col[:y1 - yy] * al[:y1 - yy]).astype(np.uint8)
    return im
def frame(t):
    if t < T_POLE + 0.3:
        fr = fukei(t)
        if t < 0.35: k = seg(t, 0, 0.35); fr = cv2.addWeighted(np.full((H, W, 3), 255, np.uint8), 1 - k, fr, k, 0)   # 飛びこんだ白い光が引くと、牧草地
        if t >= T_POLE: k = smooth(seg(t, T_POLE, T_POLE + 0.3)); fr = cv2.addWeighted(fr, 1 - k, bokujou(t), k, 0)
        return fr
    if t < T_OUT: return bokujou(t)
    k = smooth(seg(t, T_OUT, T_OUT + 0.5))
    return kusa(t) if k >= 1 else cv2.addWeighted(bokujou(t), 1 - k, kusa(t), k, 0)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj13_v.mp4'
    encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
