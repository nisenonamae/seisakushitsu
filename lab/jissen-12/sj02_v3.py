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
LEAD2 = 0.7
M2 = {w: LEAD2 + v for w, v in N2['marks'].items()}
NZ = json.load(open(f'/tmp/narr_vv/zenza_{SPD}.json'))['all']       # 前座の語り「昔の人たちは、ツバメがどこへ消えたのか、あれこれ考えました。」
TZ0 = LEAD2 + N2['dur'] + 0.4                                         # 前座の語りの頭
ZM = {w: TZ0 + v for w, v in NZ['marks'].items()}
T_GROW = TZ0 + NZ['dur'] + 0.25                                       # 1つめの雲が広がりはじめる
T2 = T_GROW + 0.9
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
T_HALT = M2['南の国へ'] - 0.35; DEC = 0.55; T_A = T_HALT - DEC; SETTLE = 0.5; T_STOP = T_HALT + SETTLE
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
        up = smooth(seg(t, M2['南の国へ'] + 0.2, M2['南の国へ'] + 0.85))                  # 腕を上げて指さす（1→6コマめ）
        dn = smooth(seg(t, M2['答える'] + 0.5, M2['答える'] + 1.1))                      # 腕を下ろす
        seq(STAND, 5 * up * (1 - dn), n=6)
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
    V.snow(fr, TT, 1.0)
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
import fuda, sj03 as _N
_sv = _N._FUDA; _N._FUDA = None; NEXT0 = _N.frame(0.0); _N._FUDA = _sv            # 次の場面の最初の絵（札なし）
_tn = load(AI + 'setsu_tsuki_nezumi.png'); PIC_TSUKI = _N.kuusou(np.ascontiguousarray(_tn[20:450, 100:830])); PIC_NEZUMI = _N.kuusou(np.ascontiguousarray(_tn[250:735, 846:1672]))
_N_K = np.zeros(1)
TAG0 = fuda.make('昔の人が考えた説', style='mizu')
CLOUDS = [(310, 470, ZM['ツバメが'] - 0.05, NEXT0), (1610, 360, ZM['消えたのか'] - 0.05, PIC_TSUKI), (1590, 800, ZM['あれこれ'] - 0.05, PIC_NEZUMI)]
MSC = 1.75 * HR / MANS[0][0].shape[0]; MCELL = (1536 / 3, 1024 / 2)
def inside(t):
    vx, vy, Z = cam_in(t)
    fr = wp_far(SOTO, vx, vy, Z); snow_out(fr, t)
    rise = smooth(seg(t, M2['方法が'] - 0.2, M2['方法が'] + 0.7))            # 穴の下からゆっくりのぞきこむ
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
    # 前座（6版・作り手 2026-12-16「いきなり〜という説、ではなく前座。その場面がちゃんと必要」）
    #   昔の人たちは → 上に札「昔の人が考えた説」／ツバメが → 雲① 湖／消えたのか → 雲② 月／あれこれ → 雲③ ネズミ／考えました → 3つがゆれる → 雲①が広がって sj03 へ
    if t > TZ0 - 0.1:
        fr = fuda.put(fr, TAG0, t, t0=ZM['昔の人たちは'] + 0.05)
        hx, hy = scr(vx, vy, Z, HC[0] + 40, HC[1] - 190)                       # 村人の頭の上
        g = smooth(seg(t, T_GROW, T2))
        for i in (1, 2, 0):                                                    # 雲①を最後に描く（広がるとき、ほかの雲の上にかぶさる）
            tx, ty, t0, pic = CLOUDS[i]
            u = seg(t, t0, t0 + 0.45)
            if u <= 0: continue
            pop = 1 - (1 - u) ** 3 + 0.12 * math.sin(u * math.pi) * (1 - u)     # はずんで出る
            wob = 1 + 0.035 * math.sin((t - ZM['考えました']) * 9 + i * 2) * seg(t, ZM['考えました'], ZM['考えました'] + 0.2) * (1 - g)
            sc = 0.92 * pop * wob; cx, cy = tx, ty + 7 * math.sin(t * 1.7 + i * 2.1)
            if i == 0 and g > 0: sc = 0.92 + 11.0 * g ** 2.0; k = min(g * 1.5, 1); cx += (W / 2 - cx) * k; cy += (H / 2 - cy) * k
            elif g > 0: pass
            # 頭から雲へ、小さな丸が2つ
            for j, f_ in enumerate((0.28, 0.6)):
                if u > j * 0.3 and not (i == 0 and g > 0.2):
                    cv2.circle(fr, (int(hx + (tx - hx) * f_), int(hy + (ty - hy) * f_ - 30 * math.sin(f_ * math.pi))), int((9 + 9 * j) * min(pop, 1)), (244, 247, 250), -1, cv2.LINE_AA)
            def cloud(scale):
                m = np.zeros((H, W), np.uint8)
                for dx, dy, r in ((-150, 20, 120), (-40, -50, 150), (110, -30, 135), (190, 40, 105), (40, 60, 140), (-90, 70, 110)):
                    cv2.circle(m, (int(cx + dx * scale), int(cy + dy * scale)), max(int(r * scale), 1), 255, -1, cv2.LINE_AA)
                return m.astype(np.float32)[..., None] / 255
            wa = cloud(sc); fr = (fr * (1 - wa) + np.array((244, 247, 250), np.float32) * wa).astype(np.uint8)
            kk = min(sc * 600 / W, 1.0) if i == 0 else sc * 600 / pic.shape[1]  # 中の絵：雲の幅に合わせる（雲①は最後に画面いっぱい）
            Mi = np.array([[kk, 0, cx + 15 * sc - pic.shape[1] / 2 * kk], [0, kk, cy + 10 * sc - pic.shape[0] / 2 * kk]], np.float32)
            inner_pic = cv2.warpAffine(pic, Mi, (W, H), flags=cv2.INTER_AREA if kk < 0.6 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            ia = cloud(sc * 0.9); fr = (fr * (1 - ia) + inner_pic.astype(np.float32) * ia).astype(np.uint8)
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
