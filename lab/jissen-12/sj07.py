# sj07「首に刺さった槍」
# 言葉と画面
#   ところが、様子がおかしい         → 野原に立つコウノトリへ、カメラがぐっと寄っていく（sj06 の続き）
#   首から、棒のような物が突き出して → 上半身の大写し。長い首を、棒が斜めに横切っている（左下から右上へ、画面の対角線）。鳥はまばたきする
#   棒の正体は、長さ75センチほどの槍で → カメラが棒をたどって右上へ。先に、鉄の穂先とひもの巻きが見えてくる
#   首を縦に貫いたまま、鳥は生きて飛んでいました → 空。槍を付けたまま、ゆったり羽ばたいて飛んでいく（雲と大地が流れる）
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import modoru as MO
import zenza3 as Z3
from kumi import load, encode, put, keyG
from zenza3 import seg, smooth
from scipy.interpolate import PchipInterpolator as _P
W, H, FPS = 1920, 1080, 30
AI = Z3.AI
N = json.load(open('/tmp/narr_vv/sj07_yukkuri.json'))['all']; LEAD = 0.35
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.3
TB = M['首から'] - 0.15; TD = M['首を縦に'] - 0.2; XF = 0.3

# ---- a：野原で寄る（sj06 の終わりのカメラから続ける） ----
_e = MO.T_END; _z0 = float(MO._f[2](_e)); _c0 = (float(MO._f[0](_e)), float(MO._f[1](_e)))
NK = (MO.LP[0] + (85 - 135.5) * MO.SC1, MO.LP[1] + (70 - 253) * MO.SC1)      # 立っている鳥の首のあたり
def yoru(t):
    k = smooth(seg(t, 0.0, TB + XF)); z = math.exp(math.log(_z0) * (1 - k) + math.log(3.6) * k)
    cx = _c0[0] + (NK[0] + 40 - _c0[0]) * k; cy = _c0[1] + (NK[1] + 10 - _c0[1]) * k
    cx = min(max(cx, W / 2 / z), 1672 - W / 2 / z); cy = min(max(cy, H / 2 / z), 941 - H / 2 / z)
    Mo = np.array([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]], np.float32)
    fr = cv2.warpAffine(MO.HARU, Mo, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    MO.stork(fr, _e + t, lambda x, y: (Mo[0, 0] * x + Mo[0, 2], Mo[1, 1] * y + Mo[1, 2]), z); return fr

# ---- b・c：大写し ----
_yo, _ya = keyG(load(AI + 'sj07_kou_yori.png')); YORI = [(_yo[:, :768].copy(), _ya[:, :768].copy()), (_yo[:, 768:].copy(), _ya[:, 768:].copy())]
BGB = cv2.GaussianBlur(cv2.resize(MO.HARU[250:720, 500:1336], (1672, 941), interpolation=cv2.INTER_LINEAR), (0, 0), 14)   # 奥の野原（ぼかす）
NECK = (392.0, 500.0); FK = 6.4                                         # 首のまん中（大写しの絵の座標）・小さい鳥の絵に対する大きさ
_td = (0.906, -0.423); TIP = (NECK[0] + _td[0] * 215 * FK * 0.45, NECK[1] + _td[1] * 215 * FK * 0.45)
CC = [(TB - 0.5, 330, 440, 1.08), (M['棒の正体'] - 0.1, 350, 420, 1.16), (M['槍で'] + 0.05, TIP[0] - 150, TIP[1] + 70, 1.95), (TD + 0.5, TIP[0] - 120, TIP[1] + 60, 2.05)]
_ct = [k[0] for k in CC]; _c = [_P(_ct, [k[i] for k in CC]) for i in (1, 2)]; _cz = _P(_ct, [math.log(k[3]) for k in CC])
BLINK = [M['棒のような'] + 0.3, M['長さ'] - 0.2]
# 作り手・12月22日「瞬きをしたときに身体が動くのが不自然」→ 目を閉じた絵（別に描いた1枚）へ丸ごと入れかえていたので、体の線が少しずれていた。開いた絵のまま、目の所だけ描きかえる
EYE = (350, 278); _ec = tuple(int(v) for v in YORI[0][0][300, 350]); _ed = tuple(int(v) for v in YORI[0][0][278, 350])
def _me(k):                                                               # k：0＝開いている 〜 1＝閉じている
    o = YORI[0][0].copy(); cv2.circle(o, EYE, 15, _ec, -1, cv2.LINE_AA); h = max(int(round(11 * (1 - k))), 2)
    cv2.ellipse(o, EYE, (12 + int(8 * k), h), 0, 0, 360, _ed, -1, cv2.LINE_AA); return (o, YORI[0][1])
ME = [_me(0.55), _me(1.0)]
def oo(t):
    tt = min(max(t, _ct[0]), _ct[-1]); z = math.exp(float(_cz(tt))); cx, cy = float(_c[0](tt)), float(_c[1](tt))
    S = lambda x, y: ((x - cx) * z + W / 2, (y - cy) * z + H / 2)
    bz = 1.25 * z ** 0.35; bx, by = 836 + (cx - 330) * 0.12, 500 + (cy - 440) * 0.12
    fr = cv2.warpAffine(BGB, np.array([[bz, 0, W / 2 - bx * bz], [0, bz, H / 2 - by * bz]], np.float32), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    bob = 5 * math.sin(t * 1.7); db = min([t - b for b in BLINK if 0 <= t - b < 0.2] or [9]); sp = YORI[0] if db > 0.19 else (ME[1] if 0.04 <= db < 0.13 else ME[0])   # 閉じかけ → 閉じる → 開きかけ
    px, py = S(NECK[0], NECK[1] + bob)
    put(fr, MO.YARI, px, py, MO.YK * FK * z, anchor=MO.YPIV, rot=math.degrees(math.atan2(_td[1], _td[0])) - 180 + 0.5 * math.sin(t * 1.7 + 1))
    x0, y0 = S(0, bob); put(fr, sp, x0, y0, z, anchor=(0, 0)); return fr

# ---- d：飛んでいる ----
SORA = load(AI + 'sj07_sora.png'); SZ = 1.62; BS = 2.1
def tobu(t):
    u = t - TD; ox = -(1672 * SZ - W) + 215 * u + 40; oy = -(941 * SZ - H) * 0.55 - 8 * u
    fr = cv2.warpAffine(SORA, np.array([[SZ, 0, min(ox, 0)], [0, SZ, oy]], np.float32), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    # 作り手・12月22日「ずっと羽ばたいてる。飛んでるときってこんなに羽ばたくわけじゃないと思う。きちんと確かめて」→ コウノトリは上昇気流に乗って輪をかき、つばさを広げたまますべって進む鳥（羽ばたきつづけるのは苦手）。
    #   ゆっくり2回だけ打って（1回 0.6秒ほど）、あとはつばさを水平に広げたまますべる。すべるあいだは少しずつ下がる
    fl = u / 0.6
    if fl < 2: c = int(fl * 12 + 3) % 12; dy = -14 * BS * math.sin(2 * math.pi * (c - 1) / 12) * (1 - 0.4 * (fl > 1))
    else: c = 3; dy = 0
    x = 1130 - 70 * u; y = 520 + 10 * math.sin(u * 0.9) + dy + 16 * max(u - 1.2, 0)
    MO.bird(fr, MO.FLP[c], MO.FA[c], x, y, BS, MO.FNECK[c], rot=-3 + 2 * math.sin(u * 0.9 + 1)); return fr
def frame(t):
    if t < TB: return yoru(t)
    if t < TB + XF: k = smooth(seg(t, TB, TB + XF)); return cv2.addWeighted(yoru(t), 1 - k, oo(t), k, 0)
    if t < TD: return oo(t)
    if t < TD + 0.25: k = smooth(seg(t, TD, TD + 0.25)); return cv2.addWeighted(oo(t), 1 - k, tobu(t), k, 0)
    return tobu(t)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj07_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (255, 255, 255), 2); cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (60, 30, 60), 1)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else: encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
