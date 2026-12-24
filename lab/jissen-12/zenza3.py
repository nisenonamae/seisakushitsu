# 前座 3版（平らな絵柄・1羽を追ってから引く）／2版（作り手・2026-12-16）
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
N = json.load(open('/tmp/narr_vv/zenza2_yukkuri.json'))['all']; LEAD = 0.35
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.3      # 「考えられました」のあと、すぐ次へ（作り手：間が長い）
def seg(t, a, b): return min(max((t - a) / (b - a), 0.0), 1.0)
def smooth(u): return u * u * u * (u * (6 * u - 15) + 10)

# 作り手・12月22日「シンプルに。今はごちゃごちゃ」→ 幻灯機を1色の影の形に・ほこりの点なし（heya2 が前の絵）
ROOM, ROOM_A = keyG(load(AI + 'zenza_heya4.png')); IH, IW = ROOM.shape[:2]; FULL = W / IW
SOTO = load(AI + 'zenza_soto.png')
_bs = load(AI + 'tsubame_ushiro.png'); FL = cells(_bs, cols=4, rows=2); BC = (_bs.shape[1] / 4, _bs.shape[0] / 2)   # 後ろから見た羽ばたき8コマ
CIR = (1366, 380, 233); LENS = (846, 540); WINC = (225, 311); PANE = (335, 166)

