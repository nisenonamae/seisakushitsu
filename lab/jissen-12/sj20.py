# sj20「コオバシギ・着いても食べられない」（4-8）— 12月24日に作り直し（下絵の一覧を作り手が見て「一旦それで作ってみて」）
#   ① 4-7 の南アメリカの岸の絵のまま、コオバシギの群れが飛んでくる → カメラがついて上がる → 海の上（小さな地球に道すじ）→ 夕方のデラウェア湾の浜へ下りる（1枚の浜の絵。4-9・4-10 も同じ浜）
#   ② やせた1羽に寄る → 横に断面の板（縮んだ胃・腸・肝臓が元の大きさへ戻る）。全画面の地図と、前の手描きの体の図はやめた。数字は画面に出さない
#   作り手の指摘（12月24日）：「世界地図…山が海岸線はみ出てる」→ 全画面の地図をやめた（地図の道具も直した）。「カブトガニ…等間隔に並んでるわけない／動く感じに」→ hama.py
#   要確認：道すじはおおよそ。断面の中身（どの内臓がどれだけ）は絵としての形。浜の卵のつぶは見えるように大きめ
from dougu import *
import sj14 as E, sj19 as S19, tsunagi as TS, chikyu as CK, hama as HA, kooba as KB, furi as FR
M, T_END = narr('sj20')
T_AGE, T_ORI, T_YORU, T_ITA, T_ITA1 = 1.5, M['この鳥が'] + 0.6, M['90グラム'] + 0.2, M['さっきの'] - 0.2, M['食べるための'] + 1.1
G = CK.make(-58, 2, 180); MICHI = [(-66, -50), (-58, -38), (-48, -25), (-44, -3), (-60, 18), (-72, 30), (-75.2, 39.1)]; GC = (1640, 250)
SHU = (760.0, 800.0)                                              # 主役（やせた1羽）の足もと（浜の絵の座標）
CAM = [(T_ORI, (836.0, 600.0, 1.15)), (T_YORU, (836.0, 600.0, 1.15)), (T_YORU + 2.6, (880.0, 760.0, 2.1)), (T_ITA - 0.3, (880.0, 760.0, 2.1)), (T_ITA + 0.9, (1030.0, 770.0, 2.1)), (T_ITA1, (1030.0, 770.0, 2.1)), (T_END, (760.0, 660.0, 1.3))]
def key(t, ks):
    for (t0, a), (t1, b) in zip(ks, ks[1:]):
        if t <= t1: u = smooth(seg(t, t0, t1)); return tuple(p + (q - p) * u for p, q in zip(a, b))
    return ks[-1][1]
def sora(t, mure=True):                                           # 海の上：昼 → 夕方
    im, lv, col = E.umi(t, float(np.interp(t, [0, T_AGE, T_ORI + 1.2], [0.12, 0.12, 0.22])))
    if mure: HA.mure_sora(im, t, 12, dx=900 * (1 - smooth(seg(t, 0.2, T_AGE + 1.0))))
    return im
# 断面の板（12月25日・ログ F。メモ「4-8（16秒）図が見切れてるし、臓器を小さくするところ深掘れるでしょ」）
#   見切れ：前は ①2枚の絵の小さいほうの高さ（520）で切っていて、おなかの下が平らに切れていた（下の段の絵は、取りこみのとき絵の下の端で切れている）②内臓へ寄って、頭と翼が板からはみ出していた
#     → 土台は上の段の絵をまるごと（570）。下の段の絵からは内臓だけを切り出して使う。板を広げて、鳥の全体をいつも板の中に入れる（寄らない）
#   深掘り：前は、縮んだ内臓 → 元の内臓を溶かして入れかえるだけ → 胃・腸・肝臓が「縮む」（飛ぶために）→「元の大きさに戻る」（最初の数日）を、形そのものを小さく・大きくして見せる
_d = dan('sj20_danmen.png'); assert len(_d) == 2; _h, _w = _d[0][0].shape[:2]; D0 = _d[0]; _hb = min(_d[1][0].shape[0], _h); _wb = min(_d[1][0].shape[1], _w)
_kin = np.median(D0[0][430:460, 850:900].reshape(-1, 3), axis=0); _box = np.zeros((_h, _w), np.uint8); _box[405:490, 640:850] = 1
_ko = ((np.abs(D0[0].astype(np.int32) - _kin).sum(2) > 55) & (_box > 0)).astype(np.uint8); _ko = cv2.dilate(_ko, np.ones((9, 9), np.uint8)); BASE = cv2.inpaint(D0[0], _ko * 255, 7, cv2.INPAINT_TELEA)        # 土台：縮んだ内臓をぬり消した体（まわりの筋肉の色で）
_b1 = np.zeros((_h, _w, 3), np.uint8); _b1[:_hb, :_wb] = _d[1][0][:_hb, :_wb]; _bx = np.zeros((_h, _w), np.float32); _bx[350:_hb - 2, 600:975] = 1
_oa = np.clip((np.abs(_b1.astype(np.int32) - BASE).sum(2) - 20) / 26.0, 0, 1).astype(np.float32) * _bx; _oa = cv2.morphologyEx(_oa, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); _n, _l, _st, _ = cv2.connectedComponentsWithStats((_oa > 0.5).astype(np.uint8))
_keep = np.isin(_l, [i for i in range(1, _n) if _st[i][4] > 900]); ORG = (_b1, cv2.GaussianBlur(_oa * _keep, (0, 0), 0.8)); OC = (735.0, 447.0); OK0 = 0.4                                                  # 下の段の絵の内臓（胃・腸・肝臓）。OC を中心に OK0 倍にすると、縮んだ大きさ
PLUM = (58, 40, 46); ITA = (900, 170, 1880, 830); IZ = 0.78
def naizou(t):                                                    # 内臓の大きさ：元の大きさ → 「飛ぶために胃も腸も縮めてきた」で縮む → 「だから最初の数日は…元の大きさに戻す」でゆっくり戻る
    return 1 - (1 - OK0) * smooth(seg(t, M['飛ぶために'] + 0.15, M['飛ぶために'] + 1.35)) * (1 - smooth(seg(t, M['だから'] + 0.5, M['元の大きさ'] + 1.7)))
