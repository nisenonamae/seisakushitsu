# sj01「軒先の巣が空になる」1版：ツバメを自由に飛ばせるかの試し
# 絵はすべて ChatGPT Plus（2026-12-16）。Claude は置く・少し回す・つなぐだけ
#   sj01_far.png（奥：空・夕日・丘・村）／sj01_house.png（手前：軒・壁・窓・巣。緑地）
#   sj01_flap.png（羽ばたき12）／sj01_poses.png（姿勢12）／sj01_land.png（巣に止まる12）／sj01_idle.png（止まったしぐさ12）
import sys, math, numpy as np, cv2
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
from kumi import *

W, H = 1920, 1080; FPS = 30
FAR = load('sj01_far.png')
HO, HA = keyG(load('sj01_house.png'))
def sheet(nm):
    cs = cells(load('sj01_%s.png' % nm)); return [(o, a, off) for o, a, off in cs]
FL, PO, LD, ID = sheet('flap'), sheet('poses'), sheet('land'), sheet('idle')

def piv_eye(sp):
    o, a, off = sp; m = ((o.max(axis=2) < 60) & (a > 0.8)).astype(np.uint8); m[int(o.shape[0] * 0.75):] = 0
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    ok = [i for i in range(1, n) if 15 < st[i, 4] < 400]
    if not ok: return None
    k = max(ok, key=lambda i: cen[i][0]); return (cen[k][0] + off[0], cen[k][1] + off[1])
def piv_feet(sp):
    o, a, off = sp; ys = np.where(a.max(axis=1) > 0.5)[0]; yb = ys.max(); xs = np.where(a[yb - 5:yb + 1].max(axis=0) > 0.5)[0]
    return (xs.mean() + off[0], yb + off[1])
# 羽ばたき：体は全コマ同じ位置（AI の約束）→ 目の位置の平均を基準点にする
FPV = np.mean([p for p in (piv_eye(s) for s in FL) if p], axis=0)
# 止まる・しぐさ：最後のコマの足の先を基準点（巣のふちに合わせる点）
LPV = piv_feet(LD[11]); IPV = np.mean([piv_feet(s) for s in ID], axis=0)
print('pivots', FPV, LPV, IPV)

def bird(dst, sp, pv, x, y, sc, rot=0, flip=False, alpha=1.0, blur=0):
    """シートの1コマを、基準点 pv（マスの中の座標）が画面の (x, y) に来るように置く"""
    o, a, off = sp
    if blur > 0.3:
        k = blur; o = cv2.GaussianBlur(o, (0, 0), k); a = cv2.GaussianBlur(a, (0, 0), k)
    put(dst, (o, a), x, y, sc, anchor=(pv[0] - off[0], pv[1] - off[1]), rot=(-rot if flip else rot), flip=flip, alpha=alpha)

# ---- カメラ（世界＝絵の座標 1672×941） ----
HOLE = (553, 265)
def view(t):
    if t < T_MORN:
        u = ease(t / T_MORN); return 40 + 30 * u, 12 - 8 * u, 1.18 + 0.03 * u
    u = ease((t - T_MORN) / (T_END - T_MORN)); Z = 1.21 + 0.12 * u
    sx, sy = (HOLE[0] - 70) * 1.21, (HOLE[1] - 4) * 1.21          # 巣の穴の画面上の位置を保ったまま寄る
    return HOLE[0] - sx / Z, HOLE[1] - sy / Z, Z
def warp(img, vx, vy, Z, par=1.0, extra=1.0):
    Zp = Z * extra; M = np.array([[Zp, 0, -vx * Z * par - (Zp - Z) * 0], [0, Zp, -vy * Z * par]], np.float32)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def S(t, wx, wy):  # 世界 → 画面
    vx, vy, Z = view(t); return (wx - vx) * Z, (wy - vy) * Z, Z

# ---- 夕方と朝の色 ----
def morning(img):
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    lab[..., 0] = np.clip(lab[..., 0] * 0.9 + 32, 0, 255); lab[..., 1] = 128 + (lab[..., 1] - 128) * 0.45; lab[..., 2] = 128 + (lab[..., 2] - 128) * 0.35 - 6
    return cv2.cvtColor(lab.astype(np.uint8), cv2.COLOR_LAB2BGR)
