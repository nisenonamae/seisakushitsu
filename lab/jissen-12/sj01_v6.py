# sj01「軒先の巣が空になる」6版：カメラを1本のなめらかな道にした（切りかえで飛ばない）
# ---- ここから下は5版の説明 ----
# sj01「軒先の巣が空になる」5版：語りを一続きで読ませ（阿井田 茂・Calm）、声を仕上げる（narr2.py）。言葉の時刻は一続きの声から測る
# ---- ここから下は4版の説明 ----
# sj01「軒先の巣が空になる」4版：語り（AivisSpeech・阿井田 茂）と字幕に、画面の出来事を合わせる
#   作り手（2026-12-16）「喋ってる音声と画面がリンクしてる、それがめっちゃ大事。冬に暗転した時にちゃんと冬になったと言う」
#   語りの言葉が始まる時刻（narr.py で測る）＝ M[...] に、画面の出来事を1つずつ結びつける（下の「言葉と画面」の表）
# ---- ここから下は3版の説明 ----
# sj01「軒先の巣が空になる」3版：飛ぶ速さを現実のツバメに合わせる
#   作り手（2026-12-16）「唯一、飛んだり飛び立ったりする速度だけ違和感。現実の速度を調べてそれでやってみて。速すぎたら調整する」
#   調べた値（出典は 記録.md）：飛ぶ速さ 4〜14 m/s（羽ばたきの回数がいちばん少ないのは 約9 m/s）、羽ばたき 7.0〜9.0 回/秒、
#   体長 約18 cm（尾の飾り羽こみ）・翼開長 32〜34 cm。速い所では羽ばたきの途中で翼を止める（はばたき滑空）
#   → 画面の大きさに直すと、2版は現実の約 1/7 の速さだった（羽ばたきは現実に近かったので「羽ばたくのに進まない」に見えた）
#   SPEED（環境変数 SS_SPEED）で全体の速さを何倍にもできる。作り手が「速すぎる」と感じたら 0.7 などにする
# ---- ここから下は2版の説明 ----
# sj01「軒先の巣が空になる」2版
# 1版への作り手の指摘（2026-12-16）：「羽ばたいてるのに全然進んでいない」「接地面がおかしい」「飛び始めが遅い」
# 直したこと
#  - 飛ぶ動きを「道すじ（なめらかな曲線）＋速さ（秒あたりの距離）」で作る。羽ばたきの回数は速さに合わせ、
#    羽ばたく区間と滑空の区間を交互にする（ツバメは羽ばたき→すべる、をくり返す）。体の向きは進む向きに合わせる
#  - 足の位置を正しく取る（1版は尾の先を足と思っていた）。止まる場所は巣のふちの線に合わせ、足もとに小さな影
#  - 飛び立ちは、かがむ（2コマ）→ 落ちるように飛び出す（すぐ速い）→ 力強く羽ばたいて上がる
#  - シートごとの鳥の大きさのずれをそろえる（しぐさのシートは約9%大きかった）
import sys, math, numpy as np, cv2, subprocess
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
from kumi import *
from tsubame import eye, feet

W, H = 1920, 1080; FPS = 30
import os
SPEED = float(os.environ.get('SS_SPEED', '1.0'))
PXM = 270 / 0.18      # シートの1コマでツバメ（くちばし〜尾の先）は約270px＝18 cm → 1 m ＝ 1500 px（シートの大きさで）
FAR, FAR_M = load('sj01_far.png'), load('sj01_far_asa.png')
HO, HA = keyG(load('sj01_house.png')); HO_M, HA_M = keyG(load('sj01_house_asa.png'))
FL, PO, LD, ID = [cells(load('sj01_%s.png' % n)) for n in ('flap', 'poses', 'land', 'idle')]
LF = cells(load('sj01_leaf.png'))   # 落ち葉（回りながら落ちる12コマ）
# シートごとの大きさをそろえる倍率（のどの橙の面積から。止まる＝1）
K = {'FL': 1.04 * 29 / 33, 'PO': 1.05 * 1.04 * 29 / 33, 'LD': 1.0, 'ID': 33 / 36}
K['FL'] = 29 / 33 * 29 / 27.8; K['PO'] = K['FL'] * 27.8 / 26.5

