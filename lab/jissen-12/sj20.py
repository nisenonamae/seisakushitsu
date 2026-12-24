# sj20「コオバシギ・着いても食べられない」（4-8）— 12月24日に作り直し（下絵の一覧を作り手が見て「一旦それで作ってみて」）
#   ① 4-7 の南アメリカの岸の絵のまま、コオバシギの群れが飛んでくる → カメラがついて上がる → 海の上（小さな地球に道すじ）→ 夕方のデラウェア湾の浜へ下りる（1枚の浜の絵。4-9・4-10 も同じ浜）
#   ② やせた1羽に寄る → 横に断面の板（縮んだ胃・腸・肝臓が元の大きさへ戻る）。全画面の地図と、前の手描きの体の図はやめた。数字は画面に出さない
#   作り手の指摘（12月24日）：「世界地図…山が海岸線はみ出てる」→ 全画面の地図をやめた（地図の道具も直した）。「カブトガニ…等間隔に並んでるわけない／動く感じに」→ hama.py
#   要確認：道すじはおおよそ。断面の中身（どの内臓がどれだけ）は絵としての形。浜の卵のつぶは見えるように大きめ
from dougu import *
import sj14 as E, sj19 as S19, tsunagi as TS, chikyu as CK, hama as HA, kooba as KB
M, T_END = narr('sj20')
T_AGE, T_ORI, T_YORU, T_ITA, T_ITA1 = 1.5, M['この鳥が'] + 0.6, M['90グラム'] + 0.2, M['さっきの'] - 0.2, M['食べるための'] + 1.1
G = CK.make(-58, 2, 180); MICHI = [(-66, -50), (-58, -38), (-48, -25), (-44, -3), (-60, 18), (-72, 30), (-75.2, 39.1)]; GC = (1640, 250)
SHU = (760.0, 800.0)                                              # 主役（やせた1羽）の足もと（浜の絵の座標）
CAM = [(T_ORI, (836.0, 600.0, 1.15)), (T_YORU, (836.0, 600.0, 1.15)), (T_YORU + 2.6, (880.0, 760.0, 2.1)), (T_ITA - 0.3, (880.0, 760.0, 2.1)), (T_ITA + 0.9, (1030.0, 770.0, 2.1)), (T_ITA1, (1030.0, 770.0, 2.1)), (T_END, (760.0, 660.0, 1.3))]
def key(t, ks):
    for (t0, a), (t1, b) in zip(ks, ks[1:]):
        if t <= t1: u = smooth(seg(t, t0, t1)); return tuple(p + (q - p) * u for p, q in zip(a, b))
    return ks[-1][1]
def sora(t):                                                      # 海の上：昼 → 夕方
    im, lv, col = E.umi(t, float(np.interp(t, [0, T_AGE, T_ORI + 1.2], [0.12, 0.12, 0.22]))); HA.mure_sora(im, t, 12, dx=900 * (1 - smooth(seg(t, 0.2, T_AGE + 1.0)))); return im
