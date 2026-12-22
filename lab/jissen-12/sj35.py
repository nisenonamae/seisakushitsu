# sj35「頭の上」（4-23。結び）。そして今夜もあなたの頭の上を誰かが静かに飛んでいます → 夜の日本の町（3-3 の絵）の空を1羽の影が横切る
from dougu import *
import sj12 as S12
M, T_END = narr('sj35', lead=0.9, tail=2.6)
def frame(t):
    im = S12.MURA.copy(); u = seg(t, 0.2, T_END + 0.3); TR.kage(im, 2300 - 1900 * u, 300 - 50 * u, 60, (t * 6) % 1, (44, 26, 30), rot=-3); return im
if __name__ == '__main__': run(frame, T_END, 'sj35')
