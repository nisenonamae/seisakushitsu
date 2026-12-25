# 現実へ戻る＋sj06：ネズミの景色から部屋へ戻る → 幻灯機の光が消える → 窓へ寄ると、外は春の朝 → 窓を抜けて野原へ → コウノトリが降りてくる
#   作り手（2026-12-16）：「現実に戻る動きは君の案でいい」「コウノトリの場面は今の絵柄でつくりなおす」
# 言葉と画面
#   （12月25日・ログ F が下絵 `shitae_f.py`「それで進めてみていいよ」で作り直し）
#   笑ってしまいますが       → 1-6 の続き：巣穴のまわりから春になり、穴からツバメが飛び出す（setsu3.haru_e・tsubame）
#   ほかに説明のしようが     → 景色が丸の中へ縮んで部屋に戻る。窓の外は、いつのまにか夜。幻灯機の光とろうそくが消える
#   なかったのでしょう       → 窓の外が、同じ景色のまま夜から朝へ（絵を透かして替えない。光だけが変わる）
#   この論争を片づけたのは   → 窓へ寄っていき、窓を抜けて外へ
#   学者ではなく1羽の        → 止まらずに空を見上げる。太陽の前を、1羽の影が横切る
#   コウノトリ〜1822年の春   → 影がゆるい弧をかいて、頭の上を越えていく（真下から見た絵。逆光なので影）
#   ドイツのある地主の       → 下を向くと地主の屋敷。大きな鳥の影が、屋根から野原へすべる
#   降りてきます             → 右の空から本物が来て、翼を立ててブレーキ、草地に降りる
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
TA0 = 1.18; TA = 1.82; LA = 0.3; LB = LA + NA['dur'] + 0.3
MA = {w: LA + v for w, v in NA['marks'].items()}; MB = {w: LB + v for w, v in NB['marks'].items()}
T_OFF = MA['説明の'] + 0.25; T_WIN = MB['学者では'] + 0.25; T_END = LB + NB['dur'] + 0.4

