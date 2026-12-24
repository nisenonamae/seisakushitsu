# sj03「湖の底で眠るツバメ」1版（作り手・2026-12-16）
#   「最初は A からの B が一番いい。それに加えて魚が泳いでるようなアニメーションも欲しい（C みたいな）。A・B・C を全部組み合わせる」
#   「ちょっと心配なのが、これが『昔の人はこう思ってたんだよ』というのがちゃんと伝わるかどうか」
#   → 空想だと分かる手がかりを3つ：①sj02 は考えこむ村人の顔に丸く閉じて終わり、同じ丸がここで開く（頭の中へ入る）
#     ②空想の場面のあいだ、画面のまわりを古い紙の色でぼかす（現実の場面には付けない。sj03〜sj05 で共通にする）③語りが「〜という説」
# 言葉と画面
#   （語りの前）       → 丸が開くと、凍った湖の上（空・氷・小舟）。すぐカメラが水の中へ下りはじめる
#   湖の底に           → 水の中を下りていく（魚とすれちがう）
#   潜って             → 底に着く。ツバメが3羽、丸くなって眠っている
#   春まで〜眠っている → まん中の1羽へ寄り、底から見上げる絵（B）へ
#   という説           → 魚が1匹寄ってきて、不思議そうに見ている。ツバメの寝息の泡
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from kumi import load, cells, put, encode
W, H, FPS = 1920, 1080, 30
AI = '/home/claude/notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/ai/'
DARK = (34, 22, 28)
SPD = os.environ.get('SS_VSPEED', 'yukkuri')
N = json.load(open(f'/tmp/narr_vv/sj03_{SPD}.json'))['all']
LEAD = float(os.environ.get('SS_LEAD3', '0.75'))
M = {w: LEAD + v for w, v in N['marks'].items()}
T_END = LEAD + N['dur'] + 0.75

def clamp01(x): return min(max(x, 0.0), 1.0)
def seg(t, a, b): return clamp01((t - a) / (b - a))
def smooth(u): return u * u * u * (u * (6 * u - 15) + 10)
def sepia(fr, k):
    m = np.float32([[0.131, 0.534, 0.272], [0.168, 0.686, 0.349], [0.189, 0.769, 0.393]])
    return cv2.addWeighted(fr, 1 - 0.28 * k, cv2.transform(fr, m), 0.28 * k, 0)

