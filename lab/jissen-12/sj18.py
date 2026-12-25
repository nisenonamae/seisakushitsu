# sj18「どうやって分かったか」（4-6）— 12月24日に作り直し（下絵の一覧を作り手が見て「この流れで」。数字は「13560 km」だけ出す）
#   ① 4-5 の夜の空からカメラが下りる → 1987年の秋のアラスカの岸（1枚の続いた絵）。干潟の若鳥9羽が飛び立ち、カメラは一緒に岬のレーダードームへ。霧が濃くなって鳥は霧に消える（ぶつかる所は見せない）
#   ② 霧が薄れるとドームと観測小屋。明かりの窓へカメラが寄って中へ → 机のトレイの上に体の中の絵（脂肪でいっぱい・内臓が小さい）。人も手も出さない
#   ③ 机の窓の外へ → 2022年、発信機を付けた若鳥が海の上を飛ぶ。右上に小さな地球（アラスカ → タスマニア）と日数の点11個、「13560 km」
#   作り手の指摘（12月24日・前の版）：「画面の暗転、そして波紋、全部突然途切れる」→ 暗転も波紋もやめた。場面は全部カメラの動きでつなぐ
#   要確認：1987年の衝突が霧の中だったかは確かめていない（霧は、ぶつかる所を見せないための絵作り）。小屋・机は想像の絵。道すじはおおよそ。昼夜は3回＋日数の点11個
from dougu import *
import sj15 as F, sj14 as E, sj17 as S17, tsunagi as TS, chikyu as CK, nen as NEN, danmen as DN, hab8 as H8
from PIL import Image, ImageDraw, ImageFont
import subprocess as _sp
from kumi import shadow
M, T_END = narr('sj18')
AL, DM, TK = [cv2.imread(AI + f)[:, :-10] for f in ('sj18_alaska.png', 'sj18_dome.png', 'sj18_tsukue.png')]  # 取り込みのとき右の端に白い線が入るので、端を落とす
DM = np.ascontiguousarray(DM[:, ::-1]); SB = max(W / AL.shape[1], H / AL.shape[0])   # 岬に近づいた絵は左右を返す（遠くの絵と同じく、ドームが左・小屋が右になるように）
def view(img, cx, cy, z):                                        # 絵の (cx, cy) を画面のまん中に、z 倍で。返り値：画面の絵と、絵の点 → 画面の点
    s = SB * z; w, h = W / s, H / s; cx = min(max(cx, w / 2), img.shape[1] - w / 2); cy = min(max(cy, h / 2), img.shape[0] - h / 2)
    Mx = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]]); return cv2.warpAffine(img, Mx, (W, H), flags=cv2.INTER_LINEAR if z > 0.8 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE), (lambda x, y: (W / 2 + (x - cx) * s, H / 2 + (y - cy) * s)), s
def key(t, ks):                                                  # かぎの間を、止まる → 動く → ゆるめる でつなぐ
    for (t0, a), (t1, b) in zip(ks, ks[1:]):
        if t <= t1: u = smooth(seg(t, t0, t1)); return tuple(p + (q - p) * u for p, q in zip(a, b))
    return ks[-1][1]
def _waka(sp):                                                   # 若鳥：赤茶をうすく、灰色がかった色に
    h = cv2.cvtColor(sp[0], cv2.COLOR_BGR2HSV).astype(np.float32); h[..., 1] *= 0.5; h[..., 2] = np.clip(h[..., 2] * 1.06, 0, 255); return (cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2BGR), sp[1])