# ---- 部屋 ----
ROOM_ON = S3x.room_img(1.0)                                            # ネズミの影絵が映っている部屋
SOTO = Z3.SOTO; HARU = load(AI + 'sj06_haru.png')
CAM = [(TA, 836, 470.5, Z3.FULL), (T_OFF + 1.55, 836, 470.5, Z3.FULL), (LB + 0.7, 417, 330, 2.3), (T_WIN, 120, 168, 10.6)]   # 左の窓ガラスを抜ける（映写機が前をふさがない）
_ct = [k[0] for k in CAM]; _c = [_P(_ct, [k[i] for k in CAM]) for i in (1, 2)]; _cz = _P(_ct, [math.log(k[3]) for k in CAM])
SO_IN, SO_OUT = 1.13, 1.17
# ---- 窓の外：同じ景色（sj06_haru）の夜 → 夜明け → 朝。光の色だけを変える ----
_hf = HARU.astype(np.float32); _e = np.clip(np.arange(170) / 170.0, 0, 1)[:, None, None]; _hf[:170] = np.median(_hf[:4], axis=(0, 1)) * (1 - _e) + _hf[:170] * _e; ASA = _hf.astype(np.uint8)   # 上のほうを、足す空の色へなじませる（境目の横線を消す）
_gy = np.linspace(0, 1, HARU.shape[0], dtype=np.float32)[:, None, None]
_lm = ((_hf[..., 2] > 222) & (_hf[..., 1] > 165) & (_hf[..., 1] < 222) & (_hf[..., 0] < 158)).astype(np.uint8); _lm[:270] = 0; _lm[655:] = 0; _lm = cv2.morphologyEx(_lm, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(np.float32)
_lg = cv2.GaussianBlur(_lm, (0, 0), 16)[..., None]; _lm = cv2.GaussianBlur(_lm, (0, 0), 0.8)[..., None]                # 屋敷の窓のあかりと、そのにじみ
_yoru = _hf * np.float32((0.60, 0.34, 0.27)) + _gy * np.float32((14, 10, 22)); _yoru = _yoru * (1 - _lm) + np.float32((96, 196, 252)) * _lm + _lg * np.float32((20, 60, 90))
_rs = np.random.RandomState(4)
for _i in range(60):                                                  # 星（屋敷・木・雲にはかけない）
    _x, _y = int(_rs.uniform(0, 1672)), int(_rs.uniform(0, 430)); _r = int(_rs.choice([1, 1, 2]))
    if (_y < 60 or _y > 135 or _x > 540) and (_y < 250 or _x > 760): cv2.circle(_yoru, (_x, _y), _r, (232, 226, 214), -1, cv2.LINE_AA)
_ak = np.exp(-((_gy * 941 - 540) / 170.0) ** 2); _akeru = _hf * np.float32((0.86, 0.74, 0.86)) + _ak * np.float32((-14, 12, 34))
YORU_ = np.clip(_yoru, 0, 255).astype(np.uint8); AKE = np.clip(_akeru, 0, 255).astype(np.uint8)
def soto_e(m):                                                        # m：0 夜 → 0.5 夜明け → 1 朝（同じ絵なので、混ぜても二重にならない）
    if m <= 0: return YORU_
    if m >= 1: return ASA
    return cv2.addWeighted(YORU_, 1 - 2 * m, AKE, 2 * m, 0) if m < 0.5 else cv2.addWeighted(AKE, 2 - 2 * m, ASA, 2 * m - 1, 0)
def outside2(t, vx, vy, Z):
    k = smooth(seg(math.log(10.6 / Z), 0, math.log(10.6 / Z3.FULL))); so = SO_IN + (SO_OUT - SO_IN) * (1 - k)
    wcx, wcy = (Z3.WINC[0] - vx) * Z, (Z3.WINC[1] + 40 - vy) * Z; w = k ** 2.2
    ox, oy = W / 2 + (wcx - W / 2) * w, H / 2 + (wcy - H / 2) * w
    Mo = np.array([[so, 0, ox - 836 * so], [0, so, oy - 470 * so]], np.float32)
    img = soto_e(seg(t, T_L0, T_YK))
    return cv2.warpAffine(img, Mo, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
# ろうそく（作り手・2026-12-16「幻灯機の光が消えるのと同じくらいで、ろうそくの火もアニメーションで消える。そしたら窓からの光が浮かび上がってくる。そして窓の中を見たら…」）
T_C0 = T_OFF + 0.12; T_C1 = T_C0 + 0.5                                 # 火が小さくなって消える
T_L0, T_L1 = T_C1 + 0.1, T_C1 + 1.9; T_YK = T_WIN - 0.15                                   # 暗い部屋に、窓の光が浮かび上がる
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
def _harusora():                                                      # 野原の絵の上に空を 900 行足した1枚（sj07._harusora と同じ作り。sj07 はこのファイルを読むので、写しを置く）
    h = _hf; so = load(AI + 'sj07_sora.png').astype(np.float32); top = np.median(h[:4], axis=(0, 1)); up = np.array((250, 206, 160), np.float32); g = np.linspace(0, 1, 900, dtype=np.float32)[:, None, None]; g = g * g * (3 - 2 * g)
    ex = np.repeat(up * (1 - g) + top * g, 1672, 1);
    med = np.median(so, axis=1, keepdims=True); a = np.clip((np.abs(so - med).sum(2) - 14) / 22, 0, 1); a[610:] = 0; a = cv2.GaussianBlur(cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), (0, 0), 0.8)[..., None]
    y0 = 150; ex[y0:y0 + 620] = ex[y0:y0 + 620] * (1 - a[:620]) + so[:620] * a[:620]; return np.clip(np.vstack([ex, h]), 0, 255).astype(np.uint8)
HSK = _harusora(); HI = (1010.0, -455.0, 60.0)                        # 太陽（野原の絵の座標。空は y が負）
def _hi():
    g = np.zeros((HSK.shape[0], HSK.shape[1]), np.float32); c = (int(HI[0]), int(HI[1] + 900)); cv2.circle(g, c, int(HI[2] * 1.9), 0.5, -1, cv2.LINE_AA); g = cv2.GaussianBlur(g, (0, 0), 38); im = HSK.astype(np.float32); im = im * (1 - g[..., None]) + np.float32((214, 244, 255)) * g[..., None]; im = im.astype(np.uint8); cv2.circle(im, c, int(HI[2]), (224, 249, 255), -1, cv2.LINE_AA); return im
HSH = _hi()
# 真下から見た、翼を広げて滑るコウノトリ（ai/sj06_kou_shita.png・ChatGPT・12月25日）。平らな1枚を、飛ぶ向きに回して、見上げる角度ぶん縦につぶす＝本物の見え方
def _shita():
    t_ = load(AI + 'sj06_kou_shita.png').astype(np.float32); al = np.clip(1 - (np.minimum(t_[..., 0], t_[..., 2]) - t_[..., 1]) / 110.0, 0, 1); al[al < 0.06] = 0; c = np.clip((t_ - (1 - al[..., None]) * np.array((255, 0, 255), np.float32)) / np.maximum(al[..., None], 0.3), 0, 255); return cv2.resize(c, None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA), cv2.resize(al, None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA)
SHO, SHA = _shita(); SPAN = 1640 * 0.6; SHC = (835 * 0.6, 440 * 0.6)     # 翼の端から端まで・重心
_sy = np.zeros(SHA.shape, np.float32); _nk = (SHC[0], 235 * 0.6); _u = np.array((math.cos(math.radians(65.0) - math.pi / 2), math.sin(math.radians(65.0) - math.pi / 2)))
_a, _b = np.array(_nk) + _u * 273 / 262 * 0.32 * SPAN * 0.38, np.array(_nk) - _u * 273 / 262 * 0.32 * SPAN * 0.62; cv2.line(_sy, tuple(int(v) for v in _a), tuple(int(v) for v in _b), 1.0, 7, cv2.LINE_AA)
SHA_Y = np.maximum(SHA, _sy); SHO[_sy > 0.2] = (60, 70, 90)              # 首の槍も入っている（影なので、細い線にしか見えない）
def shita(fr, x, y, span, muki, tsubu, col, koi, al=1.0, bank=1.0):    # muki：飛ぶ向き（度。0＝右、90＝画面の下）。tsubu：縦のつぶれ。koi：影の濃さ（1＝col 1色）
    k = span / SPAN; r = math.radians(muki + 90); c, s_ = math.cos(r), math.sin(r); A = np.array([[k * c * bank, -k * s_], [k * s_ * tsubu * bank, k * c * tsubu]]); M_ = np.float32([[A[0, 0], A[0, 1], x - A[0, 0] * SHC[0] - A[0, 1] * SHC[1]], [A[1, 0], A[1, 1], y - A[1, 0] * SHC[0] - A[1, 1] * SHC[1]]])
    fl = cv2.INTER_AREA if k < 0.5 else cv2.INTER_LINEAR; src = SHA_Y; so = SHO
    if k < 0.45: q = 0.5 if k > 0.2 else 0.25; src = cv2.resize(src, None, fx=q, fy=q, interpolation=cv2.INTER_AREA); so = cv2.resize(so, None, fx=q, fy=q, interpolation=cv2.INTER_AREA); M_[:, :2] /= q
    a = cv2.warpAffine(src, M_, (W, H), flags=cv2.INTER_LINEAR)[..., None] * al
    if a.max() < 0.01: return
    o = cv2.warpAffine(so, M_, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) if koi < 1 else 0; o = o * (1 - koi) + np.float32(col) * koi; fr[:] = (fr * (1 - a) + o * a).astype(np.uint8)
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
_want = 1.3; _lo, _hi_ = 12.5, 200.0                                   # 本物が見えるのは、降りる手前の 1.3 秒だけ（それまでは影で見せる）
for _ in range(40):
    _z0 = (_lo + _hi_) / 2
    if _traj(_z0)[0][-1] < _want: _lo = _z0
    else: _hi_ = _z0
TR = _traj(_z0); T_FL = float(TR[0][-1]); T_B0 = T_TD - T_FL
def fly_at(u):
    X, Y, z = (float(np.interp(u, TR[0], TR[k])) for k in (1, 2, 3)); ppm = PPM1 * Z1 / z
    return CX0 + X * ppm, HY + (HC - Y) * ppm, SC1 * Z1 / z, Y
HZ = 2.3; FLAPS = [(0.0, 0.3)]                         # 羽ばたく区間（全体の割合）。あいだは翼を広げて滑る。0.58 からは降りる滑空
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
_fo = [(T_WIN, 836, 470, SO_OUT), (MB['1羽の'] - 0.35 + 1.5, 900, 470, 1.2), (T_TD, 985, 600, 1.45), (T_END + 0.5, 975, 610, 1.5)]; _END = [float(_P([k[0] for k in _fo], [k[i] for k in _fo])(T_END)) for i in (1, 2, 3)]   # 終わりの画面は前の版と同じ（2-3 がここから続く）
T_KG0, T_KG1 = MB['ドイツの'] + 0.02, MB['土地に'] + 0.12              # 地面をすべる影
FC = [(T_WIN, 836, 470, SO_OUT), (T_WIN + 0.12, 836, 452, SO_OUT), (T_WIN + 1.0, 930, -380, 1.25), (MB['1822年'] - 0.1, 925, -425, 1.38), (MB['1822年'] + 0.75, 895, -470, 1.42), (MB['春'] + 0.05, 870, -470, 1.42), (MB['ドイツの'] + 0.3, 640, 400, 1.42), (T_KG1 + 0.1, 800, 545, 1.42), (T_TD, 975, 602, 1.47), (T_END, *_END), (T_END + 1.0, *_END)]
_ft = [k[0] for k in FC]; _f = [_P(_ft, [k[i] for k in FC]) for i in (1, 2, 3)]
# 空の1羽：ゆるい弧。向き 180度（左へ）→ 上へ（こちらの頭の上へ）。実物は半径 21〜22m・秒速 9.5m・1周 15.5秒（GPS の調べ・PNAS 2008）なので、2.9秒で 80度ほど
T_S0, T_S1 = T_WIN + 0.35, MB['春'] + 0.45
def _ko():
    n = 200; u = np.linspace(0, 1, n); ph = 176 + 84 * (3 * u ** 2 - 2 * u ** 3) ** 0.9; sp = 72 * np.exp(1.6 * u ** 1.2); x = np.zeros(n); y = np.zeros(n)
    for i in range(1, n): v = 8.6 * sp[i] / (n - 1); x[i] = x[i - 1] + v * math.cos(math.radians(ph[i])); y[i] = y[i - 1] + v * math.sin(math.radians(ph[i])) * 0.72
    j = int(n * (T_WIN + 1.08 - T_S0) / (T_S1 - T_S0)); return u, x - x[j] + HI[0], y - y[j] + HI[1] + 6, sp, ph                  # j：太陽の前を通る所
KO = _ko()
KG = [(0.0, 60, 420, 200, 0.42), (0.3, 330, 392, 205, 0.42), (0.40, 470, 500, 200, 0.36), (0.52, 650, 650, 215, 0.34), (0.78, 1090, 770, 290, 0.36), (1.0, 1640, 930, 400, 0.38)]
_kt = [k[0] for k in KG]; _kf = [_P(_kt, [k[i] for k in KG]) for i in (1, 2, 3, 4)]
def _ukeru():                                                         # 影が落ちてよい所：屋根と、地面だけ（壁・木・空にかかると、宙に浮いた線に見える）
    c = _hf[330, 200]; m = (np.abs(_hf - c).sum(2) < 60).astype(np.uint8); m[:225] = 0; m[430:] = 0; m[:, 480:] = 0; m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((15, 15), np.uint8)); m[566:] = 1; return cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)
