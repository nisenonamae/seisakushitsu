# sj18「どうやって分かったか」（4-6）
# 1987年の秋…レーダーの丸い建物にぶつかりました → 霧の中のレーダーの丸い建物。左から9羽が飛んできて、建物の前で白く光る（ぶつかる所は見せない）。年の札「1987」
# 調べてみると…内臓だけが驚くほど小さかった → 体の図（脂肪でいっぱい・内臓は小さい）
# その後、発信機が… 2022年…タスマニアまで → 地図：アラスカ → タスマニア。11日ぶん昼と夜。年の札「2022」
# 要確認：レーダーの建物の形は想像。道すじはおおよそ（ハワイの西を通って南西へ）
from dougu import *
import karada as K, sj15 as F, nen
M, T_END = narr('sj18')
RD = bg('sj18_radar.png'); DOME = (1318.0, 448.0)
C = Chizu(100.0, 240.0, -52.0, 72.0, 16.0); RT = C.michi([(197, 60), (192, 40), (182, 15), (170, -8), (158, -28), (147, -42)])
T_HIT, T_ZU, T_MAP = M['ぶつかり'] - 0.1, M['調べて'] - 0.2, M['その後'] - 0.2
def pill(im, t, t0, t1, txt):
    try: return nen.pill(im, t, t0, t1, txt)
    except Exception: return im
def radar(t):
    im = RD.copy(); u = seg(t, M['9羽'] - 1.2, T_HIT)
    for j in range(9):
        p = (t * 7 + j * 0.37) % 1.0; k = F.HORD[int(p * 6)]; x = -200 - 150 * (j % 3) - 60 * j + (DOME[0] + 500 + 60 * j) * u; y = 260 + 46 * (j % 4) + 30 * math.sin(j) + (DOME[1] - 330) * u
        if x < DOME[0] - 150: lay = im.copy(); put(lay, F.TOBU[k], x, y, 0.3, anchor=F.HB[k]); im = cv2.addWeighted(im, 0.45, lay, 0.55, 0)      # 霧でかすむ
    fl = math.exp(-((t - T_HIT - 0.15) / 0.22) ** 2)
    if fl > 0.02: lay = im.copy(); cv2.circle(lay, (int(DOME[0] - 150), int(DOME[1] - 60)), int(120 + 500 * fl), (255, 255, 255), -1, cv2.LINE_AA); im = cv2.addWeighted(im, 1 - 0.75 * fl, lay, 0.75 * fl, 0)
    return im
def chizu(t):
    g = smooth(seg(t, M['2022年'] + 0.6, M['飛びきり'])); cx, cy = ou(RT, g); im, P = C.view(cx, cy, 0.95, night=chuuya(seg(t, M['2022年'] + 0.6, M['飛びきり']), 5.5) if 0 < g < 1 else 0)
    sen(im, P, RT, g, hamon_u=seg(t, M['飛びきり'], M['飛びきり'] + 1.2) if g >= 1 else None); return im
def frame(t):
    if t < T_ZU + 0.4: return toke(radar(t), K.zu(1.0, 0.45, cy=540 + 6 * math.sin(t * 1.4)), smooth(seg(t, T_ZU, T_ZU + 0.4)))
    return toke(K.zu(1.0, 0.45, cy=540 + 6 * math.sin(t * 1.4)), chizu(t), smooth(seg(t, T_MAP, T_MAP + 0.4)))
if __name__ == '__main__': run(frame, T_END, 'sj18')
