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
T_TOBU, T_HIT, T_MADO, T_NAKA, T_SOTO, T_UMI = M['アラスカの半島'] + 0.25, M['ぶつかり'] + 0.1, M['その鳥が'] + 0.2, M['調べて'] - 0.35, M['その後'] - 0.1, M['2022年'] - 0.35
DOME = (971.0, 552.0); WAKA = [(300 + 37 * j + 22 * math.sin(j * 2.1), 770 + 26 * (j % 3) + 9 * math.cos(j * 1.7), 0.13 * j) for j in range(9)]
CAM1 = [(0.0, (540.0, 690.0, 1.22)), (T_TOBU, (560.0, 690.0, 1.22)), (T_HIT, (DOME[0] - 40, DOME[1] + 20, 2.3))]
def kiri(t): return float(np.interp(t, [0, M['9羽'] - 0.6, M['レーダー'] + 0.2, T_HIT, T_HIT + 0.3, T_MADO + 0.5], [0.05, 0.10, 0.45, 0.96, 0.96, 0.10]))
def fog(im, a):
    g = np.linspace(1.0, 0.72, H, dtype=np.float32)[:, None, None] * a; return (im * (1 - g) + np.array((236, 232, 230), np.float32) * g).astype(np.uint8)
def kishi(t):                                                    # ① 岸：若鳥9羽が飛び立って岬のドームへ。カメラは一緒に動く
    cx, cy, z = key(t, CAM1); im, P, s = view(AL, cx, cy, z); u = seg(t, T_TOBU, T_HIT); a = kiri(t)
    for j, (x0, y0, dp) in sorted(enumerate(WAKA), key=lambda q: q[1][1]):
        uj = min(max((u - 0.03 * (j % 4)) / 0.9, 0.0), 1.0); e = uj * uj * (3 - 2 * uj); x = x0 + (DOME[0] - 60 + 12 * (j % 3) - x0) * e; y = y0 + (DOME[1] - 10 + 7 * (j % 4) - y0) * e - 150 * math.sin(math.pi * min(uj * 1.6, 1.0)) * 0.5
        sc = (0.16 - 0.10 * e) * s / SB; X, Y = P(x, y); al = 1 - min(1.0, a * 1.15) * e
        if uj <= 0: put(im, WS, X, Y, sc * 1.25, anchor=F.FT[0], sy=1 - 0.08 * smooth(seg(t, T_TOBU - 0.35 + 0.04 * j, T_TOBU + 0.04 * j)))
        elif al > 0.04:
            p = (t * 5.6 + dp * 7) % 1.0; k = F.HORD[int(p * 6)]; sp = flip(WT[k]); an = (sp[0].shape[1] - F.HB[k][0], F.HB[k][1])          # 右（岬）へ飛ぶ
            lay = im if al > 0.98 else im.copy(); put(lay, sp, X, Y - 8 * sc * math.sin(2 * math.pi * p), sc, anchor=an, rot=-10 * (1 - e))
            if lay is not im: im[:] = cv2.addWeighted(im, 1 - al, lay, al, 0)
    return fog(im, a)
MADO = (880.0, 681.0); CAM2 = [(T_HIT, (790.0, 600.0, 1.0)), (T_MADO, (830.0, 610.0, 1.06)), (T_NAKA + 0.1, (MADO[0], MADO[1], 16.0))]
def dome(t):                                                     # ② 霧が薄れるとドームと小屋 → 明かりの窓へ寄る
    cx, cy, z = key(t, CAM2); z = math.exp(np.interp(t, [T_MADO, T_NAKA + 0.1], [math.log(1.06), math.log(16.0)])) if t > T_MADO else z; im, P, s = view(DM, cx, cy, z); return fog(im, kiri(t))
# 体の中の絵（トレイの上）：sj17 と同じ絵・同じ作り
TRAY = (935.0, 690.0); CAM3 = [(T_NAKA, (900.0, 600.0, 1.0)), (M['内臓だけ'] - 0.2, (925.0, 650.0, 1.22)), (M['内臓だけ'] + 1.3, (TRAY[0] + 75, TRAY[1] + 5, 2.3)), (T_SOTO, (TRAY[0] + 75, TRAY[1] + 5, 2.3)), (T_SOTO + 1.5, (345.0, 190.0, 1.5)), (T_UMI + 0.25, (345.0, 150.0, 7.0))]
def tsukue(t):
    hk = math.exp(-((t - M['脂肪で'] - 0.5) / 0.45) ** 2); n = DN.e(1.0, 1.0, hk); bw = 640.0; sc = bw / DN.NW; nh = int(DN.NH * sc); n = cv2.resize(n, (int(bw), nh), interpolation=cv2.INTER_AREA)
    al = cv2.resize(DN.AL, (int(bw), nh), interpolation=cv2.INTER_AREA)[..., None].astype(np.float32) / 255; tk = TK.copy(); x0, y0 = int(TRAY[0] - bw / 2), int(TRAY[1] - nh * 0.66)
    sh = cv2.GaussianBlur(al, (0, 0), 9).reshape(nh, int(bw), 1); roi = tk[y0 + 10:y0 + 10 + nh, x0 + 8:x0 + 8 + int(bw)]; roi[:] = (roi * (1 - 0.22 * sh)).astype(np.uint8)   # トレイに落ちる影
    roi = tk[y0:y0 + nh, x0:x0 + int(bw)]; lit = np.clip(n.astype(np.float32) * np.array((0.88, 0.95, 1.0), np.float32), 0, 255); roi[:] = (roi * (1 - al) + lit * al).astype(np.uint8)          # スタンドの光の色に少し寄せる
    cx, cy, z = key(t, CAM3); im, P, s = view(tk, cx, cy, z); return im
