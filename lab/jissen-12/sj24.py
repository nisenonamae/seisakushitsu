# sj24「ハシグロヒタキ」（4-12。渡り3）
# ハシグロヒタキ。25グラム → 北極の岩場（ツンドラの絵）で虫を追う小鳥／カナダの北極からアフリカへ…3500キロの海 → 地図：カナダ北極 → グリーンランドの南 → イギリス → ヨーロッパ → 地中海 → サハラ → 西アフリカ（26日ぶん昼夜）
# 同じ種はアラスカにも…反対まわり → 地図を引いて、アラスカ → シベリア → アジア → 東アフリカの線／記録計 → 2本の線が光る／草原の向こうを白い鳥が → 西アフリカの草原。小鳥が岩に降り、奥をコウノトリが歩く
# 要確認：道すじはおおよそ。世界地図は 3-2 と同じ物
from dougu import *
import sj11 as S11
M, T_END = narr('sj24')
HT, KOU = Tori('sj24_hitaki.png'), Tori('sj25_kou.png'); TD, SOU = bg('sj16_tundra.png'), bg('sj24_sougen.png')
C = Chizu(-180.0, 180.0, -40.0, 80.0, 16.0)
R1 = C.michi([(-80, 70), (-55, 62), (-30, 58), (-5, 54), (0, 45), (-3, 36), (-5, 22), (-10, 14)]); R2 = list(C.michi([(-150, 65), (-178, 66)], n=59)) + list(C.michi([(178, 66), (140, 60), (100, 50), (65, 38), (45, 20), (38, 5)], n=260))
T_MAP, T_BETSU, T_SOU = M['カナダの'] - 0.2, M['同じ種'] - 0.2, M['草原の向こう'] - 0.3
def iwaba(t):
    im = TD.copy(); u = t
    x = 1250 - 90 * u + 26 * math.sin(u * 5); HT.tatsu(im, x, 930 - 10 * abs(math.sin(u * 9)), 0.85, 3 if int(u * 2.2) % 3 == 0 else 1 + int(u * 7) % 2); return im
def chizu(t):
    g = smooth(seg(t, T_MAP + 0.4, M['西アフリカ'] + 0.6)); far = smooth(seg(t, T_BETSU, T_BETSU + 1.0)); cx, cy = ou(R1, g, C.XY(20, 30), 1 - far); z = 1.15 - 0.62 * far
    im, P = C.view(cx, cy, z, night=chuuya(g, 6) * 0.9 if 0 < g < 1 else 0); g2 = smooth(seg(t, M['そちらは'], M['東アフリカ'] + 0.6))
    if g2 > 0:
        i = int(g2 * (len(R2) - 1)); a, b = R2[:60], R2[60:]
        if i > 2: SH.sen(im, [P(p) for p in a[:min(i, 59) + 1:3]], w=7)
        if i > 62: SH.sen(im, [P(p) for p in b[:i - 59:3]], w=7)
        x, y = P(R2[i]); SH.ten(im, x, y, 11)
    sen(im, P, R1, g, w=9 if far < 0.5 else 7)
    if M['記録計'] - 0.3 < t < T_SOU: k = 0.5 + 0.5 * math.sin((t - M['記録計']) * 7); lay = im.copy(); SH.sen(lay, [P(p) for p in R1[::3]], w=13); im = cv2.addWeighted(im, 1 - 0.4 * k, lay, 0.4 * k, 0)
    return im
def sougen(t):
    im = SOU.copy(); u = t - T_SOU; KOU.aruku(im, 1500 - 40 * u, 760, 0.42, t, muki=1)
    HT.oriru(im, t, T_SOU + 0.2, T_SOU + 1.5, (-100, 300), (900, 905), 0.75, muki=-1); return im
def frame(t):
    if t < T_MAP + 0.35: return toke(iwaba(t), chizu(t), smooth(seg(t, T_MAP, T_MAP + 0.35)))
    return toke(chizu(t), sougen(t), smooth(seg(t, T_SOU, T_SOU + 0.4)))
if __name__ == '__main__': run(frame, T_END, 'sj24')
