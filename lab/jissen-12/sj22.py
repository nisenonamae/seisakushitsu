# sj22「浜がこわれかけた」（4-10）— 12月24日に作り直し。4-9 と同じ浜の絵のまま（昼）
#   ① 太った群れは北へ飛び立つ。沖に漁の船。カブトガニはほとんど上がってこず、砂の卵もまばら。やせた群れが降りて、食べ足りないまま飛び立つ
#   ② カメラが群れについて空へ。飛ぶ群れが1羽ずつ遅れて落ちていき、4分の1になる（6万7千 → 1万7千）。小さな地球に南の端 ⇔ 湾の道
#   ③ 浜へ下りる。船はいない。カブトガニが戻ってくる。画面に数字は出さない
#   要確認：群れの数は絵としての形（20羽 → 5羽）。道すじはおおよそ
from dougu import *
import sj14 as E, tsunagi as TS, chikyu as CK, hama as HA, kooba as KB
import kabu as KA
KH = KA.Mure(KA.HIRU, 30, 9)                                         # 4-9 と同じ群れ（斜め上から見た絵。12月25日・ログ F）
M, T_END = narr('sj22')
T_FUNE, T_ORI, T_TATSU, T_AGE, T_HERU, T_SAGE, T_MODORU = 0.8, M['カブトガニが'] + 0.3, M['体重が'] + 0.6, M['体重が'] + 1.5, M['1980年代'] - 0.2, M['1つの浜'] + 0.9, M['いまは'] - 0.6
G = CK.make(-62, -8, 180); MICHI = [(-68, -53), (-62, -40), (-48, -25), (-44, -3), (-60, 18), (-72, 30), (-75.2, 39.1)]; GC = (1640, 250)
C0 = (760.0, 660.0, 1.2)
def hama(t):
    im, P, s = HA.view(*C0); HA.nami_e(im, P, s, t, 0); a = 1 - smooth(seg(t, T_SAGE - 2, T_SAGE)); HA.fune(im, P, s, t, smooth(seg(t, T_FUNE, T_FUNE + 1.2)) * a, 0)
    HA.tamago(im, P, s, 1.0 - 0.86 * smooth(seg(t, 0.8, M['卵が減った'] + 0.8)) + 0.5 * smooth(seg(t, T_MODORU + 0.8, T_END)), 0)
    if t < T_SAGE - 1: KH.kaku(im, P, s, t, 1.0, 0.8 + 0.2 * smooth(seg(t, 0.3, M['カブトガニが'] + 0.6)))                # 残っていたカブトガニも海へ（とられて減った）
    else: KH.kaku(im, P, s, t, smooth(seg(t, T_MODORU, T_END + 1.5)), 0.0, n_max=22)                                # いま：また上がってくる
    if t < T_ORI + 1: HA.tori(im, P, s, t, 34, 1.0, tatsu=0.25)                                                       # 4-9 の太った群れは北へ
    if T_ORI < t < T_SAGE - 1: HA.tori(im, P, s, t + 31, 16, 0.0, oriru=T_ORI + 31, tatsu=T_TATSU + 31)               # 別の年：やせた群れが降りて、食べ足りないまま発つ
    if t >= T_SAGE - 0.5: HA.tori(im, P, s, t + 57, 7, 0.0, oriru=T_SAGE + 57 - 0.2)
    return im
def sora(t):
    im, lv, col = E.umi(t, 0.06); HA.mure_sora(im, t, 20, nuke=(T_HERU, M['1万7千羽'] + 1.2, 5), sc0=0.46, dx=700 * (1 - smooth(seg(t, T_AGE - 0.6, T_AGE + 1.4)))); return im
def chikyu(im, t):
    p = 0.5 + 0.5 * math.sin((t - M['この湾']) * 5.0) if M['この湾'] < t < M['1つの浜'] else 0.0; a = smooth(seg(t, T_AGE + 0.9, T_AGE + 1.3)) * (1 - smooth(seg(t, T_SAGE + 0.3, T_SAGE + 0.7)))
    im = HA.chikyu_e(im, G, GC[0], GC[1], MICHI, smooth(seg(t, M['南アメリカ'], M['1980年代'] - 0.4)), a, -62, -8)
    if p > 0 and a >= 1: x, y = G['pr'](*MICHI[-1]); cv2.circle(im, (int(GC[0] - G['R'] - 2 + x), int(GC[1] - G['R'] - 2 + y)), int(14 + 16 * p), (255, 255, 255), 4, cv2.LINE_AA)   # 湾の場所が脈うつ
    return im
def frame(t):
    if t < T_AGE: return hama(t)
    if t < T_AGE + 1.0: return TS.miage(hama(t), sora(t), seg(t, T_AGE, T_AGE + 1.0), 380)
    if t < T_SAGE: return chikyu(sora(t), t)
    if t < T_SAGE + 1.2: return chikyu(TS.miage(hama(t), sora(t), 1 - seg(t, T_SAGE, T_SAGE + 1.2), 380), t)
    return hama(t)
if __name__ == '__main__': run(frame, T_END, 'sj22')