def centre(sp): o, a, off = sp; return (off[0] + o.shape[1] / 2, off[1] + o.shape[0] / 2)
def draw(dst, sp, pv, x, y, sc, rot=0, flip=False, alpha=1.0, blur=0, sy=1.0):
    o, a, off = sp
    if blur > 0.4: o = cv2.GaussianBlur(o, (0, 0), blur); a = np.clip(cv2.GaussianBlur(a, (0, 0), blur * 0.5) * 1.15, 0, 1)
    put(dst, (o, a), x, y, sc, anchor=(pv[0] - off[0], pv[1] - off[1]), rot=rot, flip=flip, alpha=alpha, sy=sy)
def rel(sp, frm, to, sc, flip):
    """コマの中の点 frm から to までのずれ（画面の大きさ・裏返しこみ）"""
    dx, dy = (to[0] - frm[0]) * sc, (to[1] - frm[1]) * sc
    return (-dx if flip else dx), dy

# ---- カメラ ----
import json as _json
NARR = _json.load(open(os.environ.get('SS_NARR', '/tmp/narr/marks_all.json')))['all']
LEAD = 0.3                                 # 絵が出てから語りの声の頭まで
M = {w: LEAD + v for w, v in NARR['marks'].items()}
S1T = M['秋が']; S2T = M['昨日まで']; GAP = 0.0
S2END = LEAD + NARR['dur']
# 言葉と画面（語りのこの言葉が聞こえるとき、画面ではこれが起きる）
#   秋が深まるころ → 手前を大きな落ち葉がゆっくり落ちる（夕方・色づいた木）
#   ツバメは       → 1羽がカメラのすぐ前をかすめる
#   いなくなります → 遠くの空のツバメの群れが、地平線へ遠ざかって小さくなる
#   軒先を         → カメラが巣へ少し寄る
#   出たり         → 巣のふちの1羽が飛び出す
#   入ったり       → 別の1羽が巣の穴の入口に止まる
#   ある朝         → 夕方から朝へ切りかわる
#   見上げると     → カメラが巣の穴を見上げるように寄る
#   空っぽで       → 寄りきって、空の巣の穴
#   次の春まで     → 雪が降りはじめ、冬へ切りかわる
#   1羽も姿を見せません → 雪の中、空にも巣にも鳥はいない
HOLE = (553, 265)
T_FADE, T_MORN = M['ある朝'] - 0.12, M['ある朝'] + 0.33          # 「ある朝」の頭で朝へ
T_W0, T_W1 = M['次の春まで'] - 0.1, M['次の春まで'] + 0.6       # 「次の春まで」で冬へ
T_END = S2END + 0.25
# カメラは「巣の穴が画面のどこに・どの大きさで映るか」の要所を決め、そのあいだをなめらかにつなぐ（6版）
# 5版までは夕方と朝でカメラの式が別で、切りかえの途中で 1コマに 52px 飛んでいた（作り手「微妙にズレてる」）
# 要所：(時刻, 穴の画面x, 穴の画面y, 拡大)。速さも途中で急に変わらない（PCHIP：行き過ぎない・角がない）
from scipy.interpolate import PchipInterpolator
CAMK = [(0.0, 605, 298, 1.180), (M['軒先を'], 596, 300, 1.198), (M['軒先を'] + 0.8, 602, 306, 1.245),
        (M['見上げると'], 616, 322, 1.258), (M["空っぽで"] + 0.35, 760, 360, 1.415), (T_END + 0.5, 772, 368, 1.46)]
_ct = [k[0] for k in CAMK]
_cx, _cy, _cz = (PchipInterpolator(_ct, [k[i] for k in CAMK]) for i in (1, 2, 3))
def view(t):
    t = min(max(t, 0), _ct[-1]); Z = float(_cz(t)); sx, sy = float(_cx(t)), float(_cy(t))
    vx, vy = HOLE[0] - sx / Z, HOLE[1] - sy / Z
    return min(max(vx, 0), 1672 - W / Z), min(max(vy, 0), 941 - H / Z), Z
