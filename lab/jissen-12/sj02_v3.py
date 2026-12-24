# sj02「昔の人が空の巣を見上げる」3版（作り手・2026-12-16）
#   「小学生は画面上に貼られてる感がすごい強い。カメラの引きはもっと引き、画面の端から小学生が歩いてくる感じに。
#    巣の中に入っていくときは、ズームにつれて画面の端から切れていくのにつられて小学生が消えていくように」
#   → 子どもを「世界の中の人」にした：引いた背景（地面あり）の上を右のふちから歩いてきて立ち止まり、指さす。足もとに影。
#     飛びこみは普通のズームなので、子どもは画面のふちで自然に切れていく
#   声は遅い方（1.2）に決定。「大まじめ」は おおまじめ（辞書に追加）
# ---- ここから下は2版の説明 ----
# sj02「昔の人が空の巣を見上げる」2版：A と C を合わせる（作り手・2026-12-16）
#   「巣からカメラが引く → 小学生がヌルって出てきて、今のカクカクな感じじゃなくスムーズに手を上げて指す
#    → 巣の中に入り、大人の人が今のカクついてる感じではなく自然な動きで首を傾げて不思議がる」
# 声は VOICEVOX（青山龍星）。速さは SS_VSPEED＝kimari（決まりの 1.375）／yukkuri（1.2）。言葉の時刻はどちらでも同じ表で動く
# 言葉と画面
#   今なら〜小学生でも → カメラが巣の穴から引き、その動きにつれて手前の子どもが下からなめらかに入ってくる
#   南の国へ           → 子どもが腕をなめらかに上げて、遠くの空を指さす（中割り6コマ）
#   答える〜           → 腕をゆっくり下ろす
#   鳥のあとを         → カメラが子どもの横を抜けて巣の穴へ飛びこむ（暗くなる）
#   追いかける〜方法が → 巣の中から外を見る向きで明るくなる。色は古い絵の色（時代が戻った）
#   方法がなかった時代 → 穴の下から、昔の村人がゆっくりのぞきこむ
#   これは〜大まじめな → 村人が自然に首をかしげ、あごに手を当てる（中割り6コマ＋首の傾き）
#   謎でした           → 穴のまわりから暗く閉じる（sj03 の湖の水の暗さへ）
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
SPD = os.environ.get('SS_VSPEED', 'yukkuri')
os.environ.setdefault('SS_NARR', f'/tmp/narr_vv/sj01_{SPD}.json'); os.environ.setdefault('SS_AUDIO', f'/tmp/narr_vv/sj01_{SPD}.wav')
import sj01_v6 as V
from kumi import load, keyG, cells, put, ease, encode
from scipy.interpolate import PchipInterpolator
W, H, FPS = 1920, 1080, 30
AI = '/home/claude/notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/ai/'
DARK = (34, 22, 28)

N2 = json.load(open(f'/tmp/narr_vv/sj02_{SPD}.json'))['all']
LEAD2 = 0.35
M2 = {w: LEAD2 + v for w, v in N2['marks'].items()}
T2 = LEAD2 + N2['dur'] + 0.3
T0 = V.T_END

MANS = cells(load(AI + 'sj02_man_kasige.png'), cols=3, rows=2)       # 首をかしげる6コマ（1＝まじめな顔 … 6＝あごに手）
KABE, KABE_A = keyG(load(AI + 'sj02_C_kabe.png')); SOTO = load(AI + 'sj02_C_soto.png')
HC = (833, 372); HR = 380

def sepia(fr, k):
    if k <= 0: return fr
    m = np.float32([[0.131, 0.534, 0.272], [0.168, 0.686, 0.349], [0.189, 0.769, 0.393]])
    return cv2.addWeighted(fr, 1 - 0.28 * k, cv2.transform(fr, m), 0.28 * k, 0)
def clamp01(x): return min(max(x, 0.0), 1.0)
def seg(t, a, b): return clamp01((t - a) / (b - a))
def smooth(u): return u * u * u * (u * (6 * u - 15) + 10)      # 始まりと終わりがやわらかい（ease より角がない）