FAR_M = load('sj01_far_asa.png'); HO_M, HA_M = keyG(load('sj01_house_asa.png'))   # 朝の層も ChatGPT が描いた物
T_MORN, T_END = 6.9, 10.2   # 6.9秒で朝へ（0.9秒かけて切りかえ）

# ---- ツバメの動き ----
def flapk(t, rate=1.0, ph=0): return int((t * FPS * rate + ph)) % 12
def seq(t, t0, frames):  # frames=[(コマ, 秒)] を t0 から順に
    u = t - t0
    for k, d in frames:
        if u < d: return k
        u -= d
    return frames[-1][0]

# B1：巣の左上に止まっている → しぐさ → 飛び立って右上へ
B1P = (395, 292); B1S = 0.85
B1_IDLE = [(0, .5), (1, .12), (2, .55), (3, .15), (0, .2), (4, .1), (5, .45), (6, .1), (0, .25), (7, .3), (0, .2)]
T1_OFF = sum(d for _, d in B1_IDLE)          # 飛び立つ時刻
def b1(fr, t):
    if t < T1_OFF:
        k = seq(t, 0, B1_IDLE); x, y, Z = S(t, *B1P); bird(fr, ID[k], IPV, x, y, B1S * Z); return
    u = t - T1_OFF
    if u < 0.36:   # 止まるコマを逆に回して飛び立つ（11→2）
        k = 11 - int(u / 0.36 * 9); wx, wy = B1P[0] + 60 * ein(u / 0.36), B1P[1] - 30 * ein(u / 0.36)
        x, y, Z = S(t, wx, wy); bird(fr, LD[k], LPV, x, y, B1S * Z); return
    v = u - 0.36
    p = bez((B1P[0] + 60, B1P[1] - 70), (700, 60), (1100, 260), (1900, 120), min(v / 2.2, 1))
    p2 = bez((B1P[0] + 60, B1P[1] - 70), (700, 60), (1100, 260), (1900, 120), min((v + 0.03) / 2.2, 1))
    ang = math.degrees(math.atan2(p2[1] - p[1], p2[0] - p[0]));
    x, y, Z = S(t, *p); sc = B1S * Z * (1 - 0.25 * min(v / 2.2, 1))
    if 0.9 < v < 1.3: bird(fr, PO[4], (PO[4][2][0] + PO[4][0].shape[1] / 2, PO[4][2][1] + PO[4][0].shape[0] / 2), x, y, sc * 0.95, rot=ang * 0.4)
    else: bird(fr, FL[flapk(t, 1.1)], FPV, x, y, sc, rot=max(-25, min(25, ang)))

# B2：右から入って、軒の下で回りこみ、巣の穴の前に止まる（左向き＝絵を裏返す）
B2P = (645, 332); B2S = 0.8
T2_IN, T2_LAND = 0.6, 3.5
def b2(fr, t):
    if t < T2_IN: return
    if t < T2_LAND:
        u = (t - T2_IN) / (T2_LAND - T2_IN)
        P = [(1800, 420), (1000, 640), (700, 560), (B2P[0] + 120, B2P[1] + 40)]
        p = bez(*P, eout(u) * 0.55 + u * 0.45); p2 = bez(*P, min(eout(u + .01) * 0.55 + (u + .01) * 0.45, 1))
        ang = math.degrees(math.atan2(p2[1] - p[1], -(p2[0] - p[0])))
        x, y, Z = S(t, *p); sc = B2S * Z * (0.7 + 0.3 * u)
        if 0.35 < u < 0.55: sp = PO[3]; bird(fr, sp, (sp[2][0] + sp[0].shape[1] / 2, sp[2][1] + sp[0].shape[0] / 2), x, y, sc, rot=-15, flip=True)
        else: bird(fr, FL[flapk(t, 1.2, 5)], FPV, x, y, sc, rot=max(-25, min(25, -ang)), flip=True)
        return
    u = t - T2_LAND
    LAND = [(2, .07), (3, .07), (4, .07), (5, .08), (6, .08), (7, .1), (8, .12), (9, .12), (10, .12), (11, .2)]
    TL = sum(d for _, d in LAND)
    x, y, Z = S(t, *B2P)
    if u < TL: k = seq(u, 0, LAND); bird(fr, LD[k], LPV, x, y, B2S * Z, flip=True); return
    k = seq(u - TL, 0, [(0, .4), (8, .5), (0, .3), (5, .5), (6, .12), (0, .4), (2, .5), (3, .12), (0, 9)])
    bird(fr, ID[k], IPV, x, y, B2S * Z, flip=True)