UKERU = _ukeru()
def field(t):
    z = max(float(_f[2](t)), W / 1672.0); cx = min(max(float(_f[0](t)), W / 2 / z), 1672 - W / 2 / z); cy = min(max(float(_f[1](t)), -900 + H / 2 / z), 941 - H / 2 / z)
    Mo = np.array([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]], np.float32); Ms = Mo.copy(); Ms[1, 2] -= 900 * z
    fr = cv2.warpAffine(HSH, Ms, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); S = lambda x, y: (Mo[0, 0] * x + Mo[0, 2], Mo[1, 1] * y + Mo[1, 2])
    if T_S0 < t < T_S1:                                                 # 空の1羽（逆光の影）
        u = (t - T_S0) / (T_S1 - T_S0); x, y, sp, ph = (float(np.interp(u, KO[0], KO[i])) for i in (1, 2, 3, 4)); sx, sy = S(x, y); shita(fr, sx, sy + 3 * math.sin(t * 2.1), sp * z, ph, 0.72, (92, 58, 52), 0.93, bank=0.94)
    if T_KG0 < t < T_KG1:                                               # 屋根から野原へすべる影
        u = seg(t, T_KG0, T_KG1); x, y, sp, tb = (float(g(u)) for g in _kf); x2, y2 = (float(g(min(u + 0.03, 1.0))) for g in _kf[:2]); sx, sy = S(x, y); gd = y > 560
        b4 = fr.copy(); shita(fr, sx, sy, sp * z, math.degrees(math.atan2((y2 - y) / tb, x2 - x)) if u < 0.97 else 40, tb, (58, 98, 84) if gd else (96, 44, 70), 1.0, al=0.42)
        mk = cv2.warpAffine(UKERU, Mo, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); fr[:] = cv2.blendLinear(fr, b4, mk, 1 - mk)
    stork(fr, t, S, z)
    NEN.draw(fr, 1822, 960, 150, NEN.op(t, MB['1822年'] - 0.15, MB['ドイツの'] + 0.1)); return fr   # 年の札：「1822年」で開き、「ドイツの」で閉じる
def frame(t):
    if t < TA0: return S3x.mouse_frame(S3x.T_END - 0.04 + t)            # 1-6 の続き：春になって、穴からツバメが飛び出す
    if t < TA:
        u = seg(t, TA0, TA); sv = Z3.SOTO; Z3.SOTO = YORU_              # 部屋に戻ると、窓の外は夜
        try: return S2.room_shot(t, 1 - smooth(u), 1.0, S3x.mouse_frame(S3x.T_END - 0.04 + t), 1.0 if u < 0.93 else 0, hiraku=1 - smooth(seg(u, 0.2, 0.95)))
        finally: Z3.SOTO = sv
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
            if TA0 < t < T_WIN: a = frame(t - 1 / 240).astype(np.uint16) + frame(t).astype(np.uint16) + frame(t + 1 / 240).astype(np.uint16); return (a // 3).astype(np.uint8)
            return frame(t)
        encode(fmb, int(T_END * FPS), out); print(out, T_END, LA, LB)