WT = [_waka(s) for s in F.TOBU]; WS = _waka(F.SP[0]); W8 = H8.wakai()
T_TOBU, T_HIT, T_MADO, T_NAKA, T_SOTO, T_UMI = M['アラスカの半島'] + 0.25, M['ぶつかり'] + 0.1, M['その鳥が'] + 0.1, M['調べて'] - 0.35, M['その後'] - 0.1, M['2022年'] - 0.35
DOME = (971.0, 552.0); WAKA = [(300 + 37 * j + 22 * math.sin(j * 2.1), 770 + 26 * (j % 3) + 9 * math.cos(j * 1.7), 0.13 * j) for j in range(9)]
# 作り手（12月24日・版 20:00）：「変な白モヤからの切り替えはいらない。ただアップしていって、特定のところから不自然じゃないように切り替えるだけでいい」「白もや禁止！！！」「急な場面移転。自然な展開ができてない」
#   → 霧・色で画面をおおう切り替えを全部やめた。①岸の絵をそのままアップしていき、ドームの大きさと場所が合った所で、近づいた絵に替える ②小屋の窓の中に部屋が見えていて、窓へ寄るとそのまま部屋に入る
#     ③机の窓の外に海が見えていて、窓へ寄るとそのまま外に出る ④4-5 の夜の空は、夜が明けてからカメラが下りる（空の色を岸の絵に合わせてから）
ZP = 5.1; PC = (1045.9, 557.7); KZ = 0.22; DC0 = (891.0, 600.0)     # 近づいた絵（DM）は、岸の絵（AL）の岬の所に 1/5.1 の大きさで重なる（DM の DC0 が AL の PC）
# 1枚の絵として寄っていく（作り手「ただアップしていって、不自然じゃないように」）：岸の絵の岬の所に、近づいた絵を細かい絵としてはめこんである。絵を替える瞬間が無い
# はめこむのは、ドーム・台・小屋・手前の地面だけ（空と山は岸の絵のまま。四角い継ぎ目を出さない）。地面の色は岸の絵の岬の色に寄せる
_hs = cv2.cvtColor(DM, cv2.COLOR_BGR2HSV); _Hh, _Ss, _Vv = [_hs[..., i].astype(np.int32) for i in range(3)]; _yy, _xx = np.mgrid[0:DM.shape[0], 0:DM.shape[1]]
_obj = np.zeros(DM.shape[:2], np.uint8); cv2.circle(_obj, (514, 537), 191, 1, -1, cv2.LINE_AA); cv2.rectangle(_obj, (334, 684), (690, 780), 1, -1)                              # ドームと台（絵から測った場所）
cv2.rectangle(_obj, (724, 646), (1010, 780), 1, -1); cv2.fillPoly(_obj, [np.array([(868, 540), (694, 652), (1042, 652)], np.int32)], 1, cv2.LINE_AA)                          # 小屋（壁と屋根）
_dome = _obj; _dai = _obj; _koya = _obj
_ji = ((((_Hh < 24) | (_Hh > 172)) & (_Ss > 105) & (_yy > 742)) | (_yy > 800)).astype(np.uint8); _ji = cv2.morphologyEx(_ji, cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8))
_fe = np.ones(DM.shape[:2], np.float32); _e = 330
for _i in range(_e): _v = (_i / _e) ** 1.3; _fe[-1 - _i, :] = np.minimum(_fe[-1 - _i, :], _v); _fe[:, _i] = np.minimum(_fe[:, _i], _v); _fe[:, -1 - _i] = np.minimum(_fe[:, -1 - _i], _v)
_fm = np.maximum(cv2.GaussianBlur(np.maximum(np.maximum(_dome, _dai), _koya).astype(np.float32), (0, 0), 1.6), cv2.GaussianBlur(_ji.astype(np.float32), (0, 0), 5) * _fe)
def al2dm(x, y): return DC0[0] + (x - PC[0]) * ZP, DC0[1] + (y - PC[1]) * ZP
def dm2al(x, y): return PC[0] + (x - DC0[0]) / ZP, PC[1] + (y - DC0[1]) / ZP
_dw, _dh = int(DM.shape[1] / ZP), int(DM.shape[0] / ZP); _x0, _y0 = [int(round(v)) for v in dm2al(0, 0)]; _sm = cv2.resize(DM, (_dw, _dh), interpolation=cv2.INTER_AREA); _mm = cv2.resize(_fm, (_dw, _dh), interpolation=cv2.INTER_AREA)[..., None]
_ag = AL[_y0 + int(_dh * 0.7):_y0 + _dh, _x0 + int(_dw * 0.2):_x0 + int(_dw * 0.8)].reshape(-1, 3).mean(0); _dg = DM[_ji > 0].reshape(-1, 3).mean(0); _k = (0.45 + 0.55 * _ag / _dg).astype(np.float32)        # 地面の色を岸の絵に寄せる
DM = np.where(_ji[..., None] > 0, np.clip(DM.astype(np.float32) * _k, 0, 255), DM).astype(np.uint8); _sm = cv2.resize(DM, (_dw, _dh), interpolation=cv2.INTER_AREA)
ALC = AL.copy(); _ah = cv2.cvtColor(AL, cv2.COLOR_BGR2HSV); _ayy, _axx = np.mgrid[0:AL.shape[0], 0:AL.shape[1]]                                                   # 岸の絵のもとの小屋は消す（はめこんだ小屋と2つにならないように）
_km = np.zeros(AL.shape[:2], np.uint8); cv2.circle(_km, (972, 545), 41, 255, -1); cv2.rectangle(_km, (930, 570), (1016, 603), 255, -1); ALC = cv2.inpaint(ALC, _km, 7, cv2.INPAINT_TELEA)   # もとのドームを消す（細かい絵のドームが同じ所に入る）
ALC[536:597, 1034:1146] = ALC[536:597, 1150:1151]                                                                       # もとの小屋は、すぐ右の山の色でぬる（横に同じ色がつづく所なので）
_r = ALC[_y0:_y0 + _dh, _x0:_x0 + _dw]; _r[:] = (_r * (1 - _mm) + _sm * _mm).astype(np.uint8)
def misaki(cx, cy, z):
    im, P, s = view(ALC, cx, cy, z)
    if z > 1.6:                                                    # 寄ったら、細かい絵を同じ場所に重ねる
        k = s / ZP; ox, oy = P(*dm2al(0, 0)); Mx = np.float32([[k, 0, ox], [0, k, oy]]); w = cv2.warpAffine(DM, Mx, (W, H), flags=cv2.INTER_AREA if k < 0.7 else cv2.INTER_LINEAR); m = cv2.warpAffine(_fm, Mx, (W, H), flags=cv2.INTER_LINEAR)[..., None]
        im = (im * (1 - m) + w * m).astype(np.uint8)
    return im, P, (lambda x, y: P(*dm2al(x, y))), s