def warp(img, vx, vy, Z, par=1.0):
    M = np.array([[Z, 0, -vx * Z * par], [0, Z, -vy * Z * par]], np.float32)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def S(t, wx, wy): vx, vy, Z = view(t); return (wx - vx) * Z, (wy - vy) * Z, Z

# ---- 飛ぶ動き：道すじ＋速さ ----
def catmull(P, n=1500):
    P = [P[0]] + list(P) + [P[-1]]; pts = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = map(np.array, P[i - 1:i + 3])
        for u in np.linspace(0, 1, n // (len(P) - 3), endpoint=False):
            pts.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    pts.append(np.array(P[-2])); pts = np.array(pts, float)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]); return pts, L
class Flight:
    """waypoints（世界の座標）を、speed=[(秒, m/秒)…] の速さで進む（現実の速さ。画面上の速さは鳥の大きさから換算）。
    brake＝止まる所の手前で、この減速（m/秒²）で止まる。scale は道の進み具合で補間"""
    def __init__(s, t0, pts, speed, scale, flaps, hz=7.5, brake=None, vend=0.8, ph=0, lim=35):
        s.t0 = t0; s.P, s.L = catmull(pts); s.speed = speed; s.scale = scale; s.flaps = flaps; s.hz = hz; s.ph = ph; s.lim = lim
        ts = np.arange(0, 8, 1 / 240); vt = np.interp(ts, [k for k, _ in speed], [x for _, x in speed]); d = 0; dist = []
        for v in vt:       # brake＝止まる所までの残りの距離から、一定の減速で止まる速さに抑える（物理どおり）
            dist.append(d)
            tt = len(dist) / 240
            if s.flapping(tt): v *= 1 + 0.06 * math.sin(2 * math.pi * (s.hz * tt + s.ph / 12) - 0.6)   # 打ちおろしで少し速くなる
            scd = float(np.interp(min(d / s.L[-1], 1), [a for a, _ in scale], [b for _, b in scale]))
            ppm = PXM * K['FL'] * scd                                  # この大きさのとき 1 m が世界の何 px か
            v = v * SPEED
            if brake: v = min(v, math.sqrt((vend * SPEED) ** 2 + 2 * brake * SPEED ** 2 * max(s.L[-1] - d, 0) / ppm))
            d += v * ppm / 240
        s.ts, s.dist = ts, np.array(dist)
        s.T = float(np.interp(s.L[-1], s.dist, ts)) if s.dist[-1] >= s.L[-1] else ts[-1]
    def at(s, t):
        u = t - s.t0; d = float(np.interp(u, s.ts, s.dist)); d = min(d, s.L[-1])
        i = int(np.searchsorted(s.L, d)); i = min(max(i, 1), len(s.P) - 1)
        p = s.P[i - 1] + (s.P[i] - s.P[i - 1]) * ((d - s.L[i - 1]) / max(s.L[i] - s.L[i - 1], 1e-6))
        j = min(i + 25, len(s.P) - 1); k = max(i - 25, 0); tg = s.P[j] - s.P[k]
        th = math.degrees(math.atan2(tg[1], tg[0]))
        sc = float(np.interp(d / s.L[-1], [a for a, _ in s.scale], [b for _, b in s.scale]))
        return p, th, sc, d / s.L[-1]
    def flapping(s, u): return any(a <= u < b for a, b in s.flaps)
    def frame(s, t):
        """いま羽ばたいているなら羽ばたきのコマ、滑空ならいちばん近い『翼を広げた』コマのまま"""
        u = t - s.t0
        if s.flapping(u): return int(u * s.hz * SPEED * 12 + s.ph) % 12
        return 2      # 滑空：翼を水平より少し上に広げたコマ（羽ばたき3コマめ）
def rot_for(th, flip, lim=35):
    r = (th - 180) if flip else th
    r = (r + 180) % 360 - 180; return max(-lim, min(lim, r))
