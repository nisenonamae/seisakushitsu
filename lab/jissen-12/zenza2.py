# 前座 2版（作り手・2026-12-16）
#   「火をゆらゆら揺らす」「最初は窓の外で燕がどっかにいってしまうアニメーション → それを引いてプロジェクターの部屋。窓の外に巣はいらない」
#   「プロジェクターをちゃんと現実のものみたいにリアルに」
#   → 幻灯機は 19世紀の本物の作り（ブリキの箱・曲がった煙突・真鍮の二段のレンズ筒とピントのつまみ・木わくのガラスのスライド）で描き直し（ai/zenza_heya.png）
# 言葉と画面
#   昔の人たちには〜消えてしまうのか → 秋の夕空。ツバメの群れが遠くへ飛んでいき、小さくなって見えなくなる
#   分かりませんでした             → カメラが引くと、それは窓の外の景色。暗い部屋、ゆれるろうそく、ツバメを描いたノート
#   そこで                         → さらに引いて、机の上の幻灯機
#   さまざまな説が                 → 幻灯機の光がつき、壁に丸い光
#   考えられました                 → スライドが差しこまれ、光の中に影絵（湖の底のツバメ）が横からすべりこむ
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from kumi import load, keyG, cells, put, encode
from scipy.interpolate import PchipInterpolator
W, H, FPS = 1920, 1080, 30
AI = '/home/claude/notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/ai/'
DARK = (34, 22, 28)
N = json.load(open('/tmp/narr_vv/zenza2_yukkuri.json'))['all']; LEAD = 0.6
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 1.0
def seg(t, a, b): return min(max((t - a) / (b - a), 0.0), 1.0)
def smooth(u): return u * u * u * (u * (6 * u - 15) + 10)

ROOM, ROOM_A = keyG(load(AI + 'zenza_heya.png')); IH, IW = ROOM.shape[:2]; FULL = W / IW
SOTO = load(AI + 'zenza_soto.png')
FL = cells(load(AI + 'sj01_flap.png'))                                # ツバメの羽ばたき12コマ
CIR = (1374, 376, 222); LENS = (846, 520); WINC = (225, 311); PANE = (335, 166)

# ---- 幻灯機の光：つく前の絵を作る（光のすじと輪を、まわりの壁の色でうめる） ----
_im = ROOM.copy(); _m = np.zeros((IH, IW), np.uint8)
cv2.circle(_m, CIR[:2], CIR[2] + 46, 255, -1)
cv2.fillPoly(_m, [np.array([(851, 350), (CIR[0], CIR[1] - CIR[2] - 130), (CIR[0], CIR[1] + CIR[2] + 50), (851, 625)], np.int32)], 255)
_keep = np.zeros((IH, IW), bool); _box = (slice(555, 705), slice(1000, 1165)); _keep[_box] = _im[_box].min(axis=2) > 170      # 羽ペンは残す
_m[_keep] = 0; _m[735:] = 0; _m[:92] = 0
# うめる色：光の当たっていない壁の色を、広くならして作る（壁らしい色の画素だけを使った重みつきのぼかし）
_f = _im.astype(np.float32); _bb, _gg, _rr = _f[..., 0], _f[..., 1], _f[..., 2]
_valid = ((cv2.dilate(_m, np.ones((61, 61), np.uint8)) == 0) & (_bb > _gg + 15) & (_rr < 125) & (_bb < 150) & (np.indices((IH, IW))[0] > 95) & (np.indices((IH, IW))[0] < 700)).astype(np.float32)
_num = cv2.GaussianBlur(_f * _valid[..., None], (0, 0), 90); _den = cv2.GaussianBlur(_valid, (0, 0), 90)[..., None] + 1e-4
_fill = _num / _den
LM = cv2.GaussianBlur(_m.astype(np.float32) / 255, (0, 0), 8)[..., None]
OFF = (_im * (1 - LM) + _fill * LM).astype(np.float32)
_lz = np.zeros((IH, IW), np.float32); cv2.ellipse(_lz, (828, 520), (30, 52), 0, 0, 360, 1.0, -1); _lz = cv2.GaussianBlur(_lz, (0, 0), 6)[..., None]
OFF = OFF * (1 - 0.5 * _lz)                                           # レンズの前の光も消しておく
ON = _im.astype(np.float32)
# 影絵（湖の底のツバメ）：前の絵の光の輪から切り出して、大きい輪に合わせる
_g = load(AI + 'zenza_gentou.png'); _k = CIR[2] / 152
SIL = cv2.resize(_g[352 - 160:352 + 160, 835 - 160:835 + 160], None, fx=_k, fy=_k, interpolation=cv2.INTER_CUBIC).astype(np.float32); SR = SIL.shape[0] // 2; SIL = SIL[:2 * SR, :2 * SR]
_cm = np.zeros((IH, IW), np.float32); cv2.circle(_cm, CIR[:2], CIR[2] - 7, 1.0, -1, cv2.LINE_AA); CM = cv2.GaussianBlur(_cm, (0, 0), 3)[..., None]
T_ON = M['さまざまな'] - 0.05; T_SL = M['考えられました'] - 0.05
def room_image(t):
    u = seg(t, T_ON, T_ON + 0.4); on = min(u * (1 + 0.3 * math.sin(u * math.pi * 3) * (1 - u)), 1.0) * (1 + 0.015 * math.sin(t * 12))
    fr = OFF + (ON - OFF) * min(on, 1.0)
    e = smooth(seg(t, T_SL, T_SL + 0.55))
    if e > 0:                                                          # スライドが差しこまれる：影絵が右から輪の中へすべりこむ
        dx = int((1 - e) * 2.1 * CIR[2]); lay = np.zeros_like(fr); x0 = CIR[0] - SR + dx; y0 = CIR[1] - SR
        xa, xb = max(x0, 0), min(x0 + 2 * SR, IW)
        if xb > xa:
            lay[y0:y0 + 2 * SR, xa:xb] = SIL[:, xa - x0:xb - x0]; mk = np.zeros((IH, IW, 1), np.float32); mk[y0:y0 + 2 * SR, xa:xb] = 1
            k = CM * mk * min(on, 1.0); fr = fr * (1 - k) + lay * k
    return fr