MADO = (825.0, 640.0, 911.0, 722.0); MC = (868.0, 681.0); ZIN = W / (SB * 86.0) * 1.03 * ZP; T_IN = T_NAKA + 0.1; MCA = dm2al(*MC); SIN = max(82.0 * SB * ZIN / ZP / H, 86.0 * SB * ZIN / ZP / W); TORI_E = dm2al(650.0, 540.0)
def zcam(t):
    if t <= T_MADO:
        e = seg(t, T_TOBU, T_HIT) ** 1.6; z = 1.22 * math.exp(math.log(ZP / 1.22) * e) * (math.exp(KZ * (t - T_HIT)) if t > T_HIT else 1.0); c = smooth(seg(t, T_TOBU, T_HIT - 0.4)); return 560.0 + (PC[0] - 560.0) * c, 690.0 + (PC[1] - 690.0) * c, z
    zm = ZP * math.exp(KZ * (T_MADO - T_HIT)); e = seg(t, T_MADO, T_IN); e2 = e * e * (3 - 2 * e); return PC[0] + (MCA[0] - PC[0]) * e2, PC[1] + (MCA[1] - PC[1]) * e2, zm * math.exp(math.log(ZIN / zm) * e ** 1.5)
# 作り手（12月25日・メモ「4-6（9秒）レーダーの丸い建物に当たった描写がない」）：前は、鳥がドームの手前ですっと消えていた（ぶつかる所は見せない、という前の版の考え）
#   → 9羽がドームの手前の面に次々に当たる：当たった所に小さな羽が散り、翼をたたんだ体が少しはね返って、回りながら地面へ落ちて、そのまま横たわる。血や傷は描かない
#   落ちる速さ：ドームの直径を約8mと見て（要確認）、本物の落ち方（1秒で約5m）
HITP = [(-0.62, -0.18), (-0.35, -0.45), (-0.75, 0.12), (-0.48, 0.22), (-0.2, -0.1), (-0.55, -0.5), (-0.3, 0.4), (-0.82, -0.25), (-0.12, -0.6)]; HITD = [(514 + 191 * a_, 537 + 191 * b_) for a_, b_ in HITP]
T_U1 = T_HIT - 0.15; GRV = 470.0; OCHI = flip(W8[5]); OAN = (OCHI[0].shape[1] / 2.0, OCHI[0].shape[0] / 2.0)
def kishi(t):                                                    # ①② 岸 → 岬 → 小屋の窓。若鳥9羽が飛び立って岬のドームへ。カメラは1枚の絵の中を寄っていく
    cx, cy, z = zcam(t); im, P, Pd, s = misaki(cx, cy, z); u = seg(t, T_TOBU, T_U1); kd = s / ZP
    if t > T_TOBU + 0.5: naka_e(im, Pd, MADO, tsukue(max(t, T_IN - 0.01), False) if z > 3.0 else _HEYA, mado=True)                          # 小屋の窓の中に部屋が見えている
    for j, (x0, y0, dp) in sorted(enumerate(WAKA), key=lambda q: q[1][1]):
        uh = 0.9 + 0.03 * (j % 4); uj = min(max((u - 0.03 * (j % 4)) / 0.9, 0.0), 1.0); e = (1 - (1 - uj) ** 3.63 + 0.54 * uj) / 1.54; hx, hy = HITD[j]; ax, ay = dm2al(hx, hy)   # はじめは速く、あとは遠ざかるぶんだけゆっくり（止まらずに当たる）
        x = x0 + (ax - x0) * e; y = y0 + (ay - y0) * e - 150 * math.sin(math.pi * min(uj * 1.6, 1.0)) * 0.5 * (1 - uj ** 3)
        sc = (0.16 - 0.13 * e) * s / SB; X, Y = P(x, y)
        if uj <= 0: put(im, WS, X, Y, sc * 1.25, anchor=F.FT[0], sy=1 - 0.08 * smooth(seg(t, T_TOBU - 0.35 + 0.04 * j, T_TOBU + 0.04 * j)))
        elif uj < 1:
            p = (t * 5.6 + dp * 7) % 1.0; k = F.HORD[int(p * 6)]; sp = flip(WT[k]); an = (sp[0].shape[1] - F.HB[k][0], F.HB[k][1]); put(im, sp, X, Y - 8 * sc * math.sin(2 * math.pi * p), sc, anchor=an, rot=-10 * (1 - e))
        else:
            v = t - (T_TOBU + uh * (T_U1 - T_TOBU)); yg = 808.0 + 8 * (j % 3); tl = math.sqrt(2 * (yg - hy + 14) / GRV) + 0.06; w = min(v / tl, 1.0)
            bx = hx - 46 * (1 - math.exp(-2.4 * min(v, tl))); by = min(hy - 30 * v + 0.5 * GRV * v * v, yg); X, Y = Pd(bx, by); sc = 0.03 * s / SB
            if w >= 1: shadow(im, X, Y + 5 * kd, 36 * kd, 5 * kd, 0.28, col=(70, 60, 80))
            put(im, OCHI, X, Y, sc, anchor=OAN, rot=(360 if j % 2 else -360) * (w * w * (3 - 2 * w)), sy=1.0 if w < 1 else 0.86)
            if v < 0.26:                                           # 当たった所：短い線が5本、ぱっと開いて消える
                X0, Y0 = Pd(hx, hy)
                for q in range(5):
                    an_ = math.radians(200 + 35 * q + 17 * j); r0, r1 = (9 + 60 * v) * kd, (9 + 60 * v + 13 * (1 - v / 0.26)) * kd; cv2.line(im, (int(X0 + r0 * math.cos(an_)), int(Y0 + r0 * math.sin(an_))), (int(X0 + r1 * math.cos(an_)), int(Y0 + r1 * math.sin(an_))), (250, 250, 252), max(int(2.2 * kd), 1), cv2.LINE_AA)
            for q in range(2):                                     # 小さな羽が2枚、ゆれながら落ちて、小さくなって消える
                fv = v - 0.03 * q; fr_ = 1 - fv / 1.25
                if 0 < fv < 1.25:
                    fx, fy = Pd(hx - 14 - 22 * q + 13 * math.sin(fv * 5.5 + q * 2 + j), hy + 6 + (58 + 16 * q) * fv); cv2.ellipse(im, (int(fx), int(fy)), (max(int(6.5 * kd * fr_), 1), max(int(2.6 * kd * fr_), 1)), 40 * math.sin(fv * 5.5 + q + j), 0, 360, (196, 200, 208), -1, cv2.LINE_AA)
    return im