def fly(dst, f, t, depth=1.0):
    p, th, sc, prog = f.at(t); flip = math.cos(math.radians(th)) < 0
    x, y, Z = S(t, *p); k = f.frame(t); sp = FL[k]; pv = eye(sp) or centre(sp)
    # 羽ばたきのコマは目の位置で置く。羽を打ちおろすときに体がわずかに持ち上がる
    lift = -3 * sc * Z * math.sin(2 * math.pi * k / 12) if f.flapping(t - f.t0) else 0
    draw(dst, sp, pv, x, y + lift, sc * K['FL'] * Z, rot=rot_for(th, flip, f.lim), flip=flip, alpha=depth)
    return p, th, sc

def contact(dst, t, fx, fy, sc):
    x, y, Z = S(t, fx, fy); shadow(dst, x + 4 * Z, y + 2 * Z, 30 * sc * Z, 5 * sc * Z, 0.38, col=(40, 30, 60))

# ---- B1：巣の前のふちに止まっている → しぐさ → 飛び立つ ----
B1F = (402, 279); B1S = 0.8            # 足もと（巣の前のふちの上）
B1_IDLE = [(0, .35), (1, .08), (2, .35), (3, .08), (4, .06), (5, .3), (4, .05), (0, .25), (8, .25), (0, .3), (7, .3), (0, .3), (1, .08), (2, .3), (1, .08), (0, .3), (4, .05), (5, .25), (4, .05), (0, 9)]
T1 = M['出たり'] - 0.08 - 1 / 30 - 0.03   # 「出たり」が聞こえるとき、ちょうど飛び出している
def perched(dst, t, sp, F, sc, flip, sy=1.0):
    pv = feet(sp); x, y, Z = S(t, *F); br = 1 + 0.035 * math.sin(2 * math.pi * t * 1.3 + F[0])   # 息（体がわずかにふくらむ）
    draw(dst, sp, pv, x, y, sc * Z, flip=flip, sy=sy * br)
def idle_k(u, seq):
    for k, d in seq:
        if u < d: return k
        u -= d
    return seq[-1][0]
B1_FL = None
def b1(dst, t):
    global B1_FL
    sc = B1S
    if t < T1:
        contact(dst, t, *B1F, sc); perched(dst, t, ID[idle_k(t, B1_IDLE)], B1F, sc * K['ID'], False); return
    u = t - T1
    if u < 0.08:     # かがむ（体を低く・前へ）
        g = math.sin(math.pi * min(u / 0.08, 1) * 0.5); contact(dst, t, *B1F, sc)
        sp = ID[0]; x, y, Z = S(t, *B1F); draw(dst, sp, feet(sp), x, y, sc * K['ID'] * Z, sy=1 - 0.12 * g, rot=10 * g); return
    if B1_FL is None:
        e5, f5 = eye(LD[5]), feet(LD[5]); ef = (B1F[0] + (e5[0] - f5[0]) * sc, B1F[1] + (e5[1] - f5[1]) * sc)
        # 巣の上と軒のすきまを、右上へぬけていく（巣の泥の前をすべり落ちない・入ってくる B2 と交わらない）
        B1_FL = Flight(T1 + 0.08 + 1 / 30, [ef, (ef[0] + 90, ef[1] - 25), (ef[0] + 300, ef[1] - 60), (950, 130), (1350, 150), (1980, 90), (2500, 40)],
                       # 足でけって約 2.5 m/秒で飛び出し（小鳥の飛び出しは足の力が大半）、羽ばたいて約 8 m/秒/秒で速くなり 9 m/秒へ
                       speed=[(0, 2.5), (0.8, 9), (5, 9)], scale=[(0, sc), (0.6, sc * 0.92), (1, sc * 0.85)],
                       flaps=[(0, 0.7), (0.85, 1.2), (1.35, 9)], hz=9.0, ph=5)   # 飛び立ちは羽ばたきが速い（上限 約9回/秒）   # ph=5：打ちおろしのコマから始める
    if u < 0.08 + 1 / 30:   # 飛び出しの1コマ：「止まる」の翼を広げたコマ（足はまだふちの上）
        contact(dst, t, *B1F, sc * 0.7); sp = LD[5]; perched(dst, t, sp, B1F, sc, False); return
    fly(dst, B1_FL, t)