# 断面の板：上の絵（旅の直後）→ 下の絵（数日後）。ちがう所（内臓）だけを入れ替える
_d = dan('sj20_danmen.png'); assert len(_d) == 2; _h = min(_d[0][0].shape[0], _d[1][0].shape[0]); _w = min(_d[0][0].shape[1], _d[1][0].shape[1]); D0, D1 = [(_x[0][:_h, :_w], _x[1][:_h, :_w]) for _x in _d]
_df = cv2.GaussianBlur((np.abs(D0[0].astype(np.int32) - D1[0]).sum(2) > 60).astype(np.float32), (0, 0), 14); DMK = np.clip(_df * 3.0, 0, 1)[..., None]
PLUM = (58, 40, 46); ITA = (1010, 190, 1860, 800)
def ita(im, t):
    a = smooth(seg(t, T_ITA, T_ITA + 0.4)) * (1 - smooth(seg(t, T_ITA1, T_ITA1 + 0.35)))
    if a <= 0: return im
    lay = im.copy(); x0, y0, x1, y1 = ITA; cv2.rectangle(lay, (x0 + 30, y0), (x1 - 30, y1), PLUM, -1); cv2.rectangle(lay, (x0, y0 + 30), (x1, y1 - 30), PLUM, -1)
    for px, py in ((x0 + 30, y0 + 30), (x1 - 30, y0 + 30), (x0 + 30, y1 - 30), (x1 - 30, y1 - 30)): cv2.circle(lay, (px, py), 30, PLUM, -1, cv2.LINE_AA)
    k = smooth(seg(t, M['だから'] + 0.3, M['元の大きさ'] + 1.6)) * DMK; col = (D0[0] * (1 - k) + D1[0] * k).astype(np.uint8); z = 0.62 + 0.3 * smooth(seg(t, M['飛ぶために'] - 0.2, M['飛ぶために'] + 1.4))      # 「胃も腸も縮めてきた」で内臓へ寄る
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; ox, oy = _w * 0.60, _h * 0.72; e = (z - 0.62) / 0.3; ax, ay = _w / 2 + (ox - _w / 2) * e, _h / 2 + (oy - _h / 2) * e
    Mx = np.float32([[z, 0, cx - ax * z], [0, z, cy - ay * z]]); c = cv2.warpAffine(col, Mx, (W, H), flags=cv2.INTER_LINEAR); al = cv2.warpAffine(D0[1], Mx, (W, H), flags=cv2.INTER_LINEAR); msk = np.zeros((H, W), np.float32); msk[y0 + 14:y1 - 14, x0 + 14:x1 - 14] = 1; al = (al * msk)[..., None]
    lay[:] = (lay * (1 - al) + c * al).astype(np.uint8); return TS.pon(im, lay, ITA, a)
def hama(t):
    cx, cy, z = key(t, CAM); im, P, s = HA.view(cx, cy, z); HA.nami_e(im, P, s, t, 1); HA.tamago(im, P, s, 0.5, 1); HA.tori(im, P, s, t, 9, 0.0, oriru=T_ORI - 0.5)
    q = HA.oku(SHU[1]); sc = 1.15 * q * s / HA.SB; X, Y = P(*SHU); v = (t - T_ORI + 0.2) / 1.3                                            # 主役：降りる → 立つ → 1回つつく → 立ちつくす
    if v < 0: pass
    elif v < 1: e = 1 - (1 - v) ** 2; KB.tobu(im, X + (1 - e) * 600 * q + 20 * sc, Y - (1 - e) ** 1.5 * 430 * q - 150 * sc * (1 - v), sc, t, 0.3, rot=-10 * (1 - v))
    else:
        tk = M['浜には'] + 0.5; u = (t - tk) / 0.5
        if 0 < u < 1: put(im, KB.TSUIBAMU, X, Y, sc, anchor=KB.FT[2], rot=4 * math.sin(u * 9))
        else: put(im, KB.YASE, X, Y, sc, anchor=KB.FT[0], sy=1 + 0.012 * math.sin(t * 4.1))
    im = HA.nuru(im, 1); return ita(im, t)
def frame(t):
    if t < T_AGE:                                                                                                # 4-7 の岸の絵がそのまま続く。群れが右から飛んでくる
        im = S19.minami(S19.T_END + t)[0].copy(); HA.mure_sora(im, t, 12, dx=900 * (1 - smooth(seg(t, 0.2, T_AGE + 1.0)))); return im
    if t < T_AGE + 1.0:
        im = S19.minami(S19.T_END + t)[0]; return TS.miage(im, sora(t), seg(t, T_AGE, T_AGE + 1.0), 620)
    if t < T_ORI:
        im = sora(t); return HA.chikyu_e(im, G, GC[0], GC[1], MICHI, smooth(seg(t, T_AGE + 1.1, T_ORI - 0.2)), smooth(seg(t, T_AGE + 0.8, T_AGE + 1.2)), -58, 2)
    if t < T_ORI + 1.2:
        k = seg(t, T_ORI, T_ORI + 1.2); return HA.chikyu_e(TS.miage(hama(t), sora(t), 1 - k, 380), G, GC[0], GC[1], MICHI, 1.0, 1 - smooth(seg(t, T_ORI + 0.5, T_ORI + 0.9)), -58, 2)
    return hama(t)
if __name__ == '__main__': run(frame, T_END, 'sj20')