# 空想の場面のわく：まわりを古い紙の色でぼかす（sj03〜sj05 で共通に使う）
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.sqrt(((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2)
KUUSOU_A = (np.clip((_r - 0.78) / 0.55, 0, 1) ** 1.6 * 0.7)[..., None]
KUUSOU_C = np.array((176, 205, 226), np.float32)                     # 古い紙の色（BGR）
def kuusou(fr, k=1.0):
    fr = sepia(fr, k)
    if fr.shape[:2] != (H, W): return fr
    a = KUUSOU_A * k
    return (fr * (1 - a) + KUUSOU_C * a).astype(np.uint8)

# ---- A：縦に長い断面（1024×1536 → 幅 1920 に広げて 1920×2880） ----
_a = load(AI + 'sj03_A_tate.png'); SA = W / _a.shape[1]
TALL = cv2.resize(_a, (W, int(round(_a.shape[0] * SA))), interpolation=cv2.INTER_CUBIC); TH = TALL.shape[0]
SWA = (1005, 2535); SWA_W = 600                                      # まん中のツバメのまん中と幅（広げた絵の座標。画面で測った）
Y0, Y1 = H / 2, TH - H / 2
T_DOWN0, T_DOWN1 = 0.1, M['潜って'] + 0.4
T_D0, T_D1 = M['春まで'] - 0.05, M['春まで'] + 0.4                    # A → B の重ね
BONLY = os.environ.get('SS_BONLY', '1') == '1'   # 作り手・12月22日「快適じゃない。カメラの動きが多いのかな」→ 氷の上から下りるのをやめ、底の寄りの絵（B）だけ・カメラは止める（'0' で前の形）
if BONLY: T_D0 = T_D1 = -1.0
# ---- B：底から見上げる寄り（1672×941 → 1920×1080） ----
_b = load(AI + 'sj03_B_yori.png'); SB = W / _b.shape[1]
YORI = cv2.resize(_b, (W, H), interpolation=cv2.INTER_CUBIC)
SWB = (793, 766); SWB_W = 932; BEAK = (300 * SB, 652 * SB)               # 大きいツバメのまん中・くちばし

def view_a(t):
    """A の絵：ツバメ SWA が画面のどこに・どの拡大で映るか"""
    u = smooth(seg(t, T_DOWN0, T_DOWN1)); cy = Y0 + (Y1 - Y0) * u
    k = smooth(seg(t, T_DOWN1 - 0.25, T_D0 + 0.15))                    # 着く少し前から寄りはじめ、重ねる前に B のツバメと同じ位置・同じ大きさにそろえる
    Z = 1 + (SWB_W / SWA_W * zb(t) - 1) * k
    sx = SWA[0] + (SWB[0] - SWA[0]) * k; sy = (SWA[1] - cy + H / 2) + (SWB[1] - (SWA[1] - Y1 + H / 2)) * k
    return np.array([[Z, 0, sx - SWA[0] * Z], [0, Z, sy - SWA[1] * Z]], np.float32)
def zb(t):
    if BONLY: return 1.0
    return 1.16 - 0.16 * smooth(seg(t, T_D0, T_D0 + 0.9)) + 0.05 * seg(t, T_D0 + 0.9, T_END + 0.5)
def view_b(t):
    Z = zb(t); return np.array([[Z, 0, SWB[0] * (1 - Z)], [0, Z, SWB[1] * (1 - Z)]], np.float32)
def tp(Mx, x, y): return Mx[0, 0] * x + Mx[0, 2], Mx[1, 1] * y + Mx[1, 2]

# ---- 魚（左へ泳ぐ8コマ。7・8コマめは、きょとんとした目） ----
_f = load(AI + 'sj03_sakana.png'); FISH = cells(_f, cols=4, rows=2); FC = (_f.shape[1] / 4, _f.shape[0] / 2)
FL = max(sp[0].shape[1] for sp in FISH)                               # 魚の長さ（シートの px）
WATER = (112, 88, 52)
def fish(fr, k, x, y, length, flip=False, tint=0.0, rot=0.0):
    o, a, off = FISH[k % 8]
    if tint: o = cv2.addWeighted(o, 1 - tint, np.full_like(o, WATER), tint, 0)
    put(fr, (o, a), x, y, length / FL, anchor=(FC[0] / 2 - off[0], FC[1] / 2 - off[1]), flip=flip, rot=rot)
# A の水の中ですれちがう魚：(出る時刻, x, y〔広げた絵〕, 速さ px/秒〔負＝左へ〕, 長さ)
A_FISH = [(0.0, 1700, 1280, -230, 150), (0.0, 250, 1900, 200, 115), (0.2, 1500, 2250, -170, 95)]
def fish_a(fr, t, Mx):
    for t0, x0, y0, v, ln in A_FISH:
        x = x0 + v * (t - t0); y = y0 + 14 * math.sin(t * 2.2 + x0)
        sx, sy = tp(Mx, x, y)
        if -200 < sx < W + 200 and -200 < sy < H + 200: fish(fr, int(t * 11 + x0), sx, sy, ln * Mx[0, 0], flip=v > 0, tint=0.22)
# B に寄ってくる魚：右上から来て、ツバメの上で止まり、不思議そうに見る
FB0, FB1 = T_D0 + 0.15, M.get('という説', M.get('と考える')) + 0.35
def fish_b(fr, t, Mx):
    u = seg(t, FB0, FB1); e = 1 - (1 - u) ** 2.4                       # だんだんゆっくりになって止まる
    x = 2150 + (1240 - 2150) * e; y = 330 + (500 - 330) * e + 10 * math.sin(t * 2.6)
    sx, sy = tp(Mx, x, y)
    if u < 1: k = int((e * 15) % 6)                                    # 泳ぐ（進んだぶんだけ尾をふる）
    else: k = 6 + int((t - FB1) * 3.2) % 2                             # 止まって、きょとんと見る（尾だけゆっくり）
    fish(fr, k, sx, sy, 300 * Mx[0, 0], rot=-10 * e + 4 * math.sin(t * 2.6))

# ---- 泡（ツバメの寝息）と、水の中のちり ----
def bubbles(fr, t, Mx):
    lay = np.zeros((H, W), np.float32)
    for i in range(8):
        b0 = T_D0 + 0.1 + i * 0.42
        if t < b0: continue
        a = t - b0; x = BEAK[0] - 14 + 16 * math.sin(a * 3.1 + i) - 6 * a; y = BEAK[1] - 8 - 150 * a - 40 * a * a
        sx, sy = tp(Mx, x, y); r = (5 + 2.2 * (i % 3) + 5 * min(a, 1)) * Mx[0, 0]
        if sy < -30: continue
        cv2.circle(lay, (int(sx), int(sy)), int(r), 0.55, 2, cv2.LINE_AA); cv2.circle(lay, (int(sx - r * 0.3), int(sy - r * 0.3)), max(int(r * 0.22), 1), 0.8, -1, cv2.LINE_AA)
    if lay.any():
        lay = cv2.GaussianBlur(lay, (0, 0), 0.8)[..., None]; fr[:] = (fr * (1 - lay) + np.array((250, 240, 225), np.float32) * lay).astype(np.uint8)
rng = np.random.RandomState(11)
DUST = [(rng.uniform(0, W), rng.uniform(0, H * 3), rng.uniform(1.2, 3.0), rng.uniform(0, 6.28)) for _ in range(150)]
def dust(fr, t, pan, top):
    """水の中だけ（top＝水面の画面y）。カメラが下りると、ちりは上へ流れる"""
    lay = np.zeros((H, W), np.float32)
    for x0, y0, r, ph in DUST:
        x = (x0 + 18 * math.sin(t * 0.9 + ph)) % W; y = (y0 - pan * 0.8 - 12 * t) % (H * 3)
        if y < H and y > top + 20: cv2.circle(lay, (int(x), int(y)), int(r), 0.22, -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 1.2)[..., None]; fr[:] = (fr * (1 - lay) + np.array((235, 225, 200), np.float32) * lay).astype(np.uint8)
ICE_Y = 330 * SA / 1.0 * (1536 / 1536)                                # 氷の下のふち（広げた絵の y。元の絵で約 330px）

# ---- 説の札（作り手・2026-12-16：画面の上に、色の付いた札で説を出す案）。空想の場面のあいだ出しておく ----
from PIL import Image as _I, ImageDraw as _D, ImageFont as _F
sys.path.insert(0, os.path.join(HERE, '../../tools/vis')); import sspaths
IRIS = bool(os.environ.get('SS_IRIS')); FUDA = os.environ.get('SS_FUDA', '')   # 札は出さない（作り手・2026-12-16）
import fuda as _fuda
_FUDA = _fuda.make(FUDA, num=1, style='mizu') if FUDA else None
def fuda(fr, t): return fr if _FUDA is None else _fuda.put(fr, _FUDA, t, t0=0.1)

# ---- 4版（作り手・2026-12-25 下絵 OK）：カメラは止めたまま、中の物を動かす。寝息で体がふくらむ・水草がゆれる・魚が来てつつく → 片目を開ける → 魚があわてて逃げる → また眠る ----
_bx, _by = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def _iki(cx, hw, top, base):                                          # 息：底は動かず、背中ほど上へ。まわりへなめらかに消える
    wx = np.clip(1.25 - np.abs(_bx - cx) / hw, 0, 1); wx = wx * wx * (3 - 2 * wx); h = np.clip((base - _by) / (base - top), 0, 1); up = np.clip((_by - (top - 130)) / 130, 0, 1); return (wx * h * up * up * (3 - 2 * up)).astype(np.float32)
IKI1, IKI2 = _iki(760, 560, 580, 955), _iki(1460, 270, 735, 920)
_kk = np.clip((1000 - _by) / 620, 0, 1) ** 1.6 * (np.clip((330 - _bx) / 200, 0, 1) + np.clip((_bx - 1640) / 160, 0, 1))   # 左右のはしの水草（根もとは動かない）
_EC = (489, 716); _hd = tuple(int(v) for v in YORI[655, 489])
def _me(k):                                                             # 目：0＝閉じている 〜 1＝開いている（まぶたが上がる）
    if k <= 0.02: return YORI
    o = YORI.copy(); cv2.ellipse(o, (_EC[0], _EC[1] + 4), (56, 36), 0, 0, 360, _hd, -1, cv2.LINE_AA)
    e = o.copy(); cv2.circle(e, _EC, 27, (58, 34, 36), -1, cv2.LINE_AA); cv2.circle(e, (_EC[0] + 9, _EC[1] - 10), 8, (250, 246, 240), -1, cv2.LINE_AA)
    yl = int(_EC[1] + 28 - 56 * k); o[yl:] = e[yl:]
    if k < 0.95: cv2.ellipse(o, (_EC[0], yl), (int(27 * math.sqrt(max(1 - ((yl - _EC[1]) / 28.0) ** 2, 0.02))) + 9, 5), 0, 0, 360, (58, 34, 40), -1, cv2.LINE_AA)
    return o
_MEC = {i: _me(i / 6) for i in range(7)}
T_TS = M['眠っているのだ'] + 0.10; T_ME = T_TS + 0.42; T_NI = T_ME + 0.34; T_TJ = T_NI + 0.75   # つつく・目が開く・魚が逃げる・目を閉じる
def sakana4(fr, t):
    if t < T_TS:                                                        # 泳いでくる（だんだんゆっくり）
        e = 1 - (1 - seg(t, -0.9, T_TS)) ** 1.9; x, y = 2120 + (720 - 2120) * e, 330 + (520 - 330) * smooth(e) + 12 * math.sin(t * 3) * (1 - e); rot, sx, k = -8 - 14 * e, 1, int(e * 26) % 6
    elif t < T_NI:                                                      # つん、つん（2回）→ 目が開くと止まって見る
        p = sum(math.exp(-((t - T_TS - d) / 0.055) ** 2) for d in (0.10, 0.32)); x, y, rot, sx = 720 - 40 * p, 520 + 17 * p, -22, 1; k = 0 if t < T_ME else 6
    else:                                                               # くるっと向きを変えて、いちもくさんに逃げる
        u = t - T_NI; sx = -math.cos(math.pi * (1 - seg(u, 0, 0.16))) ; v = max(u - 0.1, 0); x, y = 720 + 26 * seg(u, 0, .1) + 2600 * v ** 1.45, 520 - 420 * v ** 1.2; rot, k = -22 + 30 * seg(u, 0, .16), int(u * 34) % 6
        sx = 1 - 2 * smooth(seg(u, 0, 0.16)); sx = sx if abs(sx) > 0.12 else 0.12
    if x > W + 300: return
    o, a, off = FISH[k % 8]; an = (FC[0] / 2 - off[0], FC[1] / 2 - off[1])
    put(fr, (o, a), x, y, 300 / FL, anchor=an, flip=sx < 0, rot=rot, sx=abs(sx))
def soko(t):
    k = smooth(seg(t, T_ME, T_ME + 0.12)) * (1 - smooth(seg(t, T_TJ, T_TJ + 0.3))); b1 = 0.5 - 0.5 * math.cos((t + 1.4) * 2 * math.pi / 2.3); b2 = 0.5 - 0.5 * math.cos((t + 0.5) * 2 * math.pi / 1.9)
    my = _by + 13 * b1 * IKI1 + 8 * b2 * IKI2; mx = _bx + 15 * _kk * np.sin(t * 1.7 + _by / 210)
    fr = cv2.remap(_MEC[int(round(k * 6))], mx.astype(np.float32), my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    sakana4(fr, t); bubbles(fr, t, np.float32([[1, 0, 0], [0, 1, 0]])); dust(fr, t, Y1 - Y0, -100); return kuusou(fr)

def frame(t):
    if BONLY: return soko(t)
    fa = None; fb = None
    if t < T_D1:
        Ma = view_a(t); fa = cv2.warpAffine(TALL, Ma, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        fish_a(fa, t, Ma); pan = (Y0 + (Y1 - Y0) * smooth(seg(t, T_DOWN0, T_DOWN1))) - Y0
        dust(fa, t, pan, tp(Ma, 0, ICE_Y)[1])
    if t >= T_D0:
        Mb = view_b(t); fb = cv2.warpAffine(YORI, Mb, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        fish_b(fb, t, Mb); bubbles(fb, t, Mb); dust(fb, t, Y1 - Y0, -100)
    if fb is None: fr = fa
    elif fa is None: fr = fb
    else: k = smooth(seg(t, T_D0, T_D1)); fr = cv2.addWeighted(fa, 1 - k, fb, k, 0)
    fr = kuusou(fr)
    fr = fuda(fr, t)
    op = 1.0 if not IRIS else smooth(seg(t, 0.0, 0.5))                # 2版：sj02 の雲の吹き出しが広がって入るので、丸は使わない
    if op < 1:
        m = np.zeros((H, W), np.float32); rad = op * 1250
        if rad > 1: cv2.circle(m, (W // 2, H // 2), int(rad), 1.0, -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]; fr = (fr * m + np.array(DARK, np.float32) * (1 - m)).astype(np.uint8)
    return fr

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj03_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (255, 255, 255), 2)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else:
        def frame_mb(t, n=5):
            acc = None
            for i in range(n):
                f = frame(t + i / (n - 1) / 120 - 1 / 240).astype(np.uint16); acc = f if acc is None else acc + f
            return (acc // n).astype(np.uint8)
        encode(frame_mb, int(T_END * FPS), out); print(out, T_END, {k: round(v, 2) for k, v in M.items()})