# ---- B2：右から入り、軒の下で回りこんで、巣の穴の入口に止まる（左向き） ----
B2F = (590, 314); B2S = 0.78; T2 = 2.35; TBR = 0.2   # TBR＝最後のブレーキ（翼を広げて足を出す）の長さ
B2_IDLE = [(0, .2), (8, .3), (0, .15), (10, .12), (0, .15), (3, .06), (2, .4), (3, .06), (0, .2), (4, .05), (5, .3), (4, .05), (0, .25), (1, .06), (2, .35), (1, .06), (0, .2), (8, .3), (0, .2), (4, .05), (5, .3), (4, .05), (0, 9)]
def _b2():
    sc = B2S; e5 = eye(LD[4]); f5 = feet(LD[5])
    # 着く直前（ブレーキのコマ4）の目の位置。左向きなので x のずれは逆
    endeye = (B2F[0] - (eye(LD[5])[0] - f5[0]) * sc, B2F[1] + (eye(LD[5])[1] - f5[1]) * sc)
    f = Flight(T2, [(2600, 820), (1960, 720), (1550, 650), (1150, 640), (850, 570), (760, 380), (endeye[0] + 110, endeye[1] - 70), (endeye[0] + 40, endeye[1] - 45), endeye],   # 穴より少し上から下りてくる
               # 8 m/秒で入ってきて、止まる前に約 18 m/秒/秒で減速（要確認：小鳥の着地の減速の実測は見つけていない）
               speed=[(0, 8), (5, 8)], brake=18, vend=1.0,
               scale=[(0, sc * 0.5), (0.5, sc * 0.8), (1, sc)], flaps=[(0, 0.3), (0.5, 9)], hz=7.5)
    return f
B2_FL = _b2(); T2_TOUCH = M['入ったり'] + 0.12; T2 = B2_FL.t0 = T2_TOUCH - B2_FL.T   # 「入ったり」で巣の入口に止まる
LANDSEQ = [(5, .05), (6, .06), (7, .08), (8, .1), (9, .1), (10, .12), (11, .2)]
def b2(dst, t):
    if t < T2: return
    sc = B2S
    if t < T2_TOUCH:
        u = t - T2
        if t > T2_TOUCH - TBR:       # ブレーキ：翼を広げて体を立て、足を前へ（止まるのコマ2→4）
            ta = T2_TOUCH - TBR; g = (t - ta) / TBR; k = 2 + min(2, int(g * 3)); sp = LD[k]
            # 体（目）の道すじ：飛んできた速さのまま入り、つく瞬間に速さ0。つく瞬間の目は、止まったコマ5の目と同じ所
            p0, th0, s0, _ = B2_FL.at(ta); p1, _, _, _ = B2_FL.at(ta + 1 / 60); v0 = (np.array(p1) - np.array(p0)) * 60 * TBR
            e5, f5 = eye(LD[5]), feet(LD[5]); e1 = np.array((B2F[0] - (e5[0] - f5[0]) * sc, B2F[1] + (e5[1] - f5[1]) * sc))
            P0 = np.array(p0); h00, h10, h01 = 2*g**3 - 3*g**2 + 1, g**3 - 2*g**2 + g, -2*g**3 + 3*g**2
            e = h00 * P0 + h10 * v0 + h01 * e1
            x, y, Z = S(t, *e); draw(dst, sp, eye(sp), x, y, (s0 + (sc - s0) * ease(g)) * Z, flip=True); return
        fly(dst, B2_FL, t); return
    u = t - T2_TOUCH; contact(dst, t, *B2F, sc)
    TL = sum(d for _, d in LANDSEQ)
    if u < TL: perched(dst, t, LD[idle_k(u, LANDSEQ)], B2F, sc, True); return
    perched(dst, t, ID[idle_k(u - TL, B2_IDLE)], B2F, sc * K['ID'], True)

