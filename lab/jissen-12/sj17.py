# sj17「体を作り変える」（4-5）— 12月24日に作り直し（下絵の一覧を作り手が見て「この流れで」）
#   ① 秋のツンドラ（4-4 と同じ場所。色が夏から秋へ）→ 親鳥が飛び立つ ② カメラが一緒に上がり、太平洋の上を飛ぶ群れ。右上に小さな地球（道すじ・10日ぶんの点）
#   ③ 先頭の1羽に寄る → 右に「体の中」の板がぽんと出る（脂肪が皮の下から広がる／人の影のたとえ 60 のうち 33／内臓が縮む／脂肪が光る）④ 板が閉じてカメラが引く。夜の海を飛びつづける
#   地図だけの画面・体の図だけの画面はやめた（作り手「地図上で手抜きするんじゃなくて」「場面はつなげる」）。語りは変えていない
#   下絵とのちがい：①は「岸に群れが集まる」でなく、巣の親鳥が飛び立って空で群れになる（4-4 の最後の絵からそのまま続けるため）。
#     ③は「同じ鳥が透ける」でなく、鳥のすぐ横に板を出す（オオソリハシシギは羽ばたき続ける鳥で体が上下に動くので、重ねると中身がずれて見える）。昼夜は10回でなく3回＋日数の点10個（10回は速すぎてちらつく）
#   要確認：体の中の絵は説明のための形（本物の配置ではない）。道すじはおおよそ。人の影の脂肪の割合は語りの数字（60 のうち 33）のまま
from dougu import *
import sj15 as F, sj14 as E, sj16 as S16, tsunagi as TS, chikyu as CK, hab8 as H8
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
    H8.oku(im, x + 150 * sc, y + 12 * sc, sc * 1.02, p, lv, rot=14 * (1 - e)); return im       # 羽ばたき8コマ（体のまん中で合わせるので、くちばしの先からの分だけずらす）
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
        H8.oku(im, sx + (dx + ox) * z + 150 * sc, sy + dy * z + 12 * sc + 8 * z * math.sin(t * 0.9 + dp * 6), sc * 1.02, p, lv)
    a = smooth(seg(t, M['アラスカから'] - 0.2, M['アラスカから'] + 0.25)) * (1 - smooth(seg(t, T_YORI - 0.1, T_YORI + 0.3)))
    if a > 0:                                                      # 小さな地球：道すじ（アラスカ → ニュージーランド）と、日数の点10個
        lay = im.copy(); CK.oku(lay, GL, GX, GY, MICHI, smooth(seg(t, M['アラスカから'] + 0.3, M['ニュージーランド'] + 1.6)))
        CK.hi(lay, GX, GY + 250, 330, 10, seg(t, M['途中で'] + 0.2, M['10日'] + 1.2) * 1.001); im = TS.pon(im, lay, (GX - 210, GY - 210, GX + 210, GY + 280), a)
    return im, lv
# ---- ③ 体の中（板）----
import danmen as DN                                                # 体の断面の絵（縦にまっぷたつ。作り手・12月24日「まるで横から切ったみたいな感じに」）
# 人の図（ChatGPT・12月24日。作り手「もっと自然に」）：鳥の断面と同じ作り＝皮の下の脂肪の層が内へ広がる。足もとは板の下に切れる
_hp = cv2.imread(AI + 'sj17_hito.png'); HH = 330; HW = int(_hp.shape[1] * HH / _hp.shape[0]); HP = cv2.resize(_hp, (HW, HH), interpolation=cv2.INTER_AREA); _b, _g, _r = [HP[..., i].astype(np.int32) for i in range(3)]
HA = ((np.abs(_b - 255) + _g + np.abs(_r - 255)) > 130).astype(np.uint8); _hh = cv2.cvtColor(HP, cv2.COLOR_BGR2HSV); HY = ((_hh[..., 0] > 17) & (_hh[..., 0] < 33) & (_hh[..., 1] > 140) & (HA > 0)).astype(np.uint8)
HDI = cv2.distanceTransform(HA, cv2.DIST_L2, 5); HDY = float(HDI[HY > 0].max()); HRED = np.median(HP[(HA > 0) & (HY == 0) & (_hh[..., 1] > 150) & (_hh[..., 2] < 200)], axis=0).astype(np.float32); HAL = cv2.GaussianBlur(HA * 255, (0, 0), 0.8)
def hito(f):
    th = HDY * (0.14 + 0.92 * f); lean = np.clip((HDI - th) / 1.5 + 0.5, 0, 1)[..., None] * (HY[..., None] > 0); return (HP * (1 - lean) + HRED * lean).astype(np.uint8)
