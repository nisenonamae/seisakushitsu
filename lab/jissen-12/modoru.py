# 現実へ戻る＋sj06：ネズミの景色から部屋へ戻る → 幻灯機の光が消える → 窓へ寄ると、外は春の朝 → 窓を抜けて野原へ → コウノトリが降りてくる
#   作り手（2026-12-16）：「現実に戻る動きは君の案でいい」「コウノトリの場面は今の絵柄でつくりなおす」
# 言葉と画面
#   笑ってしまいますが       → ネズミの景色が丸の中へ縮み、幻灯機の部屋に戻る
#   ほかに説明のしようが     → 幻灯機の光がふっと消える（空想はここまで）。カメラが窓のほうへ動きだす
#   なかったのでしょう       → 窓の外が、秋の夕方から春の朝に変わっていく
#   この論争を片づけたのは   → 窓へ寄っていき、窓を抜けて外へ
#   学者ではなく             → 春の野原と地主の屋敷（空想の場面にあった「古い紙のふち」は、ここから無い＝現実）
#   1羽のコウノトリでした    → 右上の空の遠くに、1羽。ゆったり羽ばたいて近づいてくる
#   1822年の春、ドイツの〜   → 滑空と羽ばたきをまぜながら、だんだん大きく、低く
#   降りてきます             → 翼を立ててブレーキ、脚を出して、草地に降りる。翼をたたんで立つ
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import setsu3 as S3x
import nen as NEN
import setsu2 as S2, zenza3 as Z3
from kumi import load, encode, put, keyG, comps, shadow
from zenza3 import seg, smooth
from sj01_v6 import catmull
from scipy.interpolate import PchipInterpolator as _P
W, H, FPS = 1920, 1080, 30
AI = Z3.AI; IW, IH = Z3.IW, Z3.IH
NA = json.load(open('/tmp/narr_vv/sj05b_yukkuri.json'))['all']; NB = json.load(open('/tmp/narr_vv/sj06_yukkuri.json'))['all']
TA = 0.9; LA = 0.3; LB = LA + NA['dur'] + 0.3
MA = {w: LA + v for w, v in NA['marks'].items()}; MB = {w: LB + v for w, v in NB['marks'].items()}
T_OFF = MA['説明の'] + 0.25; T_WIN = MB['学者では'] + 0.25; T_END = LB + NB['dur'] + 0.4

