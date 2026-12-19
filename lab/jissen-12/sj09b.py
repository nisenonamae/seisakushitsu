# sj09b「この1羽が何をもたらしたか」（作り手・2026-12-16：コウノトリの件が結局なにをもたらしたのかが明記されておらず、当たる場面もない → 足す）
# 言葉と画面
#   こうして、長いあいだの謎に、   → sj09 の終わりの地図のまま。アフリカからドイツへの赤い線を、光が走る
#   初めて、確かな証拠が出ました   → ドイツの点が大きく脈うつ
#   秋に消えた鳥たちは、           → ヨーロッパのあちこちから、小さなツバメたちが飛び立つ（冒頭の「消えたツバメ」）
#   はるか南の土地まで、渡っていたのです → ツバメたちの道すじが、何本も南へのびて、アフリカに届く
#   このコウノトリは、はく製になって → 暗い展示室。台の上に、槍のささったままのコウノトリ。上から光
#   今もドイツの大学に残っています → ゆっくり寄る。ほこりが光の中を舞う
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sj09 as S9, sj08 as S8, modoru as MO, zenza3 as Z3
from kumi import load, encode, put, keyG, comps
from zenza3 import seg, smooth
from sj01_v6 import catmull
W, H, FPS = 1920, 1080, 30
AI = Z3.AI
N = json.load(open('/tmp/narr_vv/sj09b_yukkuri.json'))['all']; LEAD = 0.35
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.45
# ---- 地図（sj09 の終わりの絵の上に重ねる） ----
BASEMAP = S9.frame(S9.T_END)
_tt = S9.T_END; _lon, _lat = float(S9._mc[0](_tt)), float(S9._mc[1](_tt)); _s = math.exp(float(S9._mc[2](_tt))); K = _s / S9.PD
_cx, _cy = S9.XY(_lon, _lat); AX, AY = W / 2 - _cx * K, H / 2 - _cy * K
def P(lon, lat): x, y = S9.XY(lon, lat); return (x * K + AX, y * K + AY)
RPS = S9.RP * K + np.array([AX, AY])
WAYS = [[(-3, 52), (-6, 38), (-8, 24), (-5, 11)], [(2, 48.5), (0, 36), (2, 22), (4, 8)], [(9, 51), (9, 38), (12, 22), (15, 4)], [(17, 52), (18, 38), (20, 20), (22, -2)],
        [(24, 47), (27, 36), (30, 18), (31, -6)], [(12, 45), (14, 33), (17, 16), (19, 1)], [(-8, 42), (-9, 30), (-12, 18), (-10, 9)]]
WP = [catmull([P(*p) for p in w], n=300)[0] for w in WAYS]
T_F0, T_F1 = M['秋に'] - 0.1, M['渡っていた'] + 0.7
def chizu(t):
    im = BASEMAP.copy()
    for i, pts in enumerate(WP):                                       # ツバメたちの道すじ
        g = seg(t, T_F0 + 0.13 * i, T_F1 - 0.5 + 0.08 * i); d = smooth(g) * 0.5 + g * 0.5; n = int(d * (len(pts) - 1))
        if n > 1:
            for j in range(0, n, 9):
                a = pts[j]; S9.SH.dot(im, a[0], a[1], 4, (120, 235, 255))
        if 0 < g < 1 or (g >= 1 and t < T_F1 + 0.2):
            for b in range(3):
                jb = n - b * 22
                if jb < 0: continue
                p = pts[jb]; o, a_, off = Z3.FL[Z3.flap_cell(t, i * 0.3 + b * 0.17)]
                put(im, (o, a_), p[0], p[1] - 6, 0.15 - 0.02 * b, anchor=(Z3.BC[0] / 2 - off[0], Z3.BC[1] / 2 - off[1]), alpha=min((1 - g) * 6, 1) if g < 1 else 0)
    r = seg(t, M['こうして'] + 0.1, M['初めて'] + 0.2)                      # 赤い線を光が走る
    if 0 < r < 1:                                                      # 破線の上を、明るいすじが走る
        j = int(smooth(r) * (len(RPS) - 1)); q = RPS[max(j - 70, 0):j + 1].round().astype(np.int32)
        p = RPS[j]; ov = im.copy(); cv2.circle(ov, (int(p[0]), int(p[1])), 34, (255, 255, 255), -1, cv2.LINE_AA); cv2.addWeighted(ov, 0.55, im, 0.45, 0, im); cv2.circle(im, (int(p[0]), int(p[1])), 13, (255, 255, 255), -1, cv2.LINE_AA)
    dx, dy = P(*S9.DE); S9.SH.hamon(im, dx, dy, seg(t, M['初めて'] + 0.15, M['秋に'] - 0.1)); S9.SH.ten(im, dx, dy, 14)   # ドイツのピンから光のすじ
    z = 1 + 0.035 * smooth(seg(t, 0, T_F1)); return cv2.warpAffine(im, np.array([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z) - 14 * (z - 1) / 0.035]], np.float32), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