ITA = (1000, 50, 1880, 950); PLUM = (44, 30, 34)
def ita(im, t):
    a = smooth(seg(t, T_ITA, T_ITA + 0.4)) * (1 - smooth(seg(t, T_ITA1, T_ITA1 + 0.35)))
    if a <= 0: return im
    lay = im.copy(); x0, y0, x1, y1 = ITA
    cv2.rectangle(lay, (x0 + 30, y0), (x1 - 30, y1), PLUM, -1); cv2.rectangle(lay, (x0, y0 + 30), (x1, y1 - 30), PLUM, -1)
    for px, py in ((x0 + 30, y0 + 30), (x1 - 30, y0 + 30), (x0 + 30, y1 - 30), (x1 - 30, y1 - 30)): cv2.circle(lay, (px, py), 30, PLUM, -1, cv2.LINE_AA)
    fat = smooth(seg(t, M['まず体'] - 0.1, M['まず体'] + 1.7)); nai = 1.6 - 0.6 * smooth(seg(t, M['さらに'] + 0.2, M['縮めて'] + 0.9)); hk = (0.5 + 0.5 * math.sin((t - M['燃料']) * 6.5)) * seg(t, M['燃料'] - 0.2, M['燃料'] + 0.2)
    hu = smooth(seg(t, M['人でいえば'] - 0.15, M['人でいえば'] + 0.3)) * (1 - smooth(seg(t, M['さらに'] - 0.35, M['さらに'])))        # 人の図が出ている間、鳥は少し上へ
    n = DN.e(fat, nai, hk); s = 850.0 / DN.NW; nw, nh = int(DN.NW * s), int(DN.NH * s); n = cv2.resize(n, (nw, nh), interpolation=cv2.INTER_AREA); al = cv2.resize(DN.AL, (nw, nh), interpolation=cv2.INTER_AREA)[..., None].astype(np.float32) / 255
    bx, by = (x0 + x1) // 2 - nw // 2, int(440 - nh / 2 - 100 * hu + 5 * math.sin(t * 1.4)); roi = lay[by:by + nh, bx:bx + nw]; roi[:] = (roi * (1 - al) + n * al).astype(np.uint8)
    if hu > 0.02:                                                                                                 # 人でいえば 60 キロのうち 33 キロ：同じ断面の作りで、脂肪の層が体の半分より少し多くなるまで広がる
        hs = hu * (1 + 0.1 * math.sin(math.pi * hu)) if hu < 1 else 1.0; ww, wh = max(int(HW * hs), 2), max(int(HH * hs), 2); c2 = cv2.resize(hito(smooth(seg(t, M['人でいえば'] + 0.35, M['33キロ'] + 0.5))), (ww, wh)); m2 = cv2.resize(HAL, (ww, wh), interpolation=cv2.INTER_AREA)[..., None].astype(np.float32) / 255
        px, py = (x0 + x1) // 2 - ww // 2, 780 - wh // 2; py = max(py, y0); wh2 = min(wh, y1 - py); roi = lay[py:py + wh2, px:px + ww]; roi[:] = (roi * (1 - m2[:wh2]) + c2[:wh2] * m2[:wh2]).astype(np.uint8)
    return TS.pon(im, lay, ITA, a)
def frame(t):
    if t < T_UP - 0.45: return tundra(t)
    if t < T_UP: return shuyaku(tundra(t), t)
    if t < T_UP + 0.7: im, lv = tobi(t, sento=False); return shuyaku(TS.tsuri(tundra(t, False), im, seg(t, T_UP, T_UP + 0.7), 560), t, 1 + (lv - 1) * seg(t, T_UP, T_UP + 0.7))   # 飛び立った鳥を追ってカメラが上がる
    im, lv = tobi(t); return ita(im, t)
if __name__ == '__main__': run(frame, T_END, 'sj17')