# ---- 遠くの空を横切るツバメ（家の層の後ろ）：速く、羽ばたき→滑空をくり返す ----
rng = np.random.RandomState(11); FARB = []
for i in range(11):   # 遠くの空を横切る：7〜11 m/秒。速いときは羽ばたき→少し止める（はばたき滑空）をくり返す
    t0 = 0.15 + i * 0.55 + rng.uniform(-0.15, 0.15); sc = rng.uniform(0.13, 0.3); y0 = rng.uniform(140, 520)
    right = rng.rand() < 0.5; xa, xb = (1800, 650) if right else (650, 1800)
    if not right: y0 = rng.uniform(120, 380)          # 左から出る鳥は、軒の後ろから出てくる
    pts = [(xa, y0)] + [(xa + (xb - xa) * f, y0 + rng.uniform(-110, 110)) for f in (0.33, 0.66)] + [(xb, y0 + rng.uniform(-80, 80))]
    fl = []; u = 0
    while u < 3: a = rng.uniform(0.25, 0.45); fl.append((u, u + a)); u += a + rng.uniform(0.12, 0.35)
    FARB.append(Flight(t0, pts, [(0, rng.uniform(7, 11)), (5, rng.uniform(7, 11))], [(0, sc), (1, sc * rng.uniform(0.9, 1.1))], fl, hz=rng.uniform(7, 8.5), ph=rng.randint(12)))
# 「いなくなります」：遠くの群れが地平線へ遠ざかる（だんだん小さく・画面の上では遅く）
FLOCK = []
for i in range(7):
    a0 = (1000 + 60 * i + rng.uniform(-30, 30), 240 + rng.uniform(-50, 50)); end = (1430 + rng.uniform(-60, 60), 520 + rng.uniform(-10, 15))
    fl = []; u = 0
    while u < 4: a = rng.uniform(0.25, 0.4); fl.append((u, u + a)); u += a + rng.uniform(0.15, 0.3)
    FLOCK.append(Flight(M['いなくなります'] - 0.15 + 0.06 * i, [a0, ((a0[0] + end[0]) / 2, (a0[1] + end[1]) / 2 - 30), end],
                        [(0, 9), (5, 9)], [(0, 0.2 - 0.01 * i), (0.6, 0.08), (1, 0.035)], fl, hz=8, ph=rng.randint(12)))
FARB = [f for f in FARB if not (M['いなくなります'] - 0.5 < f.t0 < M['いなくなります'] + 0.8)] + FLOCK   # 群れの間はほかの鳥を減らす
def far_birds(dst, t):
    for f in FARB:
        if f.t0 <= t <= f.t0 + f.T: fly(dst, f, t)

# ---- B4：奥からこちらへ向かってきて、画面の上をかすめる ----
T4 = (M['ツバメは'] - 0.35, M['ツバメは'] + 0.2)   # 「ツバメは」で、いちばん近くを通る
def b4(dst, t):
    if not T4[0] <= t <= T4[1]: return
    u = (t - T4[0]) / (T4[1] - T4[0]); g = u ** 2.4
    x = 1150 + 650 * g; y = 560 - 820 * g ** 1.2; sc = 0.16 * (1 + 22 * g)
    sp = PO[5] if u < 0.4 else PO[6]
    draw(dst, sp, centre(sp), x, y, sc * K['PO'], rot=12 * g + 4 * math.sin(u * 9), blur=max(0, (sc - 1.3) * 3), flip=True)

# ---- B5：巣の前を低く、すばやく横切る（左→右） ----
B5 = Flight(M['していたのに'] + 0.05, [(-400, 700), (300, 560), (700, 610), (1100, 500), (1900, 420), (2500, 380)], [(0, 10), (3, 10)], [(0, .7), (1, .6)], [(0, .2), (.32, 9)], hz=8)
B6 = Flight(M['していたのに'] + 0.45, [(2400, 300), (1600, 420), (1100, 560), (800, 640), (300, 900), (-300, 1100)], [(0, 9), (3, 9)], [(0, .45), (1, .75)], [(0, .25), (.4, 9)], hz=8)   # 右上から巣の下を左下へ
def b5(dst, t):
    for f in (B5, B6):
        if f.t0 <= t <= f.t0 + f.T: fly(dst, f, t)