# ---- 幻灯機の光：つく前の絵を作る（光のすじと輪を、まわりの壁の色でうめる） ----
_im = ROOM.copy(); _f = _im.astype(np.float32); WALL = np.array((76, 37, 67), np.float32)
# 平らな絵なので、光のすじ・輪・ほこりの点を「壁の色」に塗りかえるだけでよい
_reg = np.zeros((IH, IW), np.uint8); cv2.circle(_reg, CIR[:2], CIR[2] + 14, 255, -1)
cv2.fillPoly(_reg, [np.array([(849, 330), (CIR[0], CIR[1] - CIR[2] - 30), (CIR[0], CIR[1] + CIR[2] + 30), (849, 640)], np.int32)], 255); _reg[735:] = 0
_beam = np.linalg.norm(_f - np.array((115, 125, 171), np.float32), axis=2) < 45
_cream = (_f[..., 2] > 225) & (_f[..., 1] > 190) & (_f[..., 0] > 140)
_inc = np.zeros((IH, IW), np.uint8); cv2.circle(_inc, CIR[:2], CIR[2] + 10, 1, -1)
_qb = np.zeros((IH, IW), bool); _qb[540:720, 980:1160] = True
_near = np.zeros((IH, IW), bool); _near[300:660, 849:985] = True          # レンズのすぐ先は、光のすじしかない
_mm = (_reg > 0) & (_beam | (_cream & ((_inc > 0) | ~_qb)) | (_near & (np.linalg.norm(_f - WALL, axis=2) > 22)))
_mm = cv2.dilate(_mm.astype(np.uint8), np.ones((5, 5), np.uint8)) & (_reg > 0)
_mm[_qb & _cream & (_inc == 0)] = 0
_wd = np.zeros((IH, IW), bool); _wd[370:490, 725:852] = True; _mm = _mm | (_wd & (np.linalg.norm(_f - np.array((120, 130, 175), np.float32), axis=2) < 60)).astype(np.uint8)   # レンズの上に見えている光のすじの根もと
LM = cv2.GaussianBlur(_mm.astype(np.float32), (0, 0), 1.2)[..., None]
OFF = _f * (1 - LM) + WALL * LM
_lz = np.zeros((IH, IW), np.float32); cv2.ellipse(_lz, (828, 540), (24, 50), 0, 0, 360, 1.0, -1); _lz = cv2.GaussianBlur(_lz, (0, 0), 2)[..., None]
OFF = OFF * (1 - 0.0 * _lz)   # レンズの暗がりはやめた（映写機の形を変えたので。12月22日）
ON = _im.astype(np.float32)
# 影絵（湖の底のツバメ）：前の絵の光の輪から切り出して、大きい輪に合わせる
_g = load(AI + 'zenza_gentou.png'); _k = CIR[2] / 152
SIL = cv2.resize(_g[352 - 160:352 + 160, 835 - 160:835 + 160], None, fx=_k, fy=_k, interpolation=cv2.INTER_CUBIC).astype(np.float32); SR = SIL.shape[0] // 2; SIL = SIL[:2 * SR, :2 * SR]
_lum = SIL.mean(axis=2, keepdims=True); _kk = np.clip((_lum - 150) / 70, 0, 1); SIL = np.array((178, 224, 253), np.float32) * _kk + np.array((92, 52, 84), np.float32) * (1 - _kk)   # 影絵も平らな2色に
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
FX0, FX1, FY0, FY1, FBASE = 100, 240, 570, 700, 684
_roi = ROOM[FY0:FY1, FX0:FX1].astype(np.float32)
_fm = ((_roi[..., 2] > 220) & (_roi[..., 1] > 140) & (_roi[..., 1] < 200) & (_roi[..., 0] < 120)).astype(np.float32); _fm[int(FBASE - FY0) + 4:] = 0   # 炎＝オレンジのしずく形
FLAME_A = cv2.GaussianBlur(cv2.dilate(_fm, np.ones((3, 3), np.uint8)), (0, 0), 0.8)
_bgcol = _roi[:, 2:3, :].copy(); FLAME_BG = np.repeat(_bgcol, FX1 - FX0, axis=1)          # 炎を消した背景（行ごとに左はしの色）
_fy, _fx = np.mgrid[FY0:FY1, FX0:FX1].astype(np.float32); _fw = np.clip((FBASE - _fy) / 90, 0, 1) ** 1.5
_yy, _xx = np.mgrid[0:IH, 0:IW].astype(np.float32)
GLOW = (np.hypot(_xx - 170, _yy - 640) < 150).astype(np.float32)[..., None] * 0.6 + (np.hypot(_xx - 170, _yy - 640) < 90).astype(np.float32)[..., None] * 0.6   # 平らな絵に合わせて、ぼかさない輪の明かり
_b, _g2, _r = [ROOM[..., i].astype(int) for i in range(3)]
HOLES = (((_r > 215) & (_g2 > 140) & (_b < 120) & (_xx > 380) & (_xx < 700) & (_yy > 440) & (_yy < 640)).astype(np.float32))[..., None]
rng = np.random.RandomState(4); DU = [(rng.uniform(0, 1), rng.uniform(-1, 1), rng.uniform(1.3, 3.0), rng.uniform(0, 6.28)) for _ in range(50)]
HOKORI = False   # 光の中のほこりの点（シンプルにするため消した）
def ambient(fr, t):
    sway = 11 * math.sin(t * 4.1) + 6 * math.sin(t * 7.3 + 1.3) + 3 * math.sin(t * 12.7 + 0.5); st = 1 + 0.13 * math.sin(t * 5.9 + 0.8) + 0.06 * math.sin(t * 10.3)
    mx = _fx - sway * _fw - FX0; my = FBASE - (FBASE - _fy) / st - FY0
    al = cv2.remap(FLAME_A, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)[..., None]
    inner = cv2.remap(FLAME_A, _fx - sway * _fw * 0.8 - FX0, FBASE - (FBASE - _fy) / (st * 0.55) - FY0, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)[..., None]
    base = fr[FY0:FY1, FX0:FX1] * (1 - FLAME_A[..., None]) + FLAME_BG * FLAME_A[..., None]
    base = base * (1 - al) + np.array((65, 176, 247), np.float32) * al
    fr[FY0:FY1, FX0:FX1] = base * (1 - inner * al) + np.array((150, 226, 255), np.float32) * inner * al       # 炎の芯（明るい色）
    fl = 0.5 * (st - 1) / 0.15 + 0.25 * math.sin(t * 17.0)
    fr += GLOW * np.array((16, 34, 52), np.float32) * (0.55 + 0.25 * fl)
    fr += HOLES * np.array((30, 40, 8), np.float32) * (0.6 * math.sin(t * 6.1) + 0.4 * math.sin(t * 10.7))
    on = seg(t, T_ON, T_ON + 0.4)
    if on > 0 and HOKORI:
        lay = np.zeros((IH, IW), np.float32)
        for u0, s, r, ph in DU:
            u = (u0 + 0.04 * t) % 1; x = LENS[0] + 15 + (CIR[0] - CIR[2] - LENS[0]) * u; half = 45 + (CIR[2] - 45) * u
            y = LENS[1] + (CIR[1] - LENS[1]) * u + s * half * 0.8 + 6 * math.sin(t * 1.4 + ph)
            cv2.circle(lay, (int(x), int(y)), int(r + 2), 0.9, -1, cv2.LINE_AA)
        lay = (lay * on)[..., None]; fr[:] = fr * (1 - lay) + np.array((178, 224, 253), np.float32) * lay
    return fr