# B3・B5：遠くの空を横切る小さなツバメ（家の層の後ろ）
def far_birds(fr, t):
    for t0, P, sc, rate, fl in ((0.0, [(1000, 330), (1250, 250), (1450, 380), (1800, 300)], 0.22, 1.3, False),
                               (2.2, [(1750, 150), (1450, 220), (1250, 120), (900, 200)], 0.17, 1.4, True),
                               (4.0, [(950, 470), (1200, 380), (1350, 520), (1800, 420)], 0.25, 1.2, False)):
        u = (t - t0) / 3.2
        if not 0 <= u <= 1: continue
        p = bez(*P, u); p2 = bez(*P, min(u + .01, 1)); ang = math.degrees(math.atan2(p2[1] - p[1], abs(p2[0] - p[0]) + 1e-3))
        x, y, Z = S(t, *p)
        glide = (int(u * 5) % 2 == 1)
        if glide: sp = PO[0]; bird(fr, sp, (sp[2][0] + sp[0].shape[1] / 2, sp[2][1] + sp[0].shape[0] / 2), x, y, sc * Z, rot=max(-30, min(30, ang)) * (-1 if fl else 1), flip=fl)
        else: bird(fr, FL[flapk(t, rate, t0 * 7)], FPV, x, y, sc * Z, rot=max(-30, min(30, ang)) * (-1 if fl else 1), flip=fl)

# B4：奥からこちらへ向かってきて、カメラの左上をかすめる（いちばん手前）
T4 = (3.9, 5.5)
def b4(fr, t):
    if not T4[0] <= t <= T4[1]: return
    u = (t - T4[0]) / (T4[1] - T4[0]); g = ein(u)
    x = 1350 - 1250 * g ** 1.3; y = 560 - 760 * g ** 1.6; sc = 0.18 + 2.6 * g ** 2.2
    sp = PO[5] if u < 0.45 else PO[6]
    bird(fr, sp, (sp[2][0] + sp[0].shape[1] / 2, sp[2][1] + sp[0].shape[0] / 2), x, y, sc, rot=-10 * g, blur=max(0, (sc - 1.2) * 5))

def frame(t):
    vx, vy, Z = view(t)
    def scene(eve):
        fr = warp(FAR if eve else FAR_M, vx, vy, Z, par=0.55)
        if eve: far_birds(fr, t)
        o, a = (HO, HA) if eve else (HO_M, HA_M)
        Hc = warp(o, vx, vy, Z); Ac = warp(a, vx, vy, Z)[..., None]
        fr = (Hc * Ac + fr * (1 - Ac)).astype(np.uint8)
        if eve: b1(fr, t); b2(fr, t); b4(fr, t)
        return fr
    if t < T_MORN - 0.9: return scene(True)
    if t >= T_MORN: return scene(False)
    k = ease((t - (T_MORN - 0.9)) / 0.9); return cv2.addWeighted(scene(True), 1 - k, scene(False), k, 0)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/out/sj01_v1.mp4'
    if '--stills' in sys.argv:
        ts = [0.3, 1.2, 2.2, 3.2, 3.9, 4.6, 5.0, 5.3, 6.3, 6.6, 8.0, 10.0]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.1f' % t, (8, 30), 0, 0.9, (255, 255, 255), 2)
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, 12, 4)])); print(out)
    else:
        encode(frame, int(T_END * FPS), out); print(out)