# ---- 落ち葉：ひらひらと左右にゆれながら落ちる（ゆれの端で回転がゆるみ、まん中で速く落ちる） ----
LEAVES = [  # (出る時刻, 始めのx, 始めのy, 大きさ, ゆれ幅, ゆれの周期, 落ちる速さ, 手前か, 朝か)
    (0.0, 1250, 120, 0.42, 120, 2.6, 120, False, False), (2.9, 1500, -60, 0.36, 90, 2.3, 140, False, False),
    (M['秋が'] - 0.9, 1450, -160, 1.0, 140, 3.0, 230, True, False),            # 「秋が深まるころ」：手前の大きな葉
    (M['ある朝'] + 0.2, 1500, 60, 0.42, 130, 3.4, 95, False, True)]   # 朝は1枚だけ。巣（主役）の前は通らない
def leaves(dst, t, front, morning):
    for t0, x0, y0, sc, amp, per, vy, fr_, mo in LEAVES:
        if fr_ != front or mo != morning or t < t0: continue
        u = t - t0; ph = 2 * math.pi * u / per; x = x0 + amp * math.sin(ph); y = y0 + vy * u + 25 * math.cos(ph * 2)
        if y > 1200: continue
        k = int((u * 12 / per * 2) % 12); sp = LF[k]
        if morning: sp = (cv2.addWeighted(sp[0], 0.7, np.full_like(sp[0], (225, 200, 205)), 0.3, 0), sp[1], sp[2])   # 朝の光に合わせて色を沈める
        draw(dst, sp, centre(sp), x, y, sc, rot=25 * math.cos(ph), blur=3 if front else 0)

