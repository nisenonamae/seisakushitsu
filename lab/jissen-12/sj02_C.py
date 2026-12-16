# sj02「昔の人が空の巣を見上げる」案C（巣の中から）— 作り手（2026-12-16）「AとC両方作って見比べたい」
# sj01 の最後のカメラのまま巣の穴へ寄りこみ、暗くなったら巣の中から外を見る向きになる
# 言葉と画面
#   今なら           → 寄りこんだ暗さから、巣の中の景色が明るくなる（穴の向こうに雪の空）
#   小学生でも       → 穴の下から、子どもの顔がのぞきこむ
#   南の国へ         → 子どもが人差し指を立てて得意げに説明する
#   答える           → 元の顔にもどる
#   方法がなかった時代 → 同じ穴のまま、子どもが昔の村人に入れ替わり、画面の色が古い絵の色（セピア寄り）になる
#   これは           → 村人があごに手を当てて首をかしげる
#   大まじめな謎でした → ゆっくり寄り、最後は穴のまわりから暗くなって閉じる（sj03 の湖の水の暗さへつなぐ）
import sys, os, math, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('SS_NARR', '/tmp/narr/marks_all.json')
import sj01_v6 as V
from kumi import load, keyG, cells, put, ease, encode
from scipy.interpolate import PchipInterpolator
from sj02_A import sepia
W, H, FPS = 1920, 1080, 30
AI = '/home/claude/notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/ai/'

N2 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'marks_sj02.json')))['all']
LEAD2 = 0.3
M2 = {w: LEAD2 + v for w, v in N2.items()}
T2 = M2['_end'] + 0.75
T0 = V.T_END

KABE, KABE_A = keyG(load(AI + 'sj02_C_kabe.png'))
SOTO = load(AI + 'sj02_C_soto.png')
KAO = cells(load(AI + 'sj02_C_kao.png'), cols=2, rows=2)
KID, KIDP, MAN, MANT = KAO
HC = (833, 372); HR = 380                      # 穴のまん中と半径（巣の壁の層の座標）
DARK = (34, 22, 28)

# ---- つなぎ：sj01 のカメラのまま巣の穴へ寄りこむ ----
def hole_at(t): vx, vy, Z = V.view(t); return (V.HOLE[0] - vx) * Z, (V.HOLE[1] - vy) * Z, Z
h0, hm = hole_at(T0), hole_at(T0 - 0.2)
KI = [(-0.2, *hm), (0.0, *h0), (0.42, 960, 560, 30.0)]
_ti = [k[0] for k in KI]; _ix, _iy = (PchipInterpolator(_ti, [k[i] for k in KI]) for i in (1, 2))
_iz = PchipInterpolator(_ti, [math.log(k[3]) for k in KI])
def into_hole(t):
    Z = math.exp(float(_iz(t))); sx, sy = float(_ix(t)), float(_iy(t))
    vx, vy = V.HOLE[0] - sx / Z, V.HOLE[1] - sy / Z
    fr = V.warp(V.FAR_W, vx, vy, Z, par=0.55)
    Hc = V.warp(V.HO_W, vx, vy, Z); Ac = V.warp(V.HA_W, vx, vy, Z)[..., None]
    fr = (Hc * Ac + fr * (1 - Ac)).astype(np.uint8); V.snow(fr, T0 + t, 1.0)
    dk = ease(min(max((t - 0.12) / 0.28, 0), 1))
    return cv2.addWeighted(fr, 1 - dk, np.full_like(fr, DARK), dk, 0)

# ---- 巣の中のカメラ：穴を画面のまん中に。入った直後は少し寄っていて、落ち着くように引く → 最後にゆっくり寄る ----
KC = [(0.3, 1.34), (1.3, 1.17), (M2['大まじめな'], 1.19), (T2 + 0.3, 1.30)]
_cz = PchipInterpolator([k[0] for k in KC], [k[1] for k in KC])
def cam(t):
    Z = float(_cz(min(max(t, KC[0][0]), KC[-1][0])))
    vx, vy = HC[0] - (W / 2) / Z, HC[1] - (H / 2) / Z
    vx = min(max(vx, 0), 1672 - W / Z); vy = min(max(vy, 0), 941 - H / Z)   # 絵の外を写さない（穴は絵の上のふちに近い）
    return vx, vy, Z
def scr(vx, vy, Z, x, y): return (x - vx) * Z, (y - vy) * Z
def wp(img, vx, vy, Z):
    M = np.array([[Z, 0, -vx * Z], [0, Z, -vy * Z]], np.float32)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def wp_far(img, vx, vy, Z, par=0.5):
    # 外の景色は遠いので、寄っても大きさの変わり方が小さい（穴のまん中を軸に）
    Sx, Sy = scr(vx, vy, Z, *HC); Zp = 1.17 + (Z - 1.17) * par
    M = np.array([[Zp, 0, Sx - HC[0] * Zp], [0, Zp, Sy - HC[1] * Zp]], np.float32)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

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

T_ERA0, T_ERA1 = M2['方法が'] + 0.35, M2['時代'] + 0.15
def inside(t):
    vx, vy, Z = cam(t)
    fr = wp_far(SOTO, vx, vy, Z); snow_out(fr, t)
    # 顔：穴の下から上がってのぞきこむ。少し息をする
    rise = ease(min(max((t - (M2['小学生でも'] - 0.35)) / 0.5, 0), 1))
    era = ease(min(max((t - T_ERA0) / (T_ERA1 - T_ERA0), 0), 1))
    def face(sp, sc, alpha, bob=0):
        o, a, off = sp
        hx, hy = HC[0], HC[1] + HR * 1.05 + (1 - rise) * 520 + bob
        x, y = scr(vx, vy, Z, hx, hy)
        put(fr, (o, a), x, y, sc * Z, anchor=(1448 / 4 - off[0], 1086 / 2 - off[1]), alpha=alpha)
    bob = 5 * math.sin(t * 2.3)
    sck = 1.6 * HR / max(KID[0].shape[0], 1); scm = 1.75 * HR / max(MAN[0].shape[0], 1)
    if era < 1:
        pointing = (M2['南の国へ'] - 0.05) <= t < (M2['答える'] + 0.3)
        face(KIDP if pointing else KID, sck, 1 - era, bob)
    if era > 0:
        face(MANT if t >= M2['これは'] else MAN, scm, era, bob)
    Kc = wp(KABE, vx, vy, Z); Ka = wp(KABE_A, vx, vy, Z)[..., None]
    fr = (Kc * Ka + fr * (1 - Ka)).astype(np.uint8)
    fr = sepia(fr, era)
    # 最後：穴のまわりから暗くなって閉じる（アイリス）
    ir = ease(min(max((t - (M2['謎でした'] + 0.15)) / (T2 - M2['謎でした'] - 0.15), 0), 1))
    if ir > 0:
        rad = (1 - ir) * 1250; m = np.zeros((H, W), np.float32)
        Sx, Sy = scr(vx, vy, Z, *HC)
        if rad > 1: cv2.circle(m, (int(Sx), int(Sy)), int(rad), 1.0, -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]
        fr = (fr * m + np.array(DARK, np.float32) * (1 - m)).astype(np.uint8)
    return fr

def frame2(t):
    if t < 0.42: return into_hole(t)
    fr = inside(t)
    k = ease(min(max((t - 0.42) / 0.3, 0), 1))       # 暗さから巣の中が明るくなる
    return cv2.addWeighted(np.full_like(fr, DARK), 1 - k, fr, k, 0) if k < 1 else fr

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/out/sj02_C.mp4'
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
        encode(frame_mb, int(T2 * FPS), out); print(out, T2)