# ---- カメラ ----
T_PULL = M['消えてしまうのか'] + 0.75
CAM = [(-0.5, PANE[0], PANE[1], 10.6), (T_PULL, PANE[0], PANE[1], 10.6), (M['分かりませんでした'] + 0.75, 400, 400, 2.3),
       (M['そこで'] + 0.25, 640, 455, 1.55), (M['さまざまな'] + 0.35, 836, 470.5, FULL), (T_END + 1, 836, 470.5, FULL)]
_t = [k[0] for k in CAM]; _cx, _cy = (PchipInterpolator(_t, [k[i] for k in CAM]) for i in (1, 2)); _cz = PchipInterpolator(_t, [math.log(k[3]) for k in CAM])
def view(t):
    Z = max(math.exp(float(_cz(t))), FULL); cx, cy = float(_cx(t)), float(_cy(t))
    vx = min(max(cx - W / 2 / Z, 0), IW - W / Z); vy = min(max(cy - H / 2 / Z, 0), IH - H / Z); return vx, vy, Z
# ---- 窓の外：遠い景色は、カメラが引いても大きさがほとんど変わらない（窓わくだけが小さくなっていく） ----
VP = (1120, 610)                                                      # 夕日のほう（外の絵の座標）
T_GO = M['ツバメが'] - 0.25; T_FAR = M['分かりませんでした'] + 0.55      # 主役の1羽が遠ざかりはじめる → 点になる
FLOCK = [(-150, -60, 0.9), (120, -95, 0.8), (260, 20, 1.0), (-300, 40, 0.75), (60, 70, 0.85), (-80, -150, 0.7)]   # 先に行った仲間（夕日のそばの小さな群れ）
def flap_cell(t, ph=0.0):
    """羽ばたき（1秒に約6回）を続け、ときどき翼を水平にしてすべる（ツバメらしい飛び方）"""
    u = (t * 0.9 + ph) % 1.0
    if u > 0.72: return 2
    return int((t * 6.0 + ph) * 8) % 8
# 姿勢のちがうツバメ（作り手・12月25日「ツバメそのものが変わらないのが問題」→ ChatGPT で、かたむいて旋回・翼をたたんですべる・ななめ後ろからの姿を足した）
def _kiru_mg(fn, minA=9000):                                         # マゼンタの地を「マゼンタからの遠さ」で抜く（紫の翼が緑に化けないように。dan は紫に弱い）
    t_ = cv2.imread(AI + fn); d_ = np.abs(t_.astype(np.int32) - np.array((255, 0, 255))).max(2); al = np.clip((d_ - 70) / 50.0, 0, 1).astype(np.float32); m = (al > 0.5).astype(np.uint8)
    core = cv2.erode(m, np.ones((3, 3), np.uint8)); col = t_.copy()
    for _ in range(4): dl_ = cv2.dilate(col * core[..., None], np.ones((3, 3), np.uint8)); c2 = cv2.dilate(core, np.ones((3, 3), np.uint8)); col = np.where((core == 0)[..., None] & (c2 > 0)[..., None], dl_, col); core = c2   # ふちの色を内側の色でうめる（マゼンタのにじみを消す）
    n, l, st, c = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((15, 15), np.uint8))); hh = t_.shape[0]
    bx = sorted([tuple(int(v) for v in st[i][:4]) for i in range(1, n) if st[i][4] > minA], key=lambda r: (r[1] + r[3] / 2 > hh / 2, r[0]))
    return [(col[y:y + h, x:x + w].copy(), cv2.GaussianBlur(al[y:y + h, x:x + w], (0, 0), 0.7)) for x, y, w, h in bx]