def ita(im, t):
    a = smooth(seg(t, T_ITA, T_ITA + 0.4)) * (1 - smooth(seg(t, T_ITA1, T_ITA1 + 0.35)))
    if a <= 0: return im
    lay = im.copy(); x0, y0, x1, y1 = ITA; cv2.rectangle(lay, (x0 + 30, y0), (x1 - 30, y1), PLUM, -1); cv2.rectangle(lay, (x0, y0 + 30), (x1, y1 - 30), PLUM, -1)
    for px, py in ((x0 + 30, y0 + 30), (x1 - 30, y0 + 30), (x0 + 30, y1 - 30), (x1 - 30, y1 - 30)): cv2.circle(lay, (px, py), 30, PLUM, -1, cv2.LINE_AA)
    f = naizou(t); Mo = np.float32([[f, 0, OC[0] * (1 - f)], [0, f, OC[1] * (1 - f)]]); oc = cv2.warpAffine(ORG[0], Mo, (_w, _h), flags=cv2.INTER_AREA if f < 0.7 else cv2.INTER_LINEAR); oa = cv2.warpAffine(ORG[1], Mo, (_w, _h), flags=cv2.INTER_LINEAR)[..., None]
    col = (BASE * (1 - oa) + oc * oa).astype(np.uint8); z = IZ; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    Mx = np.float32([[z, 0, cx - _w / 2 * z], [0, z, cy - _h / 2 * z]]); c = cv2.warpAffine(col, Mx, (W, H), flags=cv2.INTER_AREA); al = cv2.warpAffine(D0[1], Mx, (W, H), flags=cv2.INTER_AREA); msk = np.zeros((H, W), np.float32); msk[y0 + 14:y1 - 14, x0 + 14:x1 - 14] = 1; al = (al * msk)[..., None]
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
    if t < T_AGE + 1.0:                                                                                          # 4-7 の岸の絵がそのまま続く。群れが右から飛んでくる → カメラは群れを追って空を見上げ、下を向くと海の上
        im = S19.minami(S19.T_END + t)[0].copy(); k = seg(t, T_AGE, T_AGE + 1.0)
        if k > 0: im = cv2.warpAffine(im, np.float32([[1, 0, 820 * smooth(k / 0.42)], [0, 1, 0]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)   # 群れを追って左へもふる：右の木は横へ出ていく（上の端で木が切れない。左の端は空と海だけなので、そのまま続ける）
        fr = im if t < T_AGE else FR.miage(im, sora(t, False), k)   # 12月25日・メモ「鳥が消えてる」「被ってるし動きも変」：群れは場面と一緒に流さず、ずっと画面の上に描く（前は入れかわりの間に消えて、うすく重なって出ていた）
        HA.mure_sora(fr, t, 12, dx=900 * (1 - smooth(seg(t, 0.2, T_AGE + 1.0)))); return fr
    if t < T_ORI:
        im = sora(t); return HA.chikyu_e(im, G, GC[0], GC[1], MICHI, smooth(seg(t, T_AGE + 1.1, T_ORI - 0.2)), smooth(seg(t, T_AGE + 0.8, T_AGE + 1.2)), -58, 2)
    if t < T_ORI + 1.2:
        k = seg(t, T_ORI, T_ORI + 1.2); return HA.chikyu_e(FR.miage(sora(t), hama(t), k), G, GC[0], GC[1], MICHI, 1.0, 1 - smooth(seg(t, T_ORI + 0.5, T_ORI + 0.9)), -58, 2)
    return hama(t)
if __name__ == '__main__': run(frame, T_END, 'sj20')
