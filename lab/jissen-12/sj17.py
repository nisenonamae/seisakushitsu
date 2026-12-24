# sj17「体を作り変える」（4-5）— 12月24日に作り直し（下絵の一覧を作り手が見て「この流れで」）
#   ① 秋のツンドラ（4-4 と同じ場所。色が夏から秋へ）→ 親鳥が飛び立つ ② カメラが一緒に上がり、太平洋の上を飛ぶ群れ。右上に小さな地球（道すじ・10日ぶんの点）
#   ③ 先頭の1羽に寄る → 右に「体の中」の板がぽんと出る（脂肪が皮の下から広がる／人の影のたとえ 60 のうち 33／内臓が縮む／脂肪が光る）④ 板が閉じてカメラが引く。夜の海を飛びつづける
#   地図だけの画面・体の図だけの画面はやめた（作り手「地図上で手抜きするんじゃなくて」「場面はつなげる」）。語りは変えていない
#   下絵とのちがい：①は「岸に群れが集まる」でなく、巣の親鳥が飛び立って空で群れになる（4-4 の最後の絵からそのまま続けるため）。
#     ③は「同じ鳥が透ける」でなく、鳥のすぐ横に板を出す（オオソリハシシギは羽ばたき続ける鳥で体が上下に動くので、重ねると中身がずれて見える）。昼夜は10回でなく3回＋日数の点10個（10回は速すぎてちらつく）
#   要確認：体の中の絵は説明のための形（本物の配置ではない）。道すじはおおよそ。人の影の脂肪の割合は語りの数字（60 のうち 33）のまま
from dougu import *
import sj15 as F, sj14 as E, sj16 as S16, tsunagi as TS, chikyu as CK
M, T_END = narr('sj17')
T_UP, T_YORI, T_ITA, T_ITA1 = M['来た道'] + 0.55, M['それを'] - 0.1, M['それを'] + 1.0, M['研究者'] + 0.1
# ---- ① 秋のツンドラ ----
def _aki(im):                                                      # 草の黄緑を枯れ草の色へ／巣は空に（ひなは巣立った）。同じ絵の季節が進む
    im = im.copy(); x0, y0, x1, y1 = 590, 752, 805, 896; c = im[y0:y1, x0:x1]; hh = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
    yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0]; eg = ((hh[..., 2] > 128) & ((hh[..., 1] > 95) | (hh[..., 0] > 27)) & ((((xx - 107) / 100.0) ** 2 + ((yy - 70) / 64.0) ** 2) < 1)).astype(np.uint8)     # 卵（明るくて色の濃い所。わらは色がうすいので残る）
    eg = cv2.dilate(cv2.morphologyEx(eg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), np.ones((11, 11), np.uint8)); p = cv2.inpaint(c, eg * 255, 9, cv2.INPAINT_TELEA)
    dk = np.median(p[eg > 0].reshape(-1, 3)[np.argsort(p[eg > 0].reshape(-1, 3).sum(1))[:400]], axis=0); q = cv2.GaussianBlur(p, (0, 0), 14).astype(np.float32) * 0.45 + dk * 0.55      # ならして、くぼみの暗い色に寄せる
    w = cv2.GaussianBlur(eg.astype(np.float32), (0, 0), 3)[..., None]; c[:] = (p * (1 - w) + q * w).astype(np.uint8)
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32); g = np.clip(1 - np.abs(h[..., 0] - 31) / 15.0, 0, 1) * np.clip((h[..., 1] - 60) / 40.0, 0, 1)
    h[..., 0] = h[..., 0] * (1 - g) + 13 * g; h[..., 1] = np.clip(h[..., 1] * (1 + 0.18 * g), 0, 255); h[..., 2] = np.clip(h[..., 2] * (1 - 0.08 * g), 0, 255)
    o = cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2BGR); return cv2.addWeighted(o, 0.9, np.full_like(o, (110, 165, 240)), 0.1, 0)
