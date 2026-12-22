# sj30「アカアシチョウゲンボウ（インド洋を渡る）」（4-18。駅4）
# 南アフリカの草原。コウノトリの足もとから飛び立つ虫を… → 草原（西アフリカの草原の絵の色ちがい）を歩くコウノトリ。足もとを小さなハヤブサが横切る／アカアシチョウゲンボウ。150グラム → ハヤブサに寄った画（岩に止まる）
# この鳥のふるさとは…アムール川 → 地図：南アフリカから、はるか北東のアムールに輪／春…アフリカの東の角まで上がり → 線が東の角へ。そこで波紋（2週間）
# そして海へ…6000キロを平均5日…アラビア海 → 線が海を越えてインドへ（昼夜5回）／5月、ふるさとに → 線がアムールまで
# 要確認：道すじはおおよそ。南アフリカの草原の絵は西アフリカの物
from dougu import *
M, T_END = narr('sj30')
KOU, HY = Tori('sj25_kou.png'), Tori('sj30_hayabusa.png'); SOU = np.clip(bg('sj24_sougen.png').astype(np.float32) * (0.92, 1.04, 0.9) + (6, 14, 0), 0, 255).astype(np.uint8)
C = Chizu(10.0, 150.0, -38.0, 58.0, 20.0); AMUR = (128.0, 50.0)
R = C.michi([(28, -27), (34, -12), (42, 2), (49, 10), (60, 15), (72, 19), (86, 23), (98, 27), (112, 36), AMUR]); G_TSUNO, G_INDO = 0.33, 0.6
T_YORI, T_MAP = M['アカアシ'] - 0.2, M['ふるさとは'] - 0.2
def sougen(t):
    im = SOU.copy(); KOU.aruku(im, 1250 - 36 * t, 930, 0.95, t); u = seg(t, M['コウノトリの足もと'] + 0.6, M['小さなハヤブサ'] + 1.0)
    if 0 < u < 1: HY.tobu(im, 2000 - 2300 * u, 860 - 300 * math.sin(math.pi * u) * (u > 0.4), 0.42, t, hz=6)
    return im
def yori(t): im = SOU.copy(); k = 0 if (t - T_YORI) < 1.3 else (1 if (t - T_YORI) < 2.4 else 3); HY.tatsu(im, 1130, 800, 0.95, k, sy=1 + 0.012 * math.sin(t * 5)); return im
def chizu(t):
    g = G_TSUNO * smooth(seg(t, M['春、'], M['東のつの'] + 0.8)) + (G_INDO - G_TSUNO) * smooth(seg(t, M['そして海'] + 0.3, M['2500キロ'])) + (1 - G_INDO) * smooth(seg(t, M['5月'] - 0.6, M['5月'] + 1.3))
    cx, cy = ou(R, g, C.XY(75, 12), smooth(seg(t, M['春、'] - 0.5, M['春、'] + 0.5))); z = 0.62 + 0.38 * smooth(seg(t, M['春、'] - 0.5, M['春、'] + 0.5)); sea = seg(t, M['そして海'] + 0.3, M['2500キロ'])
    im, P = C.view(cx, cy, z, night=chuuya(sea, 5) * 0.9 if 0 < sea < 1 else 0)
    a = smooth(seg(t, M['アムール川'] - 0.3, M['アムール川'] + 0.3))
    if a > 0: x, y = P(C.XY(*AMUR)); SH.wa(im, x, y, int(46 * z), a)
    sen(im, P, R, g, hamon_u=seg(t, M['2週間'] - 0.2, M['そして海']) if M['2週間'] - 0.2 < t < M['そして海'] else (seg(t, M['5月'] + 1.3, T_END) if g >= 1 else None)); return im
def frame(t):
    if t < T_YORI + 0.1: return sougen(t)
    return toke(yori(t), chizu(t), smooth(seg(t, T_MAP, T_MAP + 0.4)))
if __name__ == '__main__': run(frame, T_END, 'sj30')