# ---------------- 外：sj01 のカメラから大きく引く → 子どもが右のふちから歩いてくる → 巣の穴へ飛びこむ ----------------
# 引いた絵（sj02_hiki.png）は、sj01 の絵（寄りの絵）の 0.370 倍が (145.8, 181.2) に入っている（巣の形を重ねて測った。一致 0.93）
WIDE = load(AI + 'sj02_hiki.png'); WS, WO = 0.370, (145.8, 181.2)
WALK = cells(load(AI + 'sj02_kid_aruki.png'), cols=4, rows=2)       # 歩きの1周期8コマ（左へ歩く）
STAND = cells(load(AI + 'sj02_kid_tatsu.png'), cols=4, rows=2)      # 立ち止まる→見上げる→腕を上げて指さす→話す→背伸び
WCELL = (1774 / 4, 887 / 2)
def hole_at(t): vx, vy, Z = V.view(t); return (V.HOLE[0] - vx) * Z, (V.HOLE[1] - vy) * Z, Z
h0, hm = hole_at(T0), hole_at(T0 - 0.2)
T_DIVE = M2['鳥のあとを'] - 0.1; T_IN = T_DIVE + 0.9
HW = (V.HOLE[0] * WS + WO[0], V.HOLE[1] * WS + WO[1])               # 巣の穴（引いた絵の座標）
def key_w(Zw, vwx, vwy): return ((HW[0] - vwx) * Zw, (HW[1] - vwy) * Zw, Zw * WS)   # 引いた絵の見え方 → 穴の画面位置と寄りの絵での拡大
T_PULL = 1.0
K = [(-0.2, *hm), (0.0, *h0), (T_PULL, *key_w(1.20, 0, 41)), (T_DIVE, *key_w(1.235, 0, 64)), (T_IN, 960, 560, 30.0)]
_t = [k[0] for k in K]; _x, _y = (PchipInterpolator(_t, [k[i] for k in K]) for i in (1, 2))
_z = PchipInterpolator(_t, [math.log(k[3]) for k in K])
def view_out(t):
    """寄りの絵の座標でのカメラ (vx, vy, Zc)。引いた絵では vw = WO + WS*v, Zw = Zc/WS"""
    tt = min(t, _t[-1]); Z = math.exp(float(_z(tt))); sx, sy = float(_x(tt)), float(_y(tt))
    vx, vy = V.HOLE[0] - sx / Z, V.HOLE[1] - sy / Z
    Zw = Z / WS; vwx, vwy = WO[0] + WS * vx, WO[1] + WS * vy
    vwx = min(max(vwx, 0), 1672 - W / Zw); vwy = min(max(vwy, 0), 941 - H / Zw)       # 引いた絵の外は写さない
    return (vwx - WO[0]) / WS, (vwy - WO[1]) / WS, Z
