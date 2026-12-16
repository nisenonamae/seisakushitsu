# 前座「昔の人たちには分からなかった → さまざまな説」（作り手・2026-12-16）
#   「暗転した後『昔の人は燕が消えてしまった…』はまた別の場面にして、その場面からカメラを移動して
#    『それには様々な説が考えられました』のところでプロジェクター（幻灯機）にたどり着く感じに」
#   文字の札は出さない。人物なし。絵は1枚（ai/zenza_gentou.png：夜の部屋。窓の外に空の巣 → 机のノート → 幻灯機 → 壁に3つの影絵）
# 言葉と画面
#   昔の人たちには       → 暗さから丸く開くと、雪の夜の窓。外に空っぽの巣
#   ツバメがなぜ消えて〜 → カメラが窓から机へ下りる。ろうそくの灯り、ツバメを描いたノート
#   分かりませんでした   → ノートの上でゆっくり進む
#   そこで               → カメラが右へ動き、幻灯機を通りすぎながら引いていく
#   さまざまな／説が／考えられました → 幻灯機の光がつき、壁に影絵が1つずつ灯る（湖・月・ネズミ）
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from kumi import load, encode
from scipy.interpolate import PchipInterpolator
W, H, FPS = 1920, 1080, 30
AI = '/home/claude/notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/ai/'
DARK = (34, 22, 28)
N = json.load(open('/tmp/narr_vv/zenza2_yukkuri.json'))['all']; LEAD = 0.55
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.9
def seg(t, a, b): return min(max((t - a) / (b - a), 0.0), 1.0)
def smooth(u): return u * u * u * (u * (6 * u - 15) + 10)

IMG = load(AI + 'zenza_gentou.png'); IH, IW = IMG.shape[:2]; FULL = W / IW
CIRC = [(835, 352, 152), (1158, 352, 152), (1476, 352, 152)]; LENS = (528, 470)
# 灯る前の絵：光のすじと光の輪を、壁の色でふさぐ
wall = cv2.GaussianBlur(IMG, (0, 0), 40); _wc = IMG[120:180, 1250:1350].reshape(-1, 3).mean(0)
def _mask(i):
    m = np.zeros((IH, IW), np.float32); x, y, r = CIRC[i]; cv2.circle(m, (x, y), r + 34, 1.0, -1, cv2.LINE_AA)
    if i == 0: cv2.fillPoly(m, [np.array([(LENS[0] + 4, LENS[1] - 75), (x, y - r - 75), (x, y + r + 75), (LENS[0] + 4, LENS[1] + 75)], np.int32)], 1.0, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), 14)[..., None]
MASKS = [_mask(i) for i in range(3)]
WALLC = np.full_like(IMG, _wc.astype(np.uint8)).astype(np.float32)
T_ON = [M['さまざまな'] - 0.05, M['説が'] + 0.0, M['考えられました'] + 0.05]
def lit_image(t):
    fr = IMG.astype(np.float32)
    for i in range(3):
        u = seg(t, T_ON[i], T_ON[i] + 0.3); on = u * (1 + 0.25 * math.sin(u * math.pi * 3) * (1 - u))      # 灯るとき少しちらつく
        on *= 1 + 0.02 * math.sin(t * 13 + i * 2)
        k = MASKS[i] * (1 - min(on, 1.0)); fr = fr * (1 - k) + WALLC * k
    return fr
