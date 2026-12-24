# 「近づいて見せる」をログ A の場面に入れるための小さな道具（部品と絵は yori.py・ログ B）。作り手・12月24日の直接の指示：全種類の鳥に、カメラが寄ってその鳥らしいしぐさを大きく見せる所を1つ
#   つなぎ方：切り替えにしない。カメラが寄っていく途中（c が 0.5 を越える所）で、同じ大きさ・同じ場所の近くの絵に入れかえ、引いていく途中で元の姿に戻す
from dougu import *
def chika(t, ta, tb, d_in=0.9, d_out=0.75): return smooth(seg(t, ta, ta + d_in)) * (1 - smooth(seg(t, tb - d_out, tb)))   # 寄りぐあい 0〜1
def yoseru(cam, c, to, zmax):                                       # カメラ (cx, cy, z) を、c に合わせて to=(x, y) へ zmax 倍まで寄せる
    cx, cy, z = cam; e = c * c * (3 - 2 * c); return cx + (to[0] - cx) * e, cy + (to[1] - cy) * e, z * math.exp(math.log(zmax / z) * c)
