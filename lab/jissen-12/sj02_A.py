# sj02「昔の人が空の巣を見上げる」案A（肩ごし）— 作り手（2026-12-16）「AとC両方作って見比べたい」
# sj01 の冬の層をそのまま使い、sj01 の最後のカメラから続けて引く（つなぎ目でカメラが飛ばない）
# 言葉と画面
#   今なら           → カメラが巣の穴から引きはじめる
#   小学生でも       → 手前（右下）にランドセルの子どもの後ろ姿が下から入る
#   南の国へ         → 子どもが遠くの空を指さす
#   答える           → 指をおろして巣を見上げる
#   方法がなかった時代 → 同じ場所のまま、子どもが昔の村人に入れ替わり、画面の色が古い絵の色（セピア寄り）になる
#   これは           → 村人が首をかしげる
#   大まじめな謎でした → カメラが村人の横を抜けて巣の穴へ寄りこみ、穴の暗さへ（sj03 の湖の水の暗さへつなぐ）
import sys, os, math, json, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('SS_NARR', '/tmp/narr/marks_all.json')
import sj01_v6 as V
from kumi import load, cells, put, ease, encode
from scipy.interpolate import PchipInterpolator
W, H, FPS = 1920, 1080, 30
AI = '/home/claude/notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/ai/'

N2 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'marks_sj02.json')))['all']
LEAD2 = 0.15
M2 = {w: LEAD2 + v for w, v in N2.items()}
T2 = M2['_end'] + 0.75                       # sj02 の長さ
T0 = V.T_END                                 # sj01 の最後の時刻（ここから続ける）

# ---- 人物（2×2：子ども・子ども指さし・村人・村人かしげ） ----
HITO = cells(load(AI + 'sj02_A_hito.png'), cols=2, rows=2)
KID, KIDP, MAN, MANT = HITO

# ---- カメラ：sj01 の道の T0 の所から、引いて → 少しずつ流れて → 巣の穴へ寄りこむ ----
def hole_at(t):   # sj01 のカメラで、巣の穴が画面のどこに・どの大きさで映るか
    vx, vy, Z = V.view(t); return (V.HOLE[0] - vx) * Z, (V.HOLE[1] - vy) * Z, Z
h0 = hole_at(T0); hm = hole_at(T0 - 0.2)
K = [(-0.2, *hm), (0.0, *h0), (1.9, 640, 300, 1.17), (M2['これは'], 652, 306, 1.19),
     (M2['大まじめな'] + 0.1, 680, 320, 1.30), (T2 - 0.25, 960, 560, 26.0), (T2 + 0.5, 960, 560, 40.0)]
_t = [k[0] for k in K]; _x, _y = (PchipInterpolator(_t, [k[i] for k in K]) for i in (1, 2))
_z = PchipInterpolator(_t, [math.log(k[3]) for k in K])
def view2(t):
    Z = math.exp(float(_z(t))); sx, sy = float(_x(t)), float(_y(t))
    vx, vy = V.HOLE[0] - sx / Z, V.HOLE[1] - sy / Z
    if Z < 3: vx, vy = min(max(vx, 0), 1672 - W / Z), min(max(vy, 0), 941 - H / Z)
    return vx, vy, Z

def sepia(fr, k):
    if k <= 0: return fr
    m = np.float32([[0.131, 0.534, 0.272], [0.168, 0.686, 0.349], [0.189, 0.769, 0.393]])   # BGR のセピア
    s = cv2.transform(fr, m)
    return cv2.addWeighted(fr, 1 - 0.28 * k, s, 0.28 * k, 0)

T_ERA0, T_ERA1 = M2['方法が'] + 0.35, M2['時代'] + 0.15     # 子ども → 村人（時代が戻る）
def frame2(t):
    vx, vy, Z = view2(t); TT = T0 + t
    fr = V.warp(V.FAR_W, vx, vy, Z, par=0.55)
    Hc = V.warp(V.HO_W, vx, vy, Z); Ac = V.warp(V.HA_W, vx, vy, Z)[..., None]
    fr = (Hc * Ac + fr * (1 - Ac)).astype(np.uint8)
    # 人物：右下の手前。引くのに合わせて下から入り、寄りこむときは手前を下へ抜ける
    rise = ease(min(max((t - (M2['小学生でも'] - 0.35)) / 0.7, 0), 1))
    push = ease(min(max((t - (M2['大まじめな'] + 0.1)) / 0.9, 0), 1))
    era = ease(min(max((t - T_ERA0) / (T_ERA1 - T_ERA0), 0), 1))
    breath = 4 * math.sin(t * 2.1)
    def person(sp, sc, alpha, rot=0):
        o, a, off = sp; x = 1400; y = H + 20 + (1 - rise) * 520 + push * 700 + breath
        put(fr, (o, a), x, y, sc * (1 + 0.35 * push), anchor=(1448 / 4 - off[0], 1086 / 2 - off[1]), alpha=alpha, rot=rot)
    # しぐさは「切りかえ」（アニメのコマ替え）。重ねて溶かすと二重に見えるので使わない
    if era < 1:   # 子ども（指さし：南の国へ 〜 答える）
        pointing = (M2['南の国へ'] - 0.05) <= t < (M2['答える'] + 0.3)
        person(KIDP if pointing else KID, 1.45, 1 - era)
    if era > 0:   # 村人（これは〜 で首をかしげる）
        tilt = ease(min(max((t - M2['これは']) / 0.35, 0), 1))
        person(MANT if tilt > 0 else MAN, 1.65, era, rot=-3 * tilt)
    V.snow(fr, TT, 1.0)
    fr = sepia(fr, era)
    # 寄りこんだ先は巣の中の暗さ（sj03 の水の暗さへ）
    dk = ease(min(max((t - (T2 - 0.55)) / 0.5, 0), 1))
    if dk > 0: fr = cv2.addWeighted(fr, 1 - dk, np.full_like(fr, (34, 22, 28)), dk, 0)
    return fr

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/out/sj02_A.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame2(t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (255, 255, 255), 2)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else:
        def frame_mb(t, n=5):   # sj01 と同じ「動きのぶれ」（シャッター 1/120 秒。雪が筋になる）。つなぎ目で雪の見え方が変わらないように
            acc = None
            for i in range(n):
                f = frame2(t + i / (n - 1) / 120 - 1 / 240).astype(np.uint16); acc = f if acc is None else acc + f
            return (acc // n).astype(np.uint8)
        vo = out; encode(frame_mb, int(T2 * FPS), vo); print(vo, T2)