FAR_W = load('sj01_far_fuyu.png')
# 朝・冬の奥の層は、ChatGPT が描き直したので村の位置が夕方と少しずれている（塔の先：夕 1500,604／朝 1514,630／冬 1512,613）。
# 重ねて切りかえると二重に見えるので、夕方に合わせて動かす
def _shift(im, dx, dy): return cv2.warpAffine(im, np.float32([[1, 0, dx], [0, 1, dy]]), (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REPLICATE)
FAR_M = _shift(FAR_M, -14, -24); FAR_W = _shift(FAR_W, -12, -9)
try: HO_W, HA_W = keyG(load('sj01_house_fuyu.png'))
except FileNotFoundError: HO_W, HA_W = HO_M, HA_M
# 雪：3つの深さ。遠いほど小さく・遅く・うすい。左右にゆれながら落ちる
srng = np.random.RandomState(3)
SNOW = [(srng.uniform(0, 1), srng.uniform(0, 1), d, srng.uniform(0, 6.28)) for d in (0, 1, 2) for _ in range((260, 120, 28)[d])]
def snow(dst, t, alpha):
    if alpha <= 0: return
    u = t - T_W0; lay = np.zeros((H, W), np.float32)
    for x0, y0, d, ph in SNOW:
        r, vy, amp = (1.6, 45, 10), (3.0, 85, 18), (7.5, 170, 30)
        r, v, a = (1.6, 45, 10) if d == 0 else (3.2, 90, 18) if d == 1 else (7.0, 180, 30)
        y = (y0 * (H + 40) + v * (u + 6)) % (H + 40) - 20; x = (x0 * W + a * math.sin(u * 1.1 + ph) + 15 * u) % W
        cv2.circle(lay, (int(x), int(y)), int(r), (0.55, 0.8, 0.95)[d], -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 1.2) * alpha
    dst[:] = (dst * (1 - lay[..., None]) + np.array((252, 248, 246)) * lay[..., None]).astype(np.uint8)

def frame(t):
    vx, vy, Z = view(t)
    def scene(eve, winter=False):
        fr = warp(FAR if eve else (FAR_W if winter else FAR_M), vx, vy, Z, par=0.55)
        if eve: far_birds(fr, t)
        o, a = (HO, HA) if eve else ((HO_W, HA_W) if winter else (HO_M, HA_M))
        Hc = warp(o, vx, vy, Z); Ac = warp(a, vx, vy, Z)[..., None]
        fr = (Hc * Ac + fr * (1 - Ac)).astype(np.uint8)
        if not winter: leaves(fr, t, False, not eve)
        if eve: b1(fr, t); b2(fr, t); b5(fr, t); b4(fr, t)
        if not winter: leaves(fr, t, True, not eve)
        if winter: snow(fr, t, 1.0)
        return fr
    if t < T_FADE: return scene(True)
    if t < T_MORN:
        k = ease((t - T_FADE) / (T_MORN - T_FADE)); return cv2.addWeighted(scene(True), 1 - k, scene(False), k, 0)
    if t < T_W0: return scene(False)
    if t < T_W1:
        k = ease((t - T_W0) / (T_W1 - T_W0)); return cv2.addWeighted(scene(False), 1 - k, scene(False, True), k, 0)
    return scene(False, True)

# ---- 字幕（見本の4番：BIZ UDPゴシック 太字＋影）。言葉が聞こえ始めた瞬間に出す ----
from PIL import Image as _I, ImageDraw as _D, ImageFont as _F, ImageFilter as _Fi
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools/vis')); import sspaths
SUBS = [('秋が深まるころ', M['秋が'], M['ツバメは']), ('ツバメはいなくなります', M['ツバメは'], M['昨日まで'] - 0.2),
        ('昨日まで軒先を出たり入ったりしていたのに', M['昨日まで'], M['ある朝']), ('ある朝見上げると巣は空っぽで', M['ある朝'], M['次の春まで']),
        ('次の春まで1羽も姿を見せません', M['次の春まで'], S2END + 0.15)]
_SUBCACHE = {}
def sub_layer(text):
    if text in _SUBCACHE: return _SUBCACHE[text]
    K = 1.5; f = _F.truetype(sspaths.FONTS + '/BIZ_UDPGothic_wght_700.ttf', int(48 * K))
    im = _I.new('RGBA', (W, H), (0, 0, 0, 0)); y = H - int(86 * K); cx = W / 2
    sh = _I.new('RGBA', (W, H), (0, 0, 0, 0)); _D.Draw(sh).text((cx + 3 * K, y + 4 * K), text, font=f, fill=(0, 0, 0, 220), anchor='ma')
    im.alpha_composite(sh.filter(_Fi.GaussianBlur(4 * K))); d = _D.Draw(im)
    d.text((cx, y), text, font=f, fill='white', anchor='ma', stroke_width=int(1 * K), stroke_fill=(0, 0, 0))
    a = np.array(im).astype(np.float32); rgb = a[..., [2, 1, 0]]; al = a[..., 3:] / 255
    _SUBCACHE[text] = (rgb, al); return _SUBCACHE[text]
def subtitle(fr, t):
    if os.environ.get('SS_NOSUB'): return fr   # 字幕なしの版
    for tx, a, b in SUBS:
        if a <= t < b: rgb, al = sub_layer(tx); fr[:] = (rgb * al + fr * (1 - al)).astype(np.uint8)
    return fr

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/out/sj01_v2.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(subtitle(frame(t), t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (255, 255, 255), 2)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else:
        def frame_mb(t, n=9):   # 動きのぶれ：シャッター 1/120 秒のあいだを9回描いて平均（速い鳥が筋のようにぼける。段々に見えないよう回数を多く）
            acc = None
            for i in range(n):
                f = frame(t + i / (n - 1) / 120 - 1 / 240).astype(np.uint16); acc = f if acc is None else acc + f
            return subtitle((acc // n).astype(np.uint8), t)
        vo = out.replace('.mp4', '_v.mp4'); encode(frame_mb, int(T_END * FPS), vo)
        # 語りの声を、言葉の時刻どおりに置く（文1は S1T、文2は S2T から）
        import soundfile as sf
        a1, sr = sf.read(os.environ.get('SS_AUDIO', '/tmp/narr/all.wav')); au = np.zeros(int(T_END * sr) + 2 * sr); p = int((LEAD - 0.05) * sr)   # all.wav は頭に 0.05 秒の無音つき
        au[p:p + len(a1)] += a1
        au = au / max(1e-6, np.abs(au).max()) * 0.89; sf.write('/tmp/narr/mix.wav', au[:int(T_END * sr)], sr)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vo, '-i', '/tmp/narr/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
        os.remove(vo); print(out, 'B1 off', T1, 'B2 touch', T2_TOUCH, 'SPEED', SPEED)