_ss = _kiru_mg('tsubame_shisei.png')
SHISEI = _ss                                                       # 切り出した順（上の段 → 下の段、左から）。はしで切れた物は使わない
def bird(fr, Mo, so, x, y, sc, t, ph=0.0, alpha=1.0, rot=0.0):
    o, a, off = FL[flap_cell(t, ph)]
    put(fr, (o, a), Mo[0, 0] * x + Mo[0, 2], Mo[1, 1] * y + Mo[1, 2], sc * so, anchor=(BC[0] / 2 - off[0], BC[1] / 2 - off[1]), alpha=alpha, rot=rot)
def outside(t, vx, vy, Z):
    k = smooth(seg(math.log(10.6 / Z), 0, math.log(10.6 / FULL))); so = 1.18 - 0.05 * seg(t, 0, T_END)
    wcx, wcy = (WINC[0] - vx) * Z, (WINC[1] + 40 - vy) * Z; w = k ** 2.2
    ox, oy = W / 2 + (wcx - W / 2) * w, H / 2 + (wcy - H / 2) * w
    Mo = np.array([[so, 0, ox - 836 * so], [0, so, oy - 470 * so]], np.float32)
    # はじめは1羽を追って空を進む：景色がゆっくり下へ・手前へ流れる
    drift = 1 - smooth(seg(t, 0, T_GO + 0.6)); Md = Mo.copy(); Md[1, 2] += 70 * drift; Md[0, 2] += -40 * drift
    fr = cv2.warpAffine(SOTO, Md, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    g = seg(t, T_GO, T_FAR); d = (1 / (1 + 11 * g) - 1 / 12.0) / (1 - 1 / 12.0) * (1 - g) ** 0.5   # 作り手・12月25日「ずっと同じ形で、だんだん小さくなる…違和感」→ 同じ速さで遠ざかる物の見え方（はじめ速く小さくなり、あとはゆっくり）＋体をかたむけて左右へ切り返す
    d_old = (1 - g) ** 2.6                           # 遠ざかる：大きさと位置が、夕日のほうの1点へ縮んでいく
    for dx, dy, s0 in FLOCK:                                              # 仲間の群れ：主役が追いつくころに見えてきて、いっしょに小さくなる
        fa = smooth(seg(t, T_GO - 0.2, T_GO + 0.9)); fs = 0.085 * s0 * (0.25 + 0.75 * (1 - g) ** 1.5)
        if fa > 0 and g < 1: bird(fr, Mo, so, VP[0] + dx * (0.35 + 0.65 * (1 - g)), VP[1] - 120 + dy * (0.35 + 0.65 * (1 - g)) + 110 * g, fs, t, ph=dx * 0.01, alpha=fa * min((1 - g) * 5, 1))
    if g < 1:
        bob = -16 * math.sin(t * 6.0 * 2 * math.pi) * (0.3 + 0.7 * d)     # 打ちおろしで体が少し浮く
        kk = math.sin(t * 2.1) + 0.5 * math.sin(t * 3.4 + 1.3); x = VP[0] + (800 - VP[0]) * d + (26 * math.sin(t * 1.3) + 120 * kk) * d; y = VP[1] - 10 + (455 - VP[1] + 10) * d + bob + (18 * math.sin(t * 0.9 + 1) - 40 * abs(kk)) * d
        kd = 2.1 * math.cos(t * 2.1) + 1.7 * math.cos(t * 3.4 + 1.3); sc_ = 1.55 * d + 0.02; al_ = min((1 - g) * 8, 1)     # kd＝横へ動く速さ（−が左）
        i = 0 if kd < -2.1 else (1 if kd > 2.1 else (2 if flap_cell(t) == 2 and abs(kd) < 1.2 else ([4, 6, 5, 6][int(t * 6.0 * 4) % 4] if -2.1 <= kd < -0.9 else -1)))
        if i < 0: bird(fr, Mo, so, x, y, sc_, t, alpha=al_, rot=-5 * kd)                                                  # まっすぐ：後ろから見た羽ばたき（少しだけかたむく）
        else: put(fr, SHISEI[i], Mo[0, 0] * x + Mo[0, 2], Mo[1, 1] * y + Mo[1, 2], sc_ * so * (0.8 if i < 2 else 0.95), alpha=al_, rot=(-4 * (kd + 2.1) if i == 0 else (-4 * (kd - 2.1) if i == 1 else -3 * kd)))   # 旋回（体をかたむける）・すべる・ななめ後ろ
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