# ろうそくのゆらぎ・窓の雪・光の中のほこり
_yy, _xx = np.mgrid[0:IH, 0:IW].astype(np.float32)
GLOW = np.exp(-(((_xx - 165) / 260) ** 2 + ((_yy - 600) / 220) ** 2))[..., None]
_b, _g, _r = [IMG[..., i].astype(int) for i in range(3)]
WIN = ((_xx < 245) & (_yy > 40) & (_yy < 505) & (_b > _r + 25) & (_b > 110)).astype(np.float32); WIN = cv2.GaussianBlur(WIN, (0, 0), 1.5)
rng = np.random.RandomState(4)
SN = [(rng.uniform(0, 250), rng.uniform(0, 470), rng.uniform(1.5, 3.2), rng.uniform(0, 6.28), rng.uniform(22, 48)) for _ in range(60)]
DU = [(rng.uniform(0, 1), rng.uniform(-1, 1), rng.uniform(1.2, 2.8), rng.uniform(0, 6.28)) for _ in range(46)]
def ambient(fr, t):
    fl = 0.05 * math.sin(t * 9.1) + 0.035 * math.sin(t * 15.7 + 1) + 0.02 * math.sin(t * 23.3)
    fr += GLOW * np.array((40, 95, 150), np.float32) * (0.16 + fl)
    lay = np.zeros((IH, IW), np.float32)
    for x0, y0, r, ph, v in SN:
        y = 40 + (y0 + v * t) % 470; x = (x0 + 8 * math.sin(t * 1.3 + ph)) % 250
        cv2.circle(lay, (int(x), int(y)), int(r), 0.85, -1, cv2.LINE_AA)
    lay = (lay * WIN)[..., None]; fr[:] = fr * (1 - lay) + np.array((250, 240, 235), np.float32) * lay
    on = seg(t, T_ON[0], T_ON[0] + 0.3)
    if on > 0:
        lay = np.zeros((IH, IW), np.float32); x1, y1, r1 = CIRC[0]
        for u0, s, r, ph in DU:
            u = (u0 + 0.05 * t) % 1; x = LENS[0] + 20 + (x1 - r1 - LENS[0] - 30) * u; half = 40 + (r1 - 30) * u
            y = LENS[1] + (y1 - LENS[1]) * u + s * half * 0.85 + 5 * math.sin(t * 1.5 + ph)
            cv2.circle(lay, (int(x), int(y)), int(r), 0.55 + 0.3 * math.sin(t * 3 + ph), -1, cv2.LINE_AA)
        lay = (cv2.GaussianBlur(lay, (0, 0), 0.8) * on)[..., None]; fr[:] = fr * (1 - lay) + np.array((205, 235, 255), np.float32) * lay
    return fr
# カメラ：(時刻, 見る中心 x, y〔絵の座標〕, 拡大〔絵の 1px が画面の何 px か〕)
CAM = [(-0.3, 170, 235, 2.75), (LEAD + 0.5, 172, 250, 2.6), (M['なぜ'] + 0.2, 330, 520, 2.15), (M['分かりませんでした'] + 0.3, 600, 640, 2.0),
       (M['そこで'] + 0.1, 660, 620, 1.92), (M['さまざまな'] + 0.25, 960, 452, 1.28), (T_END + 0.6, 1010, 440, 1.34)]
_t = [k[0] for k in CAM]; _cx, _cy = (PchipInterpolator(_t, [k[i] for k in CAM]) for i in (1, 2)); _cz = PchipInterpolator(_t, [math.log(k[3]) for k in CAM])
def view(t):
    Z = max(math.exp(float(_cz(t))), FULL); cx, cy = float(_cx(t)), float(_cy(t))
    vx = min(max(cx - W / 2 / Z, 0), IW - W / Z); vy = min(max(cy - H / 2 / Z, 0), IH - H / Z); return vx, vy, Z
def frame(t):
    vx, vy, Z = view(t); src = np.clip(ambient(lit_image(t), t), 0, 255).astype(np.uint8)
    fr = cv2.warpAffine(src, np.array([[Z, 0, -vx * Z], [0, Z, -vy * Z]], np.float32), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    op = smooth(seg(t, 0.0, 0.55))                                   # sj02 で閉じた丸が、ここで開く
    if op < 1:
        m = np.zeros((H, W), np.float32); rad = op * 1250
        if rad > 1: cv2.circle(m, (W // 2, H // 2), int(rad), 1.0, -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]; fr = (fr * m + np.array(DARK, np.float32) * (1 - m)).astype(np.uint8)
    return fr
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/zenza_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (255, 255, 255), 2)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else:
        def fmb(t):
            a = frame(t - 1 / 240).astype(np.uint16) + frame(t).astype(np.uint16) + frame(t + 1 / 240).astype(np.uint16); return (a // 3).astype(np.uint8)
        encode(fmb, int(T_END * FPS), out); print(out, T_END)
