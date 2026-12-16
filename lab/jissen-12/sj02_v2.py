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
SPD = os.environ.get('SS_VSPEED', 'kimari')
os.environ.setdefault('SS_NARR', f'/tmp/narr_vv/sj01_{SPD}.json'); os.environ.setdefault('SS_AUDIO', f'/tmp/narr_vv/sj01_{SPD}.wav')
import sj01_v6 as V
from kumi import load, keyG, cells, put, ease, encode
from scipy.interpolate import PchipInterpolator
W, H, FPS = 1920, 1080, 30
AI = '/home/claude/notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/ai/'
DARK = (34, 22, 28)

N2 = json.load(open(f'/tmp/narr_vv/sj02_{SPD}.json'))['all']
LEAD2 = 0.15
M2 = {w: LEAD2 + v for w, v in N2['marks'].items()}
T2 = LEAD2 + N2['dur'] + 0.7
T0 = V.T_END

KIDS = cells(load(AI + 'sj02_kid_ude.png'), cols=3, rows=2)          # 腕を上げる6コマ（1＝下ろす … 6＝指さす）
MANS = cells(load(AI + 'sj02_man_kasige.png'), cols=3, rows=2)       # 首をかしげる6コマ（1＝まじめな顔 … 6＝あごに手）
KCELL, MCELL = (1536 / 3, 1024 / 2), None
KABE, KABE_A = keyG(load(AI + 'sj02_C_kabe.png')); SOTO = load(AI + 'sj02_C_soto.png')
HC = (833, 372); HR = 380

def sepia(fr, k):
    if k <= 0: return fr
    m = np.float32([[0.131, 0.534, 0.272], [0.168, 0.686, 0.349], [0.189, 0.769, 0.393]])
    return cv2.addWeighted(fr, 1 - 0.28 * k, cv2.transform(fr, m), 0.28 * k, 0)
def clamp01(x): return min(max(x, 0.0), 1.0)
def seg(t, a, b): return clamp01((t - a) / (b - a))
def smooth(u): return u * u * u * (u * (6 * u - 15) + 10)      # 始まりと終わりがやわらかい（ease より角がない）

# ---------------- 外（A）：sj01 のカメラから引く → 巣の穴へ飛びこむ ----------------
def hole_at(t): vx, vy, Z = V.view(t); return (V.HOLE[0] - vx) * Z, (V.HOLE[1] - vy) * Z, Z
h0, hm = hole_at(T0), hole_at(T0 - 0.2)
T_DIVE = M2['鳥のあとを'] - 0.1; T_IN = T_DIVE + 0.75            # 飛びこみ始め → 真っ暗
K = [(-0.2, *hm), (0.0, *h0), (1.7, 640, 300, 1.17), (T_DIVE, 660, 312, 1.20), (T_IN, 960, 560, 30.0)]
_t = [k[0] for k in K]; _x, _y = (PchipInterpolator(_t, [k[i] for k in K]) for i in (1, 2))
_z = PchipInterpolator(_t, [math.log(k[3]) for k in K])
def view_out(t):
    Z = math.exp(float(_z(min(t, _t[-1])))); sx, sy = float(_x(min(t, _t[-1]))), float(_y(min(t, _t[-1])))
    vx, vy = V.HOLE[0] - sx / Z, V.HOLE[1] - sy / Z
    if Z < 3: vx, vy = min(max(vx, 0), 1672 - W / Z), min(max(vy, 0), 941 - H / Z)
    return vx, vy, Z
KSC = 725 / KIDS[0][0].shape[0]                                     # 子どもの大きさ（1コマめの高さで決め、全コマ同じ）
def kid_frame(t):
    up = smooth(seg(t, M2['南の国へ'] - 0.3, M2['南の国へ'] + 0.3))           # 腕を上げる
    dn = smooth(seg(t, M2['答える'] + 0.35, M2['答える'] + 0.95))             # ゆっくり下ろす
    f = up * (1 - dn) * 5
    i = int(math.floor(f)); fr = f - i
    return i, (min(i + 1, 5), fr)
def outside(t):
    vx, vy, Z = view_out(t); TT = T0 + t
    fr = V.warp(V.FAR_W, vx, vy, Z, par=0.55)
    Hc = V.warp(V.HO_W, vx, vy, Z); Ac = V.warp(V.HA_W, vx, vy, Z)[..., None]
    fr = (Hc * Ac + fr * (1 - Ac)).astype(np.uint8)
    # 子ども：カメラが引く動きにつれて、手前（右下）に下からなめらかに入る。飛びこむときは下へ抜ける
    reveal = smooth(seg(t, LEAD2 - 0.05, 1.75))
    leave = smooth(seg(t, T_DIVE, T_DIVE + 0.55))
    lean = 6 * smooth(seg(t, M2['南の国へ'] - 0.3, M2['南の国へ'] + 0.3)) * (1 - smooth(seg(t, M2['答える'] + 0.35, M2['答える'] + 0.95)))
    breath = 3 * math.sin(t * 2.2)
    x = 1400; y = H + 20 + (1 - reveal) * 760 + leave * 900 + breath - lean
    sc = KSC * (1 + 0.04 * (1 - reveal) + 0.5 * leave)
    i, (j, fr_) = kid_frame(t)
    def draw(k, al):
        o, a, off = KIDS[k]
        put(fr, (o, a), x, y, sc, anchor=(KCELL[0] / 2 - off[0], KCELL[1] - off[1]), alpha=al)
    # 中割りのあいだは、となりのコマへ短く溶かす（6コマでも段々に見えないように）
    if fr_ < 0.3 or i == j: draw(i, 1.0)
    elif fr_ > 0.7: draw(j, 1.0)
    else: w = (fr_ - 0.3) / 0.4; draw(i, 1.0); draw(j, w)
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
    out = sys.argv[1] if len(sys.argv) > 1 else f'/tmp/sj02_v2_{SPD}_v.mp4'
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