TD0, TD1 = S16.TD, _aki(S16.TD); NX, NY = S16.NEST[0] + 190, S16.NEST[1] + 40; LX, LY = 610.0, 440.0
def tundra(t, tori=True):
    k = smooth(seg(t, 0.1, 2.3)); im = cv2.addWeighted(TD0, 1 - k, TD1, k, 0)
    if tori and t < T_UP - 0.45:
        c = smooth(seg(t, T_UP - 0.75, T_UP - 0.45)); put(im, F.SP[0], NX, NY, 0.8, anchor=F.FT[0], sy=(1 + 0.012 * math.sin(t * 5)) * (1 - 0.09 * c))   # 飛び立つ前に少し沈む
    return im
def shuyaku(im, t, lv=1.0):                                        # 飛び立って、空の群れの先頭になる1羽（地面の絵と空の絵の入れかわりの上に描く）
    u = seg(t, T_UP - 0.45, T_UP + 0.7); e = smooth(u); p = (t * 5.0) % 1.0; k = F.HORD[int(p * 6)]
    x = NX + (LX - NX) * e; y = NY - 60 - (NY - 60 - LY) * (1 - (1 - u) ** 2); sc = 0.8 + (0.5 - 0.8) * e
    put(im, E.hikari(F.TOBU[k], lv), x, y - 10 * sc * math.sin(2 * math.pi * (p - 0.3)), sc, anchor=F.HB[k], rot=14 * (1 - e)); return im
# ---- ② 海の上を飛ぶ ----
def hiru(t): return float(np.interp(t, [0, T_UP, T_YORI, T_ITA1, T_END], [1.00, 1.00, 3.95, 4.32, 4.50]))    # 昼と夜：昼に飛び立ち、飛んでいる間に3回めぐり、最後は夜
GL = CK.make(-175.0, 12.0, 190); MICHI = [(-164, 61), (-168, 40), (-172, 15), (-177, -10), (176, -37)]; GX, GY = 1560, 330
def cam(t):                                                        # 先頭の鳥の画面の上の場所と、寄りの倍率
    a = smooth(seg(t, T_YORI, T_YORI + 1.5)) * (1 - smooth(seg(t, T_ITA1 + 0.25, T_ITA1 + 1.6))); return LX + (500 - LX) * a, LY + (520 - LY) * a, 1 + 1.25 * a
