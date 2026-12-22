# sj16「黄海で食べて、アラスカへ」（4-4。駅1：オオソリハシシギ（北へ）の後ろ半分）
# まず…黄海の干潟へ → 地図：オーストラリア東部から黄海へ線／ニュージーランドを発つ仲間は… → もう1本、ニュージーランドから
# ここで40日ほどひたすら食べつづけます → 干潟で食べる鳥。体がだんだん太る／そしてもう一度飛び立ち…アラスカのツンドラへ → 地図：黄海からアラスカへ
# 雪がとけたばかりの短い夏に子を育てるためです → ツンドラの巣（卵4つ）と親鳥
# 要確認：道すじはおおよそ。黄海の干潟の絵はオーストラリアの干潟の絵の色を変えた物
from dougu import *
import sj15 as F
M, T_END = narr('sj16')
C = Chizu(100.0, 240.0, -52.0, 72.0, 16.0)
R1 = C.michi([(152, -27), (140, -8), (130, 12), (124, 28), (122.5, 37.5)]); R2 = C.michi([(174, -37), (158, -15), (140, 10), (128, 28), (122.5, 37.5)]); R3 = C.michi([(122.5, 37.5), (140, 48), (165, 56), (185, 60), (196, 61)])
HG = np.clip(F.HG.astype(np.float32) * (0.86, 0.9, 0.9) + (16, 12, 4), 0, 255).astype(np.uint8); TD = bg('sj16_tundra.png'); NEST = (690.0, 830.0)
T_EAT, T_GO, T_TD = M['ここで'] - 0.2, M['そして'] - 0.15, M['雪が'] - 0.25
def map1(t):
    g1 = smooth(seg(t, 0.2, M['ニュージーランド'] - 0.3)); g2 = smooth(seg(t, M['ニュージーランド'], T_EAT - 0.2)); cx, cy = ou(R1, g1); im, P = C.view(cx, cy, 0.95)
    if g2 > 0: sen(im, P, R2, g2, w=7)
    sen(im, P, R1, g1, hamon_u=seg(t, M['ニュージーランド'] - 0.3, M['ニュージーランド'] + 0.8) if g1 >= 1 else None); return im
def eat(t):
    im = HG.copy(); u = seg(t, T_EAT, T_GO)
    for x, y, ph, kind, dl in F.MURE:
        sc = 0.16 + 0.42 * ((y - 640) / 370.0) ** 1.3; F.tori(im, x, y, sc, t * 1.6, ph, 2 if kind != 1 else 0, -1)
    fat = 1 + 0.38 * smooth(u); sp = F.TSUTSUKU if int(t * 2.2) % 3 else F.TATSU; an = F.FT[3] if int(t * 2.2) % 3 else F.FT[0]   # 主役：つついては顔を上げる。体が太っていく
    put(im, sp, 1010, 940, 0.78, anchor=an, sx=fat, sy=1 + 0.12 * smooth(u), rot=2.5 * math.sin(t * 11) if sp is F.TSUTSUKU else 0); return im
def map2(t):
    g = smooth(seg(t, T_GO + 0.3, T_TD - 0.1)); cx, cy = C.XY(160, 45); im, P = C.view(cx, cy, 1.25); sen(im, P, R3, g); return im
def tundra(t):
    im = TD.copy(); u = t - T_TD; k = 0 if u < 1.2 else (3 if int(u * 1.5) % 2 else 0)
    put(im, F.SP[k], NEST[0] + 190, NEST[1] + 40, 0.8, anchor=F.FT[k], sy=1 + 0.012 * math.sin(t * 5)); return im
def frame(t):
    if t < T_EAT + 0.35: return toke(map1(t), eat(t), smooth(seg(t, T_EAT, T_EAT + 0.35)))
    if t < T_GO + 0.35: return toke(eat(t), map2(t), smooth(seg(t, T_GO, T_GO + 0.35)))
    return toke(map2(t), tundra(t), smooth(seg(t, T_TD, T_TD + 0.4)))
if __name__ == '__main__': run(frame, T_END, 'sj16')