def warp0(img, vx, vy, Z):   # 絵の外は透明（0）
    return cv2.warpAffine(img, np.array([[Z, 0, -vx * Z], [0, Z, -vy * Z]], np.float32), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
# 寄りの絵の家の層：ふちを 70px ぼかして、引いた絵へなじませる
_f = np.ones((941, 1672), np.float32)
for i in range(70):
    k = (i + 1) / 70; _f[i, :] = np.minimum(_f[i, :], k); _f[940 - i, :] = np.minimum(_f[940 - i, :], k); _f[:, i] = np.minimum(_f[:, i], k); _f[:, 1671 - i] = np.minimum(_f[:, 1671 - i], k)
HA_F = (V.HA_W * _f).astype(np.float32)

# 子ども：引いた絵の地面の上を歩く（世界の中にいる。カメラが寄れば画面のふちで切れていく）
GROUND = 868; KH = 300 / 399                                         # 足の高さ（引いた絵のy）・大きさ（身長 約300px＝巣までの高さの半分強）
SPEEDW = 330                                                         # 歩く速さ（引いた絵の px/秒。1 m≒236px とみて 約1.4 m/秒）
STRIDE = 250                                                         # 歩き1周期（2歩）で進む距離。足がすべらないよう、コマの進みを距離に合わせる
X_STOP = 1120
# 止まり方（作り手・2026-12-16「歩いてるところから止まるのがいきなりですごい不自然」）
#   歩き（一定の速さ）→ T_A から「止まる中割り」8コマ：前半4コマ（歩幅が小さくなる・足をそろえる）のあいだに速さが 0 へ、
#   後半4コマ（沈む→起きる→見上げる）はその場で。そのあと立ち姿のシートへ
T_HALT = M2['南の国に'] - 0.35; DEC = 0.55; T_A = T_HALT - DEC; SETTLE = 0.5; T_STOP = T_HALT + SETTLE
X_A = X_STOP + SPEEDW * DEC / 2
STOPS = cells(load(AI + 'sj02_kid_tomaru.png'), cols=4, rows=2)
def kid_x(t):
    if t >= T_HALT: return X_STOP
    if t >= T_A: u = T_HALT - t; return X_STOP + SPEEDW * (u * u) / (2 * DEC)        # 一定の減速で、速さ 0 になって止まる
    return X_A + SPEEDW * (T_A - t)
def kid(fr, t, vwx, vwy, Zw):
    x = kid_x(t); sx, sy = (x - vwx) * Zw, (GROUND - vwy) * Zw; sc = KH * Zw
    if sx - 200 * sc > W or sy - 420 * sc > H: return
    sh = np.zeros((H, W), np.float32); cv2.ellipse(sh, (int(sx), int(sy)), (int(95 * sc), int(17 * sc)), 0, 0, 360, 0.30, -1, cv2.LINE_AA)
    sh = cv2.GaussianBlur(sh, (0, 0), 4)[..., None]; fr[:] = (fr * (1 - sh) + np.array((150, 120, 130), np.float32) * sh).astype(np.uint8)
    def draw(sp, al=1.0):
        o, a, off = sp
        o = cv2.addWeighted(o, 0.88, np.full_like(o, (215, 190, 195)), 0.12, 0)
        put(fr, (o, a), sx, sy, sc, anchor=(WCELL[0] / 2 - off[0], 420 - off[1]), alpha=al)
    def seq(sheet, f, n=None):
        n = n or len(sheet); i = int(math.floor(f)); r = f - i; j = min(i + 1, n - 1); i = min(i, n - 1)
        if r < 0.3 or i == j: draw(sheet[i])
        elif r > 0.7: draw(sheet[j])
        else: draw(sheet[i]); draw(sheet[j], (r - 0.3) / 0.4)
    if t < T_A:
        # 歩き：コマは進んだ距離に合わせる。T_A でちょうど1周期が終わる（次が「右足が前に着地」）ようにそろえる
        draw(WALK[(-int(math.ceil((x - X_A) / STRIDE * 8))) % 8])
    elif t < T_STOP:
        f = 4 * (t - T_A) / DEC if t < T_HALT else 4 + 3.999 * (t - T_HALT) / SETTLE
        seq(STOPS, min(f, 7.0))
    else:
        # 立ち姿のシートは 6コマめまで（7・8コマめは目と口が見えるので使わない。作り手「見えないままでいい」）
        up = smooth(seg(t, M2['南の国に'] + 0.2, M2['南の国に'] + 0.85))                  # 腕を上げて指さす（1→6コマめ）
        dn = smooth(seg(t, M2['答える'] + 0.5, M2['答える'] + 1.1))                      # 腕を下ろす
        seq(STAND, 5 * up * (1 - dn), n=6)
_rs = np.random.RandomState(12); YUKI = [(_rs.uniform(0, 1), _rs.uniform(0, 1), _rs.uniform(-1.6, 3.2), _rs.uniform(0, 6.28), _rs.uniform(0.75, 1.3)) for _ in range(1500)]   # 横・縦・奥行き（0＝巣の所。＋はカメラ側）・ゆれ・大きさ
def snow_w(dst, TT, vx, vy, Z):
    """外の雪（作り手・12月25日「カメラと一緒に動く」「現実と同じような大きさの規模感で、引いたときにもまんべんなく」）
    雪を、奥行きのある場所にばらまく。カメラは後ろへ下がる（Z が小さくなる＝遠ざかる）。カメラより手前に来た雪だけが見え、近い雪ほど大きく・速く動く。
    大きさ：引いた絵の子ども（身長 約450px＝1.2m）に合わせて、子どもの所で直径 約3px（＝8ミリのぼたん雪）。巣に寄った絵では巣の所で直径 約10px、レンズのすぐ前の雪はもっと大きくぼやける。
    落ちる速さは、見やすいように本物よりゆっくり（要確認：本物は1秒に1mほど）"""
    vx0, vy0, Z0 = view_out(0.0); u = TT - V.T_W0; D = Z0 / Z; lay = np.zeros((H, W), np.float32); L = 2600.0
    ccx = (vx + W / 2 / Z - vx0 - W / 2 / Z0) * Z0; ccy = (vy + H / 2 / Z - vy0 - H / 2 / Z0) * Z0      # カメラのまん中が動いたぶん（巣の所の px）
    for x0, y0, z, ph, sz in YUKI:
        dz = D - z
        if dz < 0.07: continue                                                      # カメラより後ろ・レンズに近すぎる雪は見えない
        m = 1.0 / dz; r = 5.0 * sz * m
        if r < 0.45: continue
        wx = x0 * L + 26 * math.sin(u * 1.1 + ph) + 30 * u; wy = y0 * L + 330 * u * (0.8 + 0.4 * sz)
        bx = W / 2 + ((wx - ccx) % L - L / 2) * m; by = H / 2 + ((wy - ccy) % L - L / 2) * m; per = L * m; br = min(0.95, 0.5 + 0.5 * min(r / 3.0, 1)) * (1.0 if r < 9 else 9.0 / r)
        i0 = int(math.floor((-12 - bx) / per)); j0 = int(math.floor((-12 - by) / per)); ni = int((W + 24) / per) + 2; nj = int((H + 24) / per) + 2
        if ni * nj > 60: continue
        for i in range(i0, i0 + ni):
            for j in range(j0, j0 + nj):
                X, Y = bx + i * per, by + j * per
                if -12 < X < W + 12 and -12 < Y < H + 12: cv2.circle(lay, (int(X), int(Y)), max(int(round(min(r, 22))), 1), br if r >= 1 else br * r, -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 1.3)
    dst[:] = (dst * (1 - lay[..., None]) + np.array((252, 248, 246)) * lay[..., None]).astype(np.uint8)
def outside(t):
    vx, vy, Z = view_out(t); TT = T0 + t; Zw = Z / WS; vwx, vwy = WO[0] + WS * vx, WO[1] + WS * vy
    fr = cv2.warpAffine(WIDE, np.array([[Zw, 0, -vwx * Zw], [0, Zw, -vwy * Zw]], np.float32), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    kf = 1 - smooth(seg(t, 0.0, 0.4))                                 # sj01 の奥の層（空）から、引いた絵の空へ
    if kf > 0: fr = cv2.addWeighted(V.warp(V.FAR_W, vx, vy, Z, par=0.55), kf, fr, 1 - kf, 0)
    kh = smooth(seg(Z, 0.62, 1.12))                                   # 寄っているあいだは sj01 の家の層（くっきり）。引くと引いた絵に入れかわる
    if kh > 0:
        Hc = warp0(V.HO_W, vx, vy, Z); Ac = ((warp0(V.HA_W, vx, vy, Z) * (1 - kh) * 0 + (warp0(HA_F, vx, vy, Z) * (1 - kh) + warp0(V.HA_W, vx, vy, Z) * kh)) * kh)[..., None]   # ふちのぼかしは、引いた絵に入れかわる途中だけ
        fr = (Hc * Ac + fr * (1 - Ac)).astype(np.uint8)
    kid(fr, t, vwx, vwy, Zw)
    snow_w(fr, TT, vx, vy, Z)
    dk = smooth(seg(t, T_IN - 0.35, T_IN))
    return cv2.addWeighted(fr, 1 - dk, np.full_like(fr, DARK), dk, 0) if dk > 0 else fr

# ---------------- 中（C）：巣の中から外を見る。昔の村人 ----------------
T_LIGHT = T_IN + 0.05
KC = [(T_LIGHT, 1.32), (T_LIGHT + 1.1, 1.17), (M2['大まじめな'], 1.19), (T2 + 0.3, 1.29)]
_cz = PchipInterpolator([k[0] for k in KC], [k[1] for k in KC])
def cam_in(t):
    Z = float(_cz(min(max(t, KC[0][0]), KC[-1][0])))
    vx, vy = HC[0] - (W / 2) / Z, HC[1] - (H / 2) / Z
    return min(max(vx, 0), 1672 - W / Z), min(max(vy, 0), 941 - H / Z), Z
def scr(vx, vy, Z, x, y): return (x - vx) * Z, (y - vy) * Z
def wp(img, vx, vy, Z):
    return cv2.warpAffine(img, np.array([[Z, 0, -vx * Z], [0, Z, -vy * Z]], np.float32), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def wp_far(img, vx, vy, Z, par=0.5):
    Sx, Sy = scr(vx, vy, Z, *HC); Zp = 1.17 + (Z - 1.17) * par
    return cv2.warpAffine(img, np.array([[Zp, 0, Sx - HC[0] * Zp], [0, Zp, Sy - HC[1] * Zp]], np.float32), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
srng = np.random.RandomState(5)
FLAKES = [(srng.uniform(0, 1), srng.uniform(0, 1), d, srng.uniform(0, 6.28)) for d in (0, 1) for _ in range((90, 40)[d])]
def snow_out(dst, t):
    lay = np.zeros((H, W), np.float32)
    for x0, y0, d, ph in FLAKES:
        r, v, a = (2.2, 60, 12) if d == 0 else (4.5, 120, 22)
        y = (y0 * (H + 40) + v * (t + 6)) % (H + 40) - 20; x = (x0 * W + a * math.sin(t * 1.1 + ph) + 12 * t) % W
        cv2.circle(lay, (int(x), int(y)), int(r), (0.6, 0.9)[d], -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 1.0)
    dst[:] = (dst * (1 - lay[..., None]) + np.array((252, 248, 246)) * lay[..., None]).astype(np.uint8)
MSC = 1.75 * HR / MANS[0][0].shape[0]; MCELL = (1536 / 3, 1024 / 2)
def inside(t):
    vx, vy, Z = cam_in(t)
    fr = wp_far(SOTO, vx, vy, Z); snow_out(fr, t)
    rise = smooth(seg(t, M2['できなかった'] - 0.2, M2['できなかった'] + 0.7))            # 穴の下からゆっくりのぞきこむ
    tl = smooth(seg(t, M2['これは'] - 0.15, M2['これは'] + 0.85))           # 首をかしげて、あごに手
    f = tl * 5; i = int(math.floor(f)); fr_ = f - i; j = min(i + 1, 5)
    bob = 4 * math.sin(t * 2.0) + 2 * math.sin(t * 3.3)
    hx = HC[0] + 8 * tl; hy = HC[1] + HR * 1.05 + (1 - rise) * 560 + bob
    x, y = scr(vx, vy, Z, hx, hy)
    rot = -3.5 * tl + 0.6 * math.sin(t * 1.3)                             # 中割りの上に、首の傾きを足す（止まって見えないように）
    def draw(k, al):
        o, a, off = MANS[k]
        put(fr, (o, a), x, y, MSC * Z, anchor=(MCELL[0] / 2 - off[0], MCELL[1] - off[1]), alpha=al, rot=rot)
    if fr_ < 0.3 or i == j: draw(i, 1.0)
    elif fr_ > 0.7: draw(j, 1.0)
    else: draw(i, 1.0); draw(j, (fr_ - 0.3) / 0.4)
    Kc = wp(KABE, vx, vy, Z); Ka = wp(KABE_A, vx, vy, Z)[..., None]
    fr = (Kc * Ka + fr * (1 - Ka)).astype(np.uint8)
    fr = sepia(fr, 1.0)
    # 終わり：穴のまわりから暗く小さく閉じる（作り手「大まじめな〜のあとに小さくなっていくのは別にいい」。前座は別の場面 zenza.py）
    ir = smooth(seg(t, M2['謎でした'] + 0.25, T2))
    if ir > 0:
        rad = (1 - ir) * 1250; m = np.zeros((H, W), np.float32); Sx, Sy = scr(vx, vy, Z, *HC)
        if rad > 1: cv2.circle(m, (int(Sx), int(Sy)), int(rad), 1.0, -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]
        fr = (fr * m + np.array(DARK, np.float32) * (1 - m)).astype(np.uint8)
    k = smooth(seg(t, T_LIGHT, T_LIGHT + 0.35))
    return cv2.addWeighted(np.full_like(fr, DARK), 1 - k, fr, k, 0) if k < 1 else fr

def frame2(t): return outside(t) if t < T_LIGHT else inside(t)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else f'/tmp/sj02_v3_{SPD}_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame2(t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (255, 255, 255), 2)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else:
        def frame_mb(t, n=5):
            acc = None
            for i in range(n):
                f = frame2(t + i / (n - 1) / 120 - 1 / 240).astype(np.uint16); acc = f if acc is None else acc + f
            return (acc // n).astype(np.uint8)
        encode(frame_mb, int(T2 * FPS), out); print(out, T2, {k: round(v, 2) for k, v in M2.items()})