# ---- ③ 2022年：発信機を付けた若鳥 ----
GL = CK.make(175.0, 8.0, 190); MICHI = [(-164, 61), (-170, 38), (-178, 12), (172, -12), (158, -30), (147, -42)]; GX, GY = 1540, 400
_fn = ImageFont.truetype(_sp.run(['fc-match', '-f', '%{file}', 'Poppins:bold'], capture_output=True, text=True).stdout.strip(), 78); _ti = Image.new('L', (560, 110), 0); ImageDraw.Draw(_ti).text((280, 55), '13560 km', font=_fn, fill=255, anchor='mm'); KM = np.asarray(_ti, np.float32) / 255
def hiru(t): return float(np.interp(t, [T_UMI, M['5か月'], M['飛びきり'], T_END], [0.24, 0.42, 3.05, 3.12]))      # 夕方に飛び立ち、3回めぐって、朝に着く
BX, BY = 640.0, 470.0
def umi(t):
    im, lv, col = E.umi(t, hiru(t)); p = (t * 5.0) % 1.0; sc = 0.66; y = BY + 9 * math.sin(t * 0.9); yb = y - 9 * sc * math.sin(2 * math.pi * (p - 0.25))
    c = tuple(int(v) for v in np.clip(np.array((40.0, 40.0, 46.0)) * np.asarray(lv, np.float32).reshape(-1)[:3].mean(), 0, 255)); bx, by = BX + 70 * sc, yb - 26 * sc
    cv2.line(im, (int(bx), int(by)), (int(bx + 96 * sc), int(by - 34 * sc - 3 * math.sin(t * 9))), c, 2, cv2.LINE_AA); H8.oku(im, BX, y, sc, p, lv, sp=W8)                                # 発信機のアンテナ（背中から後ろへ）と若鳥
    a = smooth(seg(t, M['5か月'] - 0.1, M['5か月'] + 0.35))
    if a > 0:
        lay = im.copy(); CK.oku(lay, GL, GX, GY, MICHI, smooth(seg(t, M['5か月'] + 0.4, M['飛びきり'] - 0.1))); CK.hi(lay, GX, GY + 250, 360, 11, seg(t, M['11日'] - 0.1, M['飛びきり'] - 0.1) * 1.001)
        ka = smooth(seg(t, M['1万3560キロ'] - 0.1, M['1万3560キロ'] + 0.4))
        if ka > 0: roi = lay[GY - 330:GY - 220, GX - 280:GX + 280]; m = (KM * ka)[..., None]; roi[:] = (roi * (1 - m) + np.array((240, 246, 252), np.float32) * m).astype(np.uint8)
        im = TS.pon(im, lay, (GX - 290, GY - 340, GX + 290, GY + 280), a)
    NEN.draw(im, 2022, 960, 150, NEN.op(t, M['2022年'] - 0.1, M['5か月'] - 0.2)); return im
_PRE = S17.frame(S17.T_END - 0.04)
def frame(t):
    if t < 0.8: fr = TS.tsuri(kishi(t), _PRE, 1 - seg(t, 0, 0.8), 640)                                           # 4-5 の夜の空からカメラが下りると、昔のアラスカの岸
    elif t < T_HIT + 0.12: fr = kishi(t)
    elif t < T_NAKA + 0.1: fr = dome(t)                                                                          # 霧がいちばん濃い所で、岬に近づいた絵へ（同じ場所）
    elif t < T_UMI + 0.25: fr = tsukue(t)
    else: fr = umi(t)
    k = math.exp(-((t - T_NAKA - 0.1) / 0.3) ** 2)                                                              # 窓の明かりが画面いっぱいになって、中へ
    if k > 0.01: fr = cv2.addWeighted(fr, 1 - k, np.full_like(fr, (96, 196, 250)), k, 0)
    k = math.exp(-((t - T_UMI - 0.25) / 0.28) ** 2)                                                             # 机の窓の夕空が画面いっぱいになって、外へ
    if k > 0.01: fr = cv2.addWeighted(fr, 1 - k, np.full_like(fr, (172, 160, 226)), k, 0)
    if t < T_HIT + 1.2: NEN.draw(fr, 1987, 960, 150, NEN.op(t, M['1987年'] - 0.1, M['アラスカの半島'] + 0.5))
    return fr
if __name__ == '__main__': run(frame, T_END, 'sj18')