def tobi(t, sento=True):
    ph = hiru(t); im, lv, col = E.umi(t, ph); sx, sy, z = cam(t)
    if z > 1.001: im = cv2.warpAffine(im, np.float32([[z, 0, sx - LX * z], [0, z, sy - LY * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    yose = smooth(seg(t, T_UP + 0.2, T_UP + 2.2))                  # 仲間が後ろから集まって、くの字の列になる
    for dx, dy, dp in sorted(S16.MURE_T, key=lambda m: m[1]):
        if dx == 0 and not sento: continue
        p = (t * 5.0 + dp) % 1.0; k = F.HORD[int(p * 6)]; sc = 0.5 * (1 + dy / 900.0) * z; ox = (1 - yose) * (1250 + dx * 1.6) if dx else 0      # 鳥は左へ飛ぶ。仲間は後ろ（右）から追いついてくる
        put(im, E.hikari(F.TOBU[k], lv), sx + (dx + ox) * z, sy + dy * z - 10 * sc * math.sin(2 * math.pi * (p - 0.3)) + 8 * z * math.sin(t * 0.9 + dp * 6), sc, anchor=F.HB[k])
    a = smooth(seg(t, M['アラスカから'] - 0.2, M['アラスカから'] + 0.25)) * (1 - smooth(seg(t, T_YORI - 0.1, T_YORI + 0.3)))
    if a > 0:                                                      # 小さな地球：道すじ（アラスカ → ニュージーランド）と、日数の点10個
        lay = im.copy(); CK.oku(lay, GL, GX, GY, MICHI, smooth(seg(t, M['アラスカから'] + 0.3, M['ニュージーランド'] + 1.6)))
        CK.hi(lay, GX, GY + 250, 330, 10, seg(t, M['途中で'] + 0.2, M['10日'] + 1.2) * 1.001); im = TS.pon(im, lay, (GX - 210, GY - 210, GX + 210, GY + 280), a)
    return im, lv
# ---- ③ 体の中（板）----
NK = cv2.imread(AI + 'sj17_naka.png'); _b, _g, _r = [NK[..., i].astype(np.int32) for i in range(3)]
A_ = ((np.abs(_b - 255) + _g + np.abs(_r - 255)) > 110).astype(np.uint8)                                       # マゼンタでない所＝鳥
_h = cv2.cvtColor(NK, cv2.COLOR_BGR2HSV); Y_ = ((_h[..., 0] > 14) & (_h[..., 0] < 36) & (_h[..., 1] > 80) & (_h[..., 2] > 150) & (A_ > 0)).astype(np.uint8)   # 脂肪（黄色）
Y_ = cv2.morphologyEx(Y_, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); _n, _lab, _st, _ = cv2.connectedComponentsWithStats(Y_); Y_ = (_lab == 1 + int(np.argmax(_st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
_ff = Y_.copy(); _m = np.zeros((Y_.shape[0] + 2, Y_.shape[1] + 2), np.uint8); cv2.floodFill(_ff, _m, (0, 0), 1); I_ = ((_ff == 0) | (Y_ > 0)).astype(np.uint8)   # 体の中（脂肪＋内臓）
O_ = ((I_ > 0) & (Y_ == 0)).astype(np.uint8); DI = cv2.distanceTransform(I_, cv2.DIST_L2, 5); DMAX = float(DI.max())                     # 内臓＝黄色に囲まれた所
_ys, _xs = np.nonzero(O_); OC = (float(_xs.mean()), float(_ys.mean())) if len(_xs) else (0.0, 0.0); FATC = tuple(int(v) for v in np.median(NK[Y_ > 0], axis=0)); NIKU = (142, 150, 214)
_al = cv2.GaussianBlur(A_ * 255, (0, 0), 1.2); NKH, NKW = NK.shape[:2]
def naka(fat, nai, hk=0.0):
    """fat 0〜1＝脂肪の厚み（皮の下から内へ）／nai＝内臓の大きさ（1.9 → 1.0）／hk＝脂肪が光る"""
    o = NK.copy(); th = DMAX * (0.10 + 0.95 * fat); fm = np.clip((th - DI) / 3.0 + 0.5, 0, 1)[..., None] * (I_[..., None] > 0)
    base = np.where(I_[..., None] > 0, np.array(NIKU, np.float32), o.astype(np.float32)); fc = np.array(FATC, np.float32) * (1 + 0.06 * hk) + 14 * hk
    o = np.clip(base * (1 - fm) + fc * fm, 0, 255).astype(np.uint8)
    Mx = np.float32([[nai, 0, OC[0] * (1 - nai)], [0, nai, OC[1] * (1 - nai)]]); wo = cv2.warpAffine(NK, Mx, (NKW, NKH), flags=cv2.INTER_LINEAR); wm = cv2.warpAffine(O_ * 255, Mx, (NKW, NKH), flags=cv2.INTER_LINEAR)
    wm = (cv2.GaussianBlur(wm, (0, 0), 1.0).astype(np.float32) / 255)[..., None] * (I_[..., None] > 0); o = (o * (1 - wm) + wo * wm).astype(np.uint8); return o
def _hito_mask(h):
    w = int(h * 0.46); m = np.zeros((h, w), np.uint8); c = w // 2; r = int(h * 0.085)
    cv2.circle(m, (c, r + 2), r, 255, -1, cv2.LINE_AA)                                                          # 頭（顔はない）
    for x0, y0, x1, y1, rr in ((c - int(w * 0.33), int(h * 0.2), c + int(w * 0.33), int(h * 0.62), int(w * 0.16)), (c - int(w * 0.30), int(h * 0.55), c - int(w * 0.04), h - 2, int(w * 0.1)), (c + int(w * 0.04), int(h * 0.55), c + int(w * 0.30), h - 2, int(w * 0.1)),
                               (c - int(w * 0.48), int(h * 0.22), c - int(w * 0.36), int(h * 0.60), int(w * 0.06)), (c + int(w * 0.36), int(h * 0.22), c + int(w * 0.48), int(h * 0.60), int(w * 0.06))):
        cv2.rectangle(m, (x0 + rr, y0), (x1 - rr, y1), 255, -1); cv2.rectangle(m, (x0, y0 + rr), (x1, y1 - rr), 255, -1)
        for px, py in ((x0 + rr, y0 + rr), (x1 - rr, y0 + rr), (x0 + rr, y1 - rr), (x1 - rr, y1 - rr)): cv2.circle(m, (px, py), rr, 255, -1, cv2.LINE_AA)
    return m
HM = _hito_mask(330); ITA = (1000, 50, 1880, 950); PLUM = (44, 30, 34)
def ita(im, t):
    a = smooth(seg(t, T_ITA, T_ITA + 0.4)) * (1 - smooth(seg(t, T_ITA1, T_ITA1 + 0.35)))
    if a <= 0: return im
    lay = im.copy(); x0, y0, x1, y1 = ITA
    cv2.rectangle(lay, (x0 + 30, y0), (x1 - 30, y1), PLUM, -1); cv2.rectangle(lay, (x0, y0 + 30), (x1, y1 - 30), PLUM, -1)
    for px, py in ((x0 + 30, y0 + 30), (x1 - 30, y0 + 30), (x0 + 30, y1 - 30), (x1 - 30, y1 - 30)): cv2.circle(lay, (px, py), 30, PLUM, -1, cv2.LINE_AA)
    fat = smooth(seg(t, M['まず体'] - 0.1, M['まず体'] + 1.7)); nai = 1.9 - 0.9 * smooth(seg(t, M['さらに'] + 0.2, M['縮めて'] + 0.9)); hk = (0.5 + 0.5 * math.sin((t - M['燃料']) * 6.5)) * seg(t, M['燃料'] - 0.2, M['燃料'] + 0.2)
    hu = smooth(seg(t, M['人でいえば'] - 0.15, M['人でいえば'] + 0.3)) * (1 - smooth(seg(t, M['さらに'] - 0.35, M['さらに'])))        # 人の影のたとえが出ている間、鳥は少し上へ
    n = naka(fat, nai, hk); s = 840.0 / NKW; nw, nh = int(NKW * s), int(NKH * s); n = cv2.resize(n, (nw, nh), interpolation=cv2.INTER_AREA); al = cv2.resize(_al, (nw, nh), interpolation=cv2.INTER_AREA)[..., None].astype(np.float32) / 255
    bx, by = (x0 + x1) // 2 - nw // 2, int(500 - nh / 2 - 150 * hu + 5 * math.sin(t * 1.4)); roi = lay[by:by + nh, bx:bx + nw]; roi[:] = (roi * (1 - al) + n * al).astype(np.uint8)
    if hu > 0.02:                                                                                                 # 人でいえば 60 キロのうち 33 キロ：影の下から 55% が脂肪の色
        hh, hw = HM.shape; f = 0.55 * smooth(seg(t, M['人でいえば'] + 0.35, M['33キロ'] + 0.5)); col = np.zeros((hh, hw, 3), np.float32); col[:] = (150, 132, 140); col[int(hh * (1 - f)):] = FATC
        hs = hu * (1 + 0.1 * math.sin(math.pi * hu)) if hu < 1 else 1.0; ww, wh = max(int(hw * hs), 2), max(int(hh * hs), 2); c2 = cv2.resize(col, (ww, wh)); m2 = cv2.resize(HM, (ww, wh), interpolation=cv2.INTER_AREA)[..., None].astype(np.float32) / 255
        px, py = (x0 + x1) // 2 - ww // 2, 910 - wh; roi = lay[py:py + wh, px:px + ww]; roi[:] = (roi * (1 - m2) + c2 * m2).astype(np.uint8)
    return TS.pon(im, lay, ITA, a)
def frame(t):
    if t < T_UP - 0.45: return tundra(t)
    if t < T_UP: return shuyaku(tundra(t), t)
    if t < T_UP + 0.7: im, lv = tobi(t, sento=False); return shuyaku(TS.tsuri(tundra(t, False), im, seg(t, T_UP, T_UP + 0.7), 560), t, 1 + (lv - 1) * seg(t, T_UP, T_UP + 0.7))   # 飛び立った鳥を追ってカメラが上がる
    im, lv = tobi(t); return ita(im, t)
if __name__ == '__main__': run(frame, T_END, 'sj17')