# ---- 部屋 ----
ROOM_ON = S3x.room_img(1.0)                                            # ネズミの影絵が映っている部屋
SOTO = Z3.SOTO; HARU = load(AI + 'sj06_haru.png')
CAM = [(TA, 836, 470.5, Z3.FULL), (T_OFF + 1.55, 836, 470.5, Z3.FULL), (LB + 0.75, 470, 390, 2.3), (T_WIN, Z3.PANE[0], Z3.PANE[1], 10.6)]
_ct = [k[0] for k in CAM]; _c = [_P(_ct, [k[i] for k in CAM]) for i in (1, 2)]; _cz = _P(_ct, [math.log(k[3]) for k in CAM])
SO_IN, SO_OUT = 1.13, 1.17
def outside2(t, vx, vy, Z):
    k = smooth(seg(math.log(10.6 / Z), 0, math.log(10.6 / Z3.FULL))); so = SO_IN + (SO_OUT - SO_IN) * (1 - k)
    wcx, wcy = (Z3.WINC[0] - vx) * Z, (Z3.WINC[1] + 40 - vy) * Z; w = k ** 2.2
    ox, oy = W / 2 + (wcx - W / 2) * w, H / 2 + (wcy - H / 2) * w
    Mo = np.array([[so, 0, ox - 836 * so], [0, so, oy - 470 * so]], np.float32)
    m = smooth(seg(t, T_L0, T_L1)); img = SOTO if m <= 0 else HARU if m >= 1 else cv2.addWeighted(SOTO, 1 - m, HARU, m, 0)
    return cv2.warpAffine(img, Mo, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
# ろうそく（作り手・2026-12-16「幻灯機の光が消えるのと同じくらいで、ろうそくの火もアニメーションで消える。そしたら窓からの光が浮かび上がってくる。そして窓の中を見たら…」）
T_C0 = T_OFF + 0.12; T_C1 = T_C0 + 0.5                                 # 火が小さくなって消える
T_L0, T_L1 = T_C1 + 0.3, T_C1 + 1.45                                   # 暗い部屋に、窓の光が浮かび上がる
_fa = Z3.FLAME_A; FCX = float((_fa.sum(axis=0) * np.arange(_fa.shape[1])).sum() / _fa.sum()) + Z3.FX0
def candle(fr, t):
    """火が細く低くなって消え、細い煙が1すじ上がる"""
    h = 1 - smooth(seg(t, T_C0, T_C1)); base = fr[Z3.FY0:Z3.FY1, Z3.FX0:Z3.FX1] * (1 - _fa[..., None]) + Z3.FLAME_BG * _fa[..., None]
    if h > 0.02:
        sway = (11 * math.sin(t * 4.1) + 6 * math.sin(t * 7.3 + 1.3) + 9 * math.sin(t * 31)) * (0.4 + 0.6 * h); st = h * (1 + 0.2 * math.sin(t * 40) * (1 - h))
        wd = 0.35 + 0.65 * h
        mx = FCX + (Z3._fx - sway * Z3._fw - FCX) / wd - Z3.FX0; my = Z3.FBASE - (Z3.FBASE - Z3._fy) / st - Z3.FY0
        al = cv2.remap(_fa, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)[..., None]
        inner = cv2.remap(_fa, FCX + (Z3._fx - sway * Z3._fw * 0.8 - FCX) / wd - Z3.FX0, Z3.FBASE - (Z3.FBASE - Z3._fy) / (st * 0.55) - Z3.FY0, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)[..., None]
        base = base * (1 - al) + np.array((65, 176, 247), np.float32) * al; base = base * (1 - inner * al) + np.array((150, 226, 255), np.float32) * inner * al
    fr[Z3.FY0:Z3.FY1, Z3.FX0:Z3.FX1] = base
    fr += Z3.GLOW * np.array((16, 34, 52), np.float32) * 0.55 * h
    u = t - T_C1 + 0.1
    if 0 < u < 1.6:
        lay = np.zeros((IH, IW), np.float32)
        for i in range(14):
            q = i / 13; y = Z3.FBASE - 62 - q * 150 * min(u / 0.9, 1) - 30 * u; x = FCX + 10 * math.sin(q * 5 + u * 3) * q
            if u * 1.3 > q * 0.6: cv2.circle(lay, (int(x), int(y)), int(3 + 4 * q), 0.5 * (1 - q * 0.6), -1, cv2.LINE_AA)
        lay = (cv2.GaussianBlur(lay, (0, 0), 2.5) * (1 - seg(u, 0.5, 1.6)))[..., None]; fr[:] = fr * (1 - lay) + np.array((150, 120, 150), np.float32) * lay
    return fr
_sh = np.zeros((IH // 4, IW // 4), np.float32)
cv2.fillPoly(_sh, [(np.array([(45, 95), (425, 95), (1180, 941), (330, 941)], np.float32) / 4).astype(np.int32)], 1.0)
SHAFT = cv2.resize(cv2.GaussianBlur(_sh, (0, 0), 9), (IW, IH), interpolation=cv2.INTER_LINEAR)[..., None]   # 窓から部屋へ差しこむ光のすじ
def room2(t):
    tt = min(max(t, _ct[0]), _ct[-1]); Z = max(math.exp(float(_cz(tt))), Z3.FULL); cx, cy = float(_c[0](tt)), float(_c[1](tt))
    vx = min(max(cx - W / 2 / Z, 0), IW - W / Z); vy = min(max(cy - H / 2 / Z, 0), IH - H / Z)
    fr = outside2(t, vx, vy, Z)
    if Z >= 10.5: return fr
    u = seg(t, T_OFF, T_OFF + 0.45); on = (1 - u) * (1 + 0.25 * math.sin(u * math.pi * 4) * u)    # ふっと消える（消えぎわに1回ゆらぐ）
    on = min(max(on, 0), 1); tz = Z3.T_END + 6 + t
    img = Z3.OFF + (ROOM_ON - Z3.OFF) * on
    if t < T_C0: img = Z3.ambient(img, tz)
    else:
        img = candle(img, tz - (Z3.T_END + 6)) if False else candle(img, t)
        dk = 1 - 0.42 * smooth(seg(t, T_C0, T_C1 + 0.1)); wl = smooth(seg(t, T_L0, T_L1))
        img = img * (dk + 0.22 * wl) + SHAFT * np.array((40, 62, 74), np.float32) * wl       # いったん暗くなり、窓の光で少し明るむ
    src = np.clip(img, 0, 255).astype(np.uint8)
    Mr = np.array([[Z, 0, -vx * Z], [0, Z, -vy * Z]], np.float32)
    rc = cv2.warpAffine(src, Mr, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    ra = cv2.warpAffine(Z3.ROOM_A, Mr, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None]
    return (rc * ra + fr * (1 - ra)).astype(np.uint8)

# ---- 野原とコウノトリ ----
def _sheet(name, rows):
    o, a = keyG(load(AI + name)); return comps(o, a, minA=4000, rows=rows)
def _beak(sp):                                                        # くちばしの先（左はし）
    o, a = sp; ys = np.where(a[:, :8].max(axis=1) > 0.4)[0]; return (2.0, float(ys.mean()))
def _cream(sp):                                                       # 白い体のまん中
    o, a = sp; m = (o.min(axis=2) > 185) & (a > 0.6); ys, xs = np.where(m); return (float(xs.mean()), float(ys.mean()))
def _feet(sp):
    o, a = sp; h = a.shape[0]; xs = np.where(a[int(h * 0.94):].max(axis=0) > 0.3)[0]; return (float(xs.mean()), h - 2.0)
FLP = _sheet('sj06_kou_flap.png', 3); BODY = (164.0, 18.0)             # くちばしの先から胴のまん中まで
FA = [(_beak(s)[0] + BODY[0], _beak(s)[1] + BODY[1]) for s in FLP]
LND = _sheet('sj06_kou_land.png', 2) if os.path.exists(AI + 'sj06_kou_land.png') else None
LP = (980.0, 800.0); SC1 = 0.62                                        # 降りる場所（野原の絵の座標）・降りたときの大きさ
if LND:
    _d1 = (_beak(LND[0])[0] + BODY[0] - _cream(LND[0])[0], _beak(LND[0])[1] + BODY[1] - _cream(LND[0])[1])
    LA_ = [(_cream(s)[0] + _d1[0], _cream(s)[1] + _d1[1]) for s in LND[:3]] + [_feet(s) for s in LND[3:]]
    PEND = (LP[0] + (LA_[2][0] - _feet(LND[2])[0]) * SC1, LP[1] + (LA_[2][1] - _feet(LND[2])[1]) * SC1 - 40)   # ブレーキのコマの足が、地面の少し上
else: PEND = (LP[0], LP[1] - 80)
# 槍（別の絵。Claude が毎コマ、首の同じ所に同じ角度で置く。鳥の後ろに描くので、首の両側から突き出して見える）
_yo, _ya = keyG(load(AI + 'sj07_yari.png')); _ys, _xs = np.where(_ya > 0.3); YARI = (_yo[_ys.min():_ys.max() + 1, _xs.min():_xs.max() + 1].copy(), _ya[_ys.min():_ys.max() + 1, _xs.min():_xs.max() + 1].copy())
YL = YARI[0].shape[1]; YK = 273.0 / YL; YPIV = (YL * 0.38, YARI[0].shape[0] / 2)     # 槍の長さ＝鳥のシートの大きさで 273px・穂先から 38% の所が首（ログ C・12月25日。前は 215px・45%。実物のはく製の写真 sj09_hakusei_photo とくらべると、槍は立ち姿の高さより長い〔約1.2倍〕のに、絵は 0.8倍で短かった）
YTURN = 65.0                                                           # 首の向きから、この角度だけ回した向きに穂先
LNECK = [((95, 32), (-1, -0.15)), ((105, 92), (-1, -0.3)), ((105, 125), (-0.8, -0.5)), ((100, 120), (-0.5, -0.85)), ((88, 60), (-0.2, -1)), ((95, 60), (-0.1, -1)), ((90, 75), (-0.1, -1)), ((85, 70), (-0.3, -1))]
FNECK = [((_beak(s_)[0] + 105, _beak(s_)[1] + 8), (-1, -0.1)) for s_ in FLP]
def bird(fr, sp, anc, x, y, sc, neck, rot=0, alpha=1.0, sy=1.0, kk=1.0, turn=None):
    (nx, ny), (dx, dy) = neck; c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    ox, oy = (nx - anc[0]) * sc, (ny - anc[1]) * sc * sy; px, py = x + ox * c - oy * s_, y + ox * s_ + oy * c
    ang = math.degrees(math.atan2(dy, dx)) + (YTURN if turn is None else turn) + rot
    put(fr, YARI, px, py, YK * sc * kk, anchor=YPIV, rot=ang - 180, alpha=alpha, sy=max(1.0, 3.4 / (14 * YK * sc)))   # 小さく映るときも、棒が線1本ぶんは見える太さに
    put(fr, sp, x, y, sc, anchor=anc, rot=rot, alpha=alpha, sy=sy)
# --- 飛んでくる道すじ 2版（作り手・2026-12-19「本物の鳥が飛んでるように見えない」）---
#   前：画面の上で線を引いて、大きさを道のりで決めていた → 近づき方が現実とちがう（遠いのに速く大きくなる・近いのにゆっくり）
#   今：奥行きのある空間（横 X・高さ Y・奥行き z。単位は m）をほぼ一定の速さ 10 m/秒で飛ばし、それを遠近法で画面に映す。
#       遠いうちは小さくゆっくり、近づくほど急に大きく速くなる。まず横へ飛んでから、こちらへ回りこんで降りる。降りる手前で 3 m/秒まで落とす
T_TD = MB['降りて'] + 0.3; HY, CX0 = 545.0, 836.0; Z1 = 12.0; PPM1 = 300.0 * SC1; HC = (LP[1] - HY) / PPM1
X1, Y1 = (PEND[0] - CX0) / PPM1, HC - (PEND[1] - HY) / PPM1
def _traj(z0):
    p0 = PPM1 * Z1 / z0; Xs, Ys = (1705 - CX0) / p0, HC - (150 - HY) / p0; s_ = np.linspace(0, 1, 1601)
    X = Xs + (X1 - Xs) * (1 - (1 - s_) ** 1.6); Y = Y1 + (Ys - Y1) * (1 - (3 * s_ ** 2 - 2 * s_ ** 3)); z = z0 + (Z1 - z0) * s_ ** 1.15
    L = np.concatenate([[0], np.cumsum(np.sqrt(np.diff(X) ** 2 + np.diff(Y) ** 2 + np.diff(z) ** 2))])
    v = np.minimum(10.0, np.sqrt(3.0 ** 2 + 2 * 3.0 * (L[-1] - L))); tt = np.concatenate([[0], np.cumsum(np.diff(L) / ((v[:-1] + v[1:]) / 2))])
    return tt, X, Y, z
_want = T_TD - (MB['1羽の'] - 0.35); _lo, _hi = 20.0, 200.0
for _ in range(40):
    _z0 = (_lo + _hi) / 2
    if _traj(_z0)[0][-1] < _want: _lo = _z0
    else: _hi = _z0
TR = _traj(_z0); T_FL = float(TR[0][-1]); T_B0 = T_TD - T_FL
def fly_at(u):
    X, Y, z = (float(np.interp(u, TR[0], TR[k])) for k in (1, 2, 3)); ppm = PPM1 * Z1 / z
    return CX0 + X * ppm, HY + (HC - Y) * ppm, SC1 * Z1 / z, Y
HZ = 2.3; FLAPS = [(0.0, 0.26), (0.33, 0.58)]                         # 羽ばたく区間（全体の割合）。あいだは翼を広げて滑る。0.58 からは降りる滑空
def _eye(sp):
    o, a_ = sp; m = (o.astype(int).sum(axis=2) < 150) & (a_ > 0.8); m[:, o.shape[1] // 2:] = False; ys, xs = np.where(m)
    return (float(xs.mean()), float(ys.mean())) if len(xs) > 3 else None
_ev = [_eye(s_) for s_ in FLP]; _dv = np.mean([(FA[i][0] - e[0], FA[i][1] - e[1]) for i, e in enumerate(_ev) if e], axis=0)
FA = [((e[0] + _dv[0], e[1] + _dv[1]) if e else FA[i]) for i, e in enumerate(_ev)]     # 置く基準は「目」から一定（コマごとに体がずれない）
LSEQ = [(-0.62, 0), (-0.42, 1), (-0.2, 2), (0.0, 3), (0.16, 4), (0.34, 5), (0.54, 6), (1.3, 7), (1.9, 6)]   # 着地のコマ（降りる瞬間＝0）
def stork(fr, t, S, z):
    if t < T_B0: return
    u = t - T_B0; li = None
    if LND:
        for tk, i in LSEQ:
            if t - T_TD >= tk: li = i
    if li is not None and li >= 3:                                     # 地面の上
        sx, sy = S(*LP); br = 1 + 0.012 * math.sin(t * 2.2)
        shadow(fr, sx - 4 * z, sy + 3 * z, 70 * SC1 * z, 10 * SC1 * z, 0.3, col=(60, 110, 90))
        bird(fr, LND[li], LA_[li], sx, sy, SC1 * z, LNECK[li], sy=br if li >= 6 else 1.0); return
    uu = min(u, T_FL); px, py, sc, hgt = fly_at(uu); qx, qy, _, _ = fly_at(max(uu - 0.12, 0)); rx, ry, _, _ = fly_at(min(uu + 0.12, T_FL))
    th = math.degrees(math.atan2(ry - qy, rx - qx)); rot = max(-13, min(13, (((th - 180) + 180) % 360 - 180) * 0.6)); sx, sy = S(px, py)
    if hgt < 4.5:                                                      # 地面が近づくと、草の上に影が見えてくる
        gx, gy = S(px, HY + HC * PPM1 * sc / SC1); shadow(fr, gx, gy + 3 * z, 70 * sc * z, 10 * sc * z, 0.3 * (1 - hgt / 4.5), col=(60, 110, 90))
    if li is not None: bird(fr, LND[li], LA_[li], sx, sy, sc * z, LNECK[li], rot=rot * 0.3); return
    f = u / T_FL; fl = any(a <= f < b for a, b in FLAPS)
    if fl:
        c = int(u * HZ * 12) % 12; lift = -6 * sc * z * math.sin(2 * math.pi * (c - 1) / 12)     # 打ちおろしで体が少し浮く
    else: c = 3; lift = 2.5 * sc * z * math.sin(u * 2.4); rot += 1.6 * math.sin(u * 1.7)           # 滑空：翼を水平に広げ、ゆっくり揺れる
    bird(fr, FLP[c], FA[c], sx, sy + lift, sc * z, FNECK[c], rot=rot)
FC = [(T_WIN, 836, 470, SO_OUT), (T_B0 + 1.5, 900, 470, 1.2), (T_TD, 985, 600, 1.45), (T_END + 0.5, 975, 610, 1.5)]
_ft = [k[0] for k in FC]; _f = [_P(_ft, [k[i] for k in FC]) for i in (1, 2, 3)]
def field(t):
    z = float(_f[2](t)); cx = min(max(float(_f[0](t)), W / 2 / z), 1672 - W / 2 / z) if z >= Z3.FULL else 836; cy = min(max(float(_f[1](t)), H / 2 / z), 941 - H / 2 / z) if z >= Z3.FULL else 470
    Mo = np.array([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]], np.float32)
    fr = cv2.warpAffine(HARU, Mo, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    stork(fr, t, lambda x, y: (Mo[0, 0] * x + Mo[0, 2], Mo[1, 1] * y + Mo[1, 2]), z)
    NEN.draw(fr, 1822, 960, 150, NEN.op(t, MB['1822年'] - 0.15, MB['ドイツの'] + 0.35)); return fr   # 年の札：「1822年」で開き、「ドイツの」のあとで閉じる
def frame(t):
    if t < TA:
        e = 1 - smooth(seg(t, 0, TA)); return S2.room_shot(t, e, 1.0, S3x.mouse_frame(S3x.T_END - 0.04 + t), 1.0 if t < TA * 0.93 else 0, hiraku=1 - smooth(seg(t, TA * 0.2, TA * 0.95)))   # 透かさず、丸く閉じる（12月25日・ログ F）
    if t < T_WIN: return room2(t)
    return field(t)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/modoru_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (255, 255, 255), 2); cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (60, 30, 60), 1)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else:
        def fmb(t):
            if TA * 0.2 < t < T_WIN: a = frame(t - 1 / 240).astype(np.uint16) + frame(t).astype(np.uint16) + frame(t + 1 / 240).astype(np.uint16); return (a // 3).astype(np.uint8)
            return frame(t)
        encode(fmb, int(T_END * FPS), out); print(out, T_END, LA, LB)
