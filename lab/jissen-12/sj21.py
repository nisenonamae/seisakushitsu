# sj21「カブトガニの浜」（4-9）— 12月24日に作り直し。4-8 と同じ浜の絵のまま、夕方 → 満月の夜 → 夜明け → 昼。場面を替えない
#   ① 夕方の鳥が飛び去り、夜になる。満ち潮の波に乗って、カブトガニが波打ちぎわに上がってくる（かたまって重なる・少しずつ這う）→ カメラが手前のかたまりへ寄る
#   ② 横に板：砂を横から切った図（メスが砂にもぐり、下に緑の卵のかたまり）③ 夜が明けると砂の上に緑の卵。コオバシギの群れが降りてついばみ、丸く太っていく → 引いて、小さな地球
#   作り手の指摘（12月24日）：「等間隔に並んでるわけない」「こんなに海っぽいところにいるの？」「ちゃんと動く感じに」→ 調べた：満月・新月の夜の満ち潮に、波のおだやかな湾の浜の波打ちぎわへ上がる。hama.py
#   画面に数字は出さない。「人なら60キロが120キロ」は語りだけ（絵にしない）。要確認：卵のつぶ・カブトガニの数は絵としての形
from dougu import *
import tsunagi as TS, chikyu as CK, hama as HA, kooba as KB
M, T_END = narr('sj21')
T_YORU, T_AGARU, T_ITA, T_ITA1, T_ASA, T_HIKI = 1.6, M['満ち潮'] - 0.2, M['メスは'] - 0.2, M['内臓を'] - 0.3, M['内臓を'] - 0.1, M['地球を'] - 0.2
CAM = [(0, (760.0, 660.0, 1.3)), (T_AGARU, (760.0, 660.0, 1.3)), (M['カニでは'], (620.0, 760.0, 1.9)), (T_ITA - 0.3, (520.0, 700.0, 2.6)), (T_ITA + 0.9, (800.0, 700.0, 2.6)), (T_ITA1, (800.0, 700.0, 2.6)), (M['飼って'], (700.0, 740.0, 1.6)), (M['2週間で体重'], (700.0, 740.0, 1.6)), (M['人なら'], (600.0, 720.0, 2.3)), (T_HIKI, (600.0, 720.0, 2.3)), (T_HIKI + 2.2, (760.0, 660.0, 1.2)), (T_END, (760.0, 660.0, 1.2))]
def key(t, ks):
    for (t0, a), (t1, b) in zip(ks, ks[1:]):
        if t <= t1: u = smooth(seg(t, t0, t1)); return tuple(p + (q - p) * u for p, q in zip(a, b))
    return ks[-1][1]
def jikoku(t): return float(np.interp(t, [0, T_YORU, T_AGARU, T_ASA, T_ASA + 2.0, M['2週間で体重'], T_END], [1, 1, 2, 2, 3, 4, 4]))
SU = cv2.imread(AI + 'sj21_suna.png')[150:1000, 500:1662]; PLUM = (58, 40, 46); ITA = (1000, 170, 1860, 800)
def ita(im, t):
    a = smooth(seg(t, T_ITA, T_ITA + 0.4)) * (1 - smooth(seg(t, T_ITA1, T_ITA1 + 0.35)))
    if a <= 0: return im
    lay = im.copy(); x0, y0, x1, y1 = ITA; cv2.rectangle(lay, (x0 + 30, y0), (x1 - 30, y1), PLUM, -1); cv2.rectangle(lay, (x0, y0 + 30), (x1, y1 - 30), PLUM, -1)
    for px, py in ((x0 + 30, y0 + 30), (x1 - 30, y0 + 30), (x0 + 30, y1 - 30), (x1 - 30, y1 - 30)): cv2.circle(lay, (px, py), 30, PLUM, -1, cv2.LINE_AA)
    e = smooth(seg(t, M['緑色'] - 0.2, M['4千個'])); z = 0.72 + 0.5 * e; ax, ay = 581 + (640 - 581) * e, 425 + (520 - 425) * e; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2     # 「緑色の小さな卵」で卵へ寄る
    c = cv2.warpAffine(SU, np.float32([[z, 0, cx - ax * z], [0, z, cy - ay * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); m = np.zeros((H, W), np.uint8); cv2.rectangle(m, (x0 + 46, y0 + 16), (x1 - 46, y1 - 16), 255, -1); cv2.rectangle(m, (x0 + 16, y0 + 46), (x1 - 16, y1 - 46), 255, -1)
    for px, py in ((x0 + 46, y0 + 46), (x1 - 46, y0 + 46), (x0 + 46, y1 - 46), (x1 - 46, y1 - 46)): cv2.circle(m, (px, py), 30, 255, -1, cv2.LINE_AA)
    lay[m > 0] = c[m > 0]; return TS.pon(im, lay, ITA, a)
G = CK.make(-62, 12, 180); MICHI = [(-66, -50), (-58, -38), (-48, -25), (-44, -3), (-60, 18), (-72, 30), (-75.2, 39.1), (-80, 55), (-88, 70)]; GC = (1640, 250)
def frame(t):
    cx, cy, z = key(t, CAM); k = jikoku(t); im, P, s = HA.view(cx, cy, z); HA.nami_e(im, P, s, t, k)
    HA.tamago(im, P, s, 0.5 * (1 - smooth(seg(t, 0.5, T_AGARU))) + smooth(seg(t, M['4千個'], T_ASA + 1.5)), k)
    HA.kabuto(im, P, s, t, smooth(seg(t, T_AGARU, M['祖先'] + 1.0)), 0.8 * smooth(seg(t, T_ASA + 0.3, M['飼って'] + 2.0)))
    if t < T_AGARU + 1: HA.tori(im, P, s, t, 9, 0.0, tatsu=0.5)                                                 # 夕方の鳥は、暗くなる前に飛び去る
    if t > T_ASA: HA.tori(im, P, s, t, 34, smooth(seg(t, M['2万個'], M['120キロ'] + 0.6)), oriru=T_ASA + 0.6)    # 朝：群れが降りてくる → ついばむ → 丸く太る
    im = HA.nuru(im, k); HA.tsuki(im, P, s, HA.yoru(k)); im = ita(im, t)
    return HA.chikyu_e(im, G, GC[0], GC[1], MICHI, smooth(seg(t, T_HIKI + 1.2, T_END - 0.9)), smooth(seg(t, T_HIKI + 0.9, T_HIKI + 1.3)) * (1 - smooth(seg(t, T_END - 0.5, T_END - 0.15))), -62, 12)
if __name__ == '__main__': run(frame, T_END, 'sj21')