# ---- はく製 ----
_o, _a = keyG(load(AI + 'sj09_hakusei.png')); _c = comps(_o, _a, minA=5000)
_c = sorted(_c, key=lambda s: -s[0].shape[0]); TORI, DAI = _c[0], _c[1]
_h = TORI[0].shape[0]; _dk = (TORI[0].astype(int).sum(axis=2) < 330) & (TORI[1] > 0.8); _dk[_h // 4:] = False; _ey, _ex = np.where(_dk); EYE = (_ex.mean(), _ey.mean())
NECK = ((EYE[0] + 0.10 * _h, EYE[1] + 0.126 * _h), (-0.2, -1)); _fx = np.where(TORI[1][-8:].max(axis=0) > 0.3)[0]; FEET = (float(_fx.mean()), _h - 3.0)
KF = _h / 255.0                                                          # 小さい鳥の絵に対する大きさ
T_H0 = M['このコウノトリは'] - 0.3
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
CONE = np.clip(1 - np.abs(_xx - W / 2) / (150 + (_yy + 60) * 0.42), 0, 1) ** 0.8; CONE = cv2.GaussianBlur(CONE, (0, 0), 14)[..., None]
rng = np.random.RandomState(8); DUST = [(rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(1.5, 3.2), rng.uniform(0, 6.28), rng.uniform(0.01, 0.03)) for _ in range(46)]
# 実物の写真をそのまま使う（作り手・2026-12-19「やっぱり剥製の画像そのまま使いたい。権利が大丈夫なら」）
#   Wikimedia Commons「Rostocker Pfeilstorch.jpg」／作者：Zoologische Sammlung der Universität Rostock／CC BY-SA 3.0 → **概要欄にクレジットが必須**
PHO = load(AI + 'sj09_hakusei_photo.png'); _ph, _pw = PHO.shape[:2]
_bgk = cv2.GaussianBlur(cv2.resize(cv2.resize(PHO, (96, 54)), (W, H)), (0, 0), 30); BGP = cv2.addWeighted(_bgk, 0.35, np.full_like(_bgk, (58, 27, 50)), 0.65, 0)
# 2版（作り手・2026-12-19「拡大せずに画面はそのまま。左右のもやもやの空白は、画像の端と同じ色で画面をいっぱいに」）
def _hk():
    k = H / _ph; ph = cv2.resize(PHO, (int(_pw * k), H), interpolation=cv2.INTER_AREA); w = ph.shape[1]; x0 = (W - w) // 2; fr = np.zeros((H, W, 3), np.uint8)
    L = cv2.GaussianBlur(ph[:, 2:14].mean(axis=1).astype(np.float32)[:, None, :], (1, 0), sigmaX=0.1, sigmaY=40); R = cv2.GaussianBlur(ph[:, -14:-2].mean(axis=1).astype(np.float32)[:, None, :], (1, 0), sigmaX=0.1, sigmaY=40)
    fr[:, :x0] = L; fr[:, x0 + w:] = R; fr[:, x0:x0 + w] = ph
    for xe, col in ((x0, L), (x0 + w, R)):                             # つなぎ目を少しなじませる
        a_, b_ = max(xe - 24, 0), min(xe + 24, W); fr[:, a_:b_] = cv2.GaussianBlur(fr[:, a_:b_], (0, 0), 7)
    fr[:, x0 + 20:x0 + w - 20] = ph[:, 20:w - 20]; return fr
HKF = _hk()
def hakusei(t): return HKF
def frame(t):
    if t < T_H0: return chizu(t)
    if t < T_H0 + 0.45: k = smooth(seg(t, T_H0, T_H0 + 0.45)); return cv2.addWeighted(chizu(t), 1 - k, hakusei(t), k, 0)
    return hakusei(t)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj09b_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (255, 255, 255), 3); cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (60, 30, 60), 2)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else: encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