def naka_e(fr, P, rect, inner, mado=False):                                  # 窓（絵の中の四角 rect）の中に、中の場面 inner を見せる。返り値：窓が画面をおおったときの中の場面の倍率
    (X0, Y0), (X1, Y1) = P(rect[0], rect[1]), P(rect[2], rect[3]); sc = max((Y1 - Y0) / H, (X1 - X0) / W); cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    if mado and sc < 0.3:                                        # 遠くの窓：中はピントが合っていない（あかりと机がぼんやり）。窓に近づくと、ピントが合ってくる
        sg = 30.0 * (1 - sc / 0.3) ** 0.8; sm_ = cv2.GaussianBlur(cv2.resize(inner, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA), (0, 0), max(sg / 4, 0.3)); k4 = sc * 4
        w = cv2.warpAffine(sm_, np.float32([[k4, 0, cx - W / 2 * sc], [0, k4, cy - H / 2 * sc]]), (W, H), flags=cv2.INTER_AREA if k4 < 0.6 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    else: w = cv2.warpAffine(inner, np.float32([[sc, 0, cx - W / 2 * sc], [0, sc, cy - H / 2 * sc]]), (W, H), flags=cv2.INTER_AREA if sc < 0.6 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    a, b, c, d = max(int(round(X0)), 0), max(int(round(Y0)), 0), min(int(round(X1)), W), min(int(round(Y1)), H)
    if c > a and d > b:
        q = w[b:d, a:c]
        if mado:                                                 # 壁の厚み：窓の上と左のふちの内がわに影（中へ入るころには消える）
            st = 0.42 * min(max(1 - sc * 1.5, 0.0), 1.0); hh, ww = d - b, c - a; gy = np.clip(1 - (np.arange(hh, dtype=np.float32) + b - Y0) / max((Y1 - Y0) * 0.2, 1), 0, 1)[:, None]; gx = np.clip(1 - (np.arange(ww, dtype=np.float32) + a - X0) / max((X1 - X0) * 0.13, 1), 0, 1)[None, :]
            if st > 0.01: q = (q * (1 - st * np.maximum(gy, gx * 0.8))[..., None]).astype(np.uint8)
        fr[b:d, a:c] = q
    return sc
# 体の断面の絵（トレイの上）：4-5 と同じ絵・同じ作り
TRAY = (935.0, 690.0); T_OUT = M['2022年'] - 0.25; POLY = np.array([(104, 0), (582, 0), (582, 262), (104, 328)], np.int32); WC = (343.0, 164.0); ZOUT = 4.12 * 1.04 / SB; SOUT = 328.0 * SB * ZOUT / H
T_KIRU = M['調べて'] + 0.3; NEKA = (np.clip(W8[5][0].astype(np.float32) * np.array((0.88, 0.95, 1.0), np.float32), 0, 255).astype(np.uint8), W8[5][1])   # トレイの上の若鳥（机のあかりの色）
_pm = np.zeros(TK.shape[:2], np.uint8); cv2.fillPoly(_pm, [POLY], 255, cv2.LINE_AA)
CAM3 = [(T_IN, (900.0, 600.0, 1.0)), (M['内臓だけ'] - 0.2, (925.0, 650.0, 1.22)), (M['内臓だけ'] + 1.3, (TRAY[0] + 75, TRAY[1] + 5, 2.3)), (T_SOTO, (TRAY[0] + 75, TRAY[1] + 5, 2.3)), (T_SOTO + 1.4, (WC[0] + 40, 210.0, 1.6))]
def tsukue(t, yoseru=True):
    hk = math.exp(-((t - M['脂肪で'] - 0.5) / 0.45) ** 2); n = DN.e(1.0, 1.0, hk); bw = 640.0; sc = bw / DN.NW; nh = int(DN.NH * sc); n = cv2.resize(n, (int(bw), nh), interpolation=cv2.INTER_AREA)
    al = cv2.resize(DN.AL, (int(bw), nh), interpolation=cv2.INTER_AREA)[..., None].astype(np.float32) / 255; tk = TK.copy(); x0, y0 = int(TRAY[0] - bw / 2), int(TRAY[1] - nh * 0.66)
    lit = np.clip(n.astype(np.float32) * np.array((0.88, 0.95, 1.0), np.float32), 0, 255); ak = seg(t, T_KIRU, T_KIRU + 0.3); ks = 1.0 if ak >= 1 else ak * (1 + 0.1 * math.sin(math.pi * ak))
    if ak < 0.8:                                                 # 調べる前：トレイの上に、翼をたたんだ若鳥がそのまま横たわっている（窓の外から見えるのもこの姿）
        bx, by = x0 + 350.0, y0 + 300.0; shadow(tk, bx + 10, by + 44, 300, 22, 0.2, col=(60, 70, 90)); put(tk, NEKA, bx, by, 1.69, anchor=(220.0, 45.0))
    if ks > 0.03:                                                # 「調べてみると」：体の中の絵が、その場でふくらんで出る（板と同じ出し方）
        if ks != 1.0: sw, sh_ = max(int(bw * ks), 2), max(int(nh * ks), 2); lit = cv2.resize(lit, (sw, sh_), interpolation=cv2.INTER_AREA); al = cv2.resize(al, (sw, sh_), interpolation=cv2.INTER_AREA)[..., None]; x0, y0 = int(x0 + 350 * (1 - ks)), int(y0 + 300 * (1 - ks))
        else: sw, sh_ = int(bw), nh
        sh = cv2.GaussianBlur(al, (0, 0), 9 * max(ks, 0.2)).reshape(sh_, sw, 1); roi = tk[y0 + 10:y0 + 10 + sh_, x0 + 8:x0 + 8 + sw]; roi[:] = (roi * (1 - 0.22 * sh)).astype(np.uint8)
        roi = tk[y0:y0 + sh_, x0:x0 + sw]; roi[:] = (roi * (1 - al) + lit * al).astype(np.uint8)
    if t <= T_SOTO + 1.4: cx, cy, z = key(t, CAM3)
    else: e = seg(t, T_SOTO + 1.4, T_OUT); e2 = e * e * (3 - 2 * e); z = 1.6 * math.exp(math.log(ZOUT / 1.6) * e ** 1.4); cx, cy = WC[0] + 40 * (1 - e2), 210.0 + (WC[1] - 210.0) * e2
    im, P, s = view(tk, cx, cy, z); m, _, _ = view(_pm, cx, cy, z); X, Y = P(*WC); k = 328.0 * s / H                                         # 机の窓の外：海と夕空（2022年の鳥はここを飛ぶ）
    w = cv2.warpAffine(umi(t), np.float32([[k, 0, X - W / 2 * k], [0, k, Y - H / 2 * k]]), (W, H), flags=cv2.INTER_AREA if k < 0.6 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); mm = m[..., None].astype(np.float32) / 255
    return (im * (1 - mm) + w * mm).astype(np.uint8)
# ---- ③ 2022年：発信機を付けた若鳥 ----
GL = CK.make(175.0, 8.0, 190); MICHI = [(-164, 61), (-170, 38), (-178, 12), (172, -12), (158, -30), (147, -42)]; GX, GY = 1540, 400
_fn = ImageFont.truetype(_sp.run(['fc-match', '-f', '%{file}', 'Poppins:bold'], capture_output=True, text=True).stdout.strip(), 78); _ti = Image.new('L', (560, 110), 0); ImageDraw.Draw(_ti).text((280, 55), '13560 km', font=_fn, fill=255, anchor='mm'); KM = np.asarray(_ti, np.float32) / 255
def hiru(t): return float(np.interp(t, [0, T_OUT, M['5か月'], M['飛びきり'], T_END], [0.24, 0.24, 0.40, 3.05, 3.12]))      # 机の窓の外はずっと夕方。2022年の鳥は夕方に飛び、3回めぐって、朝に着く
BX, BY = 640.0, 470.0
def umi(t):
    im, lv, col = E.umi(t, hiru(t))
    if t < T_OUT - 1.3: return im                                                                                   # 1987年の窓の外：鳥はいない
    p = (t * 5.0) % 1.0; sc = 0.66; y = BY + 9 * math.sin(t * 0.9); yb = y - 9 * sc * math.sin(2 * math.pi * (p - 0.25)); BXt = BX + 1500 * (1 - smooth(seg(t, T_OUT - 1.3, T_OUT + 0.9)))    # 右から飛んできて、画面のまん中へ
    c = tuple(int(v) for v in np.clip(np.array((40.0, 40.0, 46.0)) * np.asarray(lv, np.float32).reshape(-1)[:3].mean(), 0, 255)); bx, by = BXt + 70 * sc, yb - 26 * sc
    cv2.line(im, (int(bx), int(by)), (int(bx + 96 * sc), int(by - 34 * sc - 3 * math.sin(t * 9))), c, 2, cv2.LINE_AA); H8.oku(im, BXt, y, sc, p, lv, sp=W8)                                # 発信機のアンテナ（背中から後ろへ）と若鳥
    a = smooth(seg(t, M['5か月'] - 0.1, M['5か月'] + 0.35)) * (1 - smooth(seg(t, T_END - 0.55, T_END - 0.15)))                # 場面の終わりに地球はその場で閉じる（次の 4-7 へ空がそのまま続く）
    if a > 0:
        lay = im.copy(); CK.oku(lay, GL, GX, GY, MICHI, smooth(seg(t, M['5か月'] + 0.4, M['飛びきり'] - 0.1))); CK.hi(lay, GX, GY + 250, 360, 11, seg(t, M['11日'] - 0.1, M['飛びきり'] - 0.1) * 1.001)
        ka = smooth(seg(t, M['1万3560キロ'] - 0.1, M['1万3560キロ'] + 0.4))
        if ka > 0: roi = lay[GY - 330:GY - 220, GX - 280:GX + 280]; m = (KM * ka)[..., None]; roi[:] = (roi * (1 - m) + np.array((240, 246, 252), np.float32) * m).astype(np.uint8)
        im = TS.pon(im, lay, (GX - 290, GY - 340, GX + 290, GY + 280), a)
    return im
import sj16 as S16
_HEYA = tsukue(T_IN - 0.01, False)
def ato(u):                                                      # 4-6 の続きの空（4-7 の頭で使う）：朝の空が夕方の色へ移り、鳥は飛びつづけ、カメラが下を向くと上へ出ていく
    t = T_END + u; im, lv, col = E.umi(t, float(np.interp(u, [0, 1.2], [3.12, 3.25]))); p = (t * 5.0) % 1.0; sc = 0.66; y = BY + 9 * math.sin(t * 0.9); H8.oku(im, BX, y, sc, p, lv, sp=W8); return im   # 鳥を上へ逃がすのはやめた（12月25日。次の 4-7 のつなぎ furi.miage で、空と一緒に下へ出ていく）
def sora(t):                                                     # 4-5 の続きの空：夜が明けて、空が岸の絵の色に近づく。群れは飛びつづけ、カメラが下を向くと上へ出ていく
    im, lv, col = E.umi(S17.T_END + t, float(np.interp(t, [0, 1.3], [4.5, 4.77]))); up = 0.0   # 雲と波は 4-5 の続きの時刻で（場面の頭で雲が飛んでいた）。群れを上へ逃がすのはやめた（下の furi）
    for dx, dy, dp in sorted(S16.MURE_T, key=lambda m: m[1]):
        p = (t * 5.0 + dp + 0.33) % 1.0; sc = 0.5 * (1 + dy / 900.0); H8.oku(im, S17.LX + dx + 150 * sc, S17.LY + dy + 12 * sc - up + 8 * math.sin((t + S17.T_END) * 0.9 + dp * 6), sc * 1.02, p, lv)
    return im
# 作り手（12月25日・メモ「4-6（1秒）ここバグってる」）：前は、群れが画面の上の端にかかったまま絵を下へずらしていたので、端の1行がのびて、鳥から上へ茶色い棒が出ていた。空と岸が透けて重なる一瞬もあった
#   → 縦に続いた1枚（上から：岸の空・つなぎの空・海の上）を作り、その中をカメラが上へ動いて止まり、下へ動く。群れも雲も朝日も、海と一緒に下へ出ていく。絵はのばさない・透かさない
FA_, FB_, FG_ = 0.95, 2.4, 420
def furi(t):
    k = seg(t, FA_, FB_); a = kishi(t); fill = cv2.GaussianBlur(a[0:1], (0, 0), 160, borderType=cv2.BORDER_REPLICATE).astype(np.float32)          # 岸の絵のいちばん上の空の色（横にならして、すじを出さない）
    if k >= 0.52:
        n = int(round(H * (1 - smooth((k - 0.52) / 0.48))))
        if n <= 0: return a
        g = (np.linspace(0, 1, 90, dtype=np.float32)[:, None, None]) * 1.0; wb = min(n / 240.0, 1.0); a2 = a.astype(np.float32); a2[:90] = a2[:90] * (1 - wb * (1 - g)) + fill * (wb * (1 - g))
        out = np.repeat(fill, H, axis=0); out[n:] = a2[:H - n]; return out.astype(np.uint8)
    b = sora(t).astype(np.float32); top = np.median(b[0:3].reshape(-1, 3), axis=0); g = np.linspace(0, 1, 70, dtype=np.float32)[:, None, None]; b[:70] = top * (1 - g) + b[:70] * g    # 上の端にかかった雲は、すっと空の色へ
    gg = np.linspace(0, 1, FG_, dtype=np.float32)[:, None, None]; gg = gg * gg * (3 - 2 * gg); mid = fill * (1 - gg) + top * gg
    y = int(round((H + FG_) * (1 - smooth(k / 0.52)))); return np.vstack([np.repeat(fill, H, axis=0), mid, b]).astype(np.uint8)[y:y + H]
def zoom(im, z):
    return im if z <= 1.001 else cv2.warpAffine(im, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def frame(t):
    if t < FA_: fr = sora(t)                                                                                     # 4-5 の夜の海の上。夜が明ける
    elif t < FB_: fr = furi(t)                                                                                   # カメラが空を見上げ、下を向くと、アラスカの岸（1987年）
    elif t < T_IN: fr = kishi(t)                                                                                 # 1枚の絵の中を、岸 → 岬 → 小屋の窓へ寄っていく
    elif t < T_OUT: fr = zoom(tsukue(t), 1 + (SIN - 1) * (1 - smooth(seg(t, T_IN, T_IN + 0.9))))                 # 窓が画面いっぱいになったら、そのまま部屋の中（少し引く）
    else: fr = zoom(umi(t), 1 + (SOUT - 1) * (1 - smooth(seg(t, T_OUT, T_OUT + 0.9))))                           # 机の窓が画面いっぱいになったら、そのまま外
    if t < T_HIT + 1.2: NEN.draw(fr, 1987, 960, 150, NEN.op(t, M['1987年'] - 0.1, M['アラスカの半島'] + 0.5))
    if t > T_OUT - 0.2: NEN.draw(fr, 2022, 960, 150, NEN.op(t, M['2022年'] - 0.05, M['5か月'] - 0.2))
    return fr
if __name__ == '__main__': run(frame, T_END, 'sj18')