# ---- ろうそくの火：ゆらゆら（先のほうほど大きく横にしなり、たまに伸び縮みする）＋ まわりの明かりもゆれる ----
FX0, FX1, FY0, FY1, FBASE, FCX = 118, 222, 578, 690, 672, 170
_fy, _fx = np.mgrid[FY0:FY1, FX0:FX1].astype(np.float32); _fw = np.clip((FBASE - _fy) / 80, 0, 1) ** 1.4
_yy, _xx = np.mgrid[0:IH, 0:IW].astype(np.float32)
GLOW = np.exp(-(((_xx - 170) / 330) ** 2 + ((_yy - 640) / 260) ** 2))[..., None]
_b, _g2, _r = [ROOM[..., i].astype(int) for i in range(3)]
HOLES = cv2.GaussianBlur((((_r > 215) & (_g2 > 120) & (_b < 150) & (_xx > 370) & (_xx < 700) & (_yy > 430) & (_yy < 680)).astype(np.float32)), (0, 0), 5)[..., None]
rng = np.random.RandomState(4); DU = [(rng.uniform(0, 1), rng.uniform(-1, 1), rng.uniform(1.3, 3.0), rng.uniform(0, 6.28)) for _ in range(50)]
def ambient(fr, t):
    sway = 9 * math.sin(t * 5.3) + 5 * math.sin(t * 8.9 + 1.3) + 3 * math.sin(t * 14.1 + 0.5); st = 1 + 0.10 * math.sin(t * 6.7 + 0.8) + 0.05 * math.sin(t * 11.3)
    mx = _fx - sway * _fw - (FX0); my = FBASE - (FBASE - _fy) / st - FY0
    roi = np.ascontiguousarray(fr[FY0:FY1, FX0:FX1]); fr[FY0:FY1, FX0:FX1] = cv2.remap(roi, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    fl = 0.5 * (st - 1) / 0.15 + 0.25 * math.sin(t * 17.0)
    fr += GLOW * np.array((34, 80, 128), np.float32) * (0.10 + 0.10 * fl)
    fr += HOLES * np.array((20, 60, 90), np.float32) * (0.5 * math.sin(t * 7.7) + 0.3 * math.sin(t * 13.3))
    on = seg(t, T_ON, T_ON + 0.4)
    if on > 0:
        lay = np.zeros((IH, IW), np.float32)
        for u0, s, r, ph in DU:
            u = (u0 + 0.04 * t) % 1; x = LENS[0] + 15 + (CIR[0] - CIR[2] - LENS[0]) * u; half = 45 + (CIR[2] - 45) * u
            y = LENS[1] + (CIR[1] - LENS[1]) * u + s * half * 0.8 + 6 * math.sin(t * 1.4 + ph)
            cv2.circle(lay, (int(x), int(y)), int(r), 0.5 + 0.3 * math.sin(t * 3 + ph), -1, cv2.LINE_AA)
        lay = (cv2.GaussianBlur(lay, (0, 0), 0.8) * on)[..., None]; fr[:] = fr * (1 - lay) + np.array((205, 235, 255), np.float32) * lay
    return fr
# ---- カメラ ----
T_PULL = M['消えてしまうのか'] + 0.55
CAM = [(-0.5, PANE[0], PANE[1], 10.6), (T_PULL, PANE[0], PANE[1], 10.6), (M['分かりませんでした'] + 0.75, 400, 400, 2.3),
       (M['そこで'] + 0.35, 640, 455, 1.55), (M['さまざまな'] + 0.1, 836, 470.5, FULL), (T_END + 1, 836, 470.5, FULL)]
_t = [k[0] for k in CAM]; _cx, _cy = (PchipInterpolator(_t, [k[i] for k in CAM]) for i in (1, 2)); _cz = PchipInterpolator(_t, [math.log(k[3]) for k in CAM])
def view(t):
    Z = max(math.exp(float(_cz(t))), FULL); cx, cy = float(_cx(t)), float(_cy(t))
    vx = min(max(cx - W / 2 / Z, 0), IW - W / Z); vy = min(max(cy - H / 2 / Z, 0), IH - H / Z); return vx, vy, Z
# ---- 窓の外：遠い景色は、カメラが引いても大きさがほとんど変わらない（窓わくだけが小さくなっていく） ----
BIRDS = [(-260, 330, 0.00, 1.00), (-420, 520, 0.18, 0.80), (-300, 690, 0.34, 0.92), (-620, 250, 0.42, 0.70), (-560, 610, 0.6, 0.76),
         (-760, 420, 0.75, 0.64), (-880, 700, 0.9, 0.66), (-980, 300, 1.05, 0.58), (-1100, 540, 1.2, 0.6)]
VP = (1150, 600)
def outside(t, vx, vy, Z):
    k = smooth(seg(math.log(10.6 / Z), 0, math.log(10.6 / FULL))); so = 1.18 - 0.05 * seg(t, 0, T_END)
    wcx, wcy = (WINC[0] - vx) * Z, (WINC[1] + 40 - vy) * Z; w = k ** 2.2
    ox, oy = W / 2 + (wcx - W / 2) * w, H / 2 + (wcy - H / 2) * w
    Mo = np.array([[so, 0, ox - 836 * so], [0, so, oy - 470 * so]], np.float32)
    fr = cv2.warpAffine(SOTO, Mo, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    for x0, y0, t0, s0 in BIRDS:
        u = seg(t, t0 - 0.45, t0 + 2.75)
        if u >= 1: continue
        def pos(uu):
            d = (1 - uu) ** 1.7; return VP[0] + (x0 - VP[0]) * d, VP[1] + (y0 - VP[1]) * d - 60 * math.sin(uu * math.pi) * (1 - uu)
        x, y = pos(u); x2, y2 = pos(min(u + 0.02, 1)); rot = -math.degrees(math.atan2(y2 - y, x2 - x)) * 0.6
        sc = s0 * (1.15 * (1 - u) ** 1.9 + 0.035) * so; o, a, off = FL[int(t * 7.5 * 12 + x0) % 12]
        o = cv2.addWeighted(o, 0.75, np.full_like(o, (105, 70, 95)), 0.25, 0)       # 夕方の逆光で少し暗く
        put(fr, (o, a), Mo[0, 0] * x + Mo[0, 2], Mo[1, 1] * y + Mo[1, 2], sc, rot=rot, alpha=min((1 - u) * 6, 1.0))
    return fr
def frame(t):
    vx, vy, Z = view(t); Mr = np.array([[Z, 0, -vx * Z], [0, Z, -vy * Z]], np.float32)
    fr = outside(t, vx, vy, Z)
    if Z < 10.5:
        src = np.clip(ambient(room_image(t), t), 0, 255).astype(np.uint8)
        rc = cv2.warpAffine(src, Mr, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        ra = cv2.warpAffine(ROOM_A, Mr, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None]
        fr = (rc * ra + fr * (1 - ra)).astype(np.uint8)
    op = smooth(seg(t, 0.0, 0.55))
    if op < 1:
        m = np.zeros((H, W), np.float32); rad = op * 1250
        if rad > 1: cv2.circle(m, (W // 2, H // 2), int(rad), 1.0, -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]; fr = (fr * m + np.array(DARK, np.float32) * (1 - m)).astype(np.uint8)
    return fr
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/zenza2_v.mp4'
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
