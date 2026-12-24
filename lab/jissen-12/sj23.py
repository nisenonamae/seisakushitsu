# sj23「北極へ」（4-11）— 12月24日に作り直し
#   ① 4-10 の浜から、太った群れが飛び立つ → カメラがついて上がる → 海の上（小さな地球：湾 → 北極のカナダ）→ 下りると、夏の北極の岩のツンドラ（1枚の続いた絵。4-12 の頭も同じ絵）
#   ② 地面の巣に卵4つ。コオバシギが歩いてきて、すわって温める ③ カメラが同じ絵の中を右へ動くと、大きな岩の上に小鳥（ハシグロヒタキ）
#   要確認：巣・卵の見た目は絵としての形。道すじはおおよそ。画面に数字は出さない
from dougu import *
import sj14 as E, tsunagi as TS, chikyu as CK, hama as HA, kooba as KB, ryo_b as RB
M, T_END = narr('sj23')
HK = cv2.imread(AI + 'sj23_hokkyoku.png')[:, :-10]; SU, SUWARU = dan('sj23_su.png'); HT = RB.tori('sj24_hitaki.png')
T_AGE, T_ORI, T_SUWARU, T_YOKO = 0.7, M['雪が'] - 0.4, M['3週間'] - 0.3, M['その北極'] - 0.5
G = CK.make(-80, 52, 180); MICHI = [(-75.2, 39.1), (-78, 50), (-82, 62), (-85, 73)]; GC = (1640, 250)
SUP = (430.0, 905.0); IWA = (1310.0, 664.0)                         # 巣の場所・岩の上（北極の絵の座標）
CAM = [(T_ORI, (520.0, 640.0, 1.25)), (M['卵を'], (520.0, 640.0, 1.25)), (M['ひなが'], (470.0, 800.0, 2.3)), (M['遅れる'], (470.0, 800.0, 2.3)), (T_YOKO, (520.0, 720.0, 1.7)), (T_YOKO + 2.4, (1240.0, 640.0, 1.9)), (T_END, (1240.0, 640.0, 1.9))]
def key(t, ks):
    for (t0, a), (t1, b) in zip(ks, ks[1:]):
        if t <= t1: u = smooth(seg(t, t0, t1)); return tuple(p + (q - p) * u for p, q in zip(a, b))
    return ks[-1][1]
def hitaki(im, P, s, t):                                           # 岩の上の小鳥：ちょこちょこ走っては止まり、体を起こして、尾を下げて上げる（4-12 に続く）
    import sj24 as S24; S24.iwa_tori(im, P, s, t - T_END)
def hokkyoku(t):
    cx, cy, z = key(t, CAM); im, P, s = HA.view(cx, cy, z, HK); X, Y = P(*SUP); sc = 0.36 * s / HA.SB; put(im, SU, X, Y, sc * 0.55)
    u = seg(t, T_SUWARU - 1.6, T_SUWARU); wx = 330 * (1 - smooth(u)); k = smooth(seg(t, T_SUWARU, T_SUWARU + 0.4))                    # 歩いてきて、巣の上にすわる
    if t > T_ORI + 0.4:
        if k <= 0: put(im, KB.FUTO if u < 1 else KB.TATSU, X + wx * s / HA.SB + 14 * sc, Y + 26 * sc - 4 * sc * abs(math.sin(t * 9)) * (u < 1), sc * 0.92, anchor=KB.FT[3])
        else: put(im, SUWARU, X + 8 * sc, Y + 34 * sc, sc * 0.5, anchor=(SUWARU[0].shape[1] // 2, SUWARU[0].shape[0]), sy=(1.25 - 0.25 * k) * (1 + 0.012 * math.sin(t * 3.3)))
    hitaki(im, P, s, t); return im
def hama(t):
    im, P, s = HA.view(760.0, 660.0, 1.2); HA.nami_e(im, P, s, t, 0); HA.tamago(im, P, s, 0.64, 0); HA.kabuto(im, P, s, t, 1.0, 0.0, n_max=22); HA.tori(im, P, s, t + 57, 16, 1.0, tatsu=0.2 + 57); return im
def sora(t): im, lv, col = E.umi(t, 0.04); HA.mure_sora(im, t, 14, sc0=0.5, dx=800 * (1 - smooth(seg(t, T_AGE - 0.4, T_AGE + 1.1)))); return im
def frame(t):
    if t < T_AGE: return hama(t)
    if t < T_AGE + 0.9: return TS.tsuri(hama(t), sora(t), seg(t, T_AGE, T_AGE + 0.9), 380)
    a = smooth(seg(t, T_AGE + 0.7, T_AGE + 1.0)) * (1 - smooth(seg(t, T_ORI + 0.2, T_ORI + 0.5)))
    if t < T_ORI: return HA.chikyu_e(sora(t), G, GC[0], GC[1], MICHI, smooth(seg(t, T_AGE + 0.9, T_ORI)), a, -80, 52)
    if t < T_ORI + 1.1: return HA.chikyu_e(TS.tsuri(hokkyoku(t), sora(t), 1 - seg(t, T_ORI, T_ORI + 1.1), 500), G, GC[0], GC[1], MICHI, 1.0, a, -80, 52)
    return hokkyoku(t)
if __name__ == '__main__': run(frame, T_END, 'sj23')
