# sj33「頭の上」（4-21。結び）
# 日本に戻ってきました…4年半 → 世界地図に、これまでの道すじが順にのびて輪が閉じる／5日間飛びつづけた鳥…ごみの山を前に旅をやめた鳥 → 出会った鳥たちが順に1羽ずつ（オオジシギ・オオソリハシシギ・コオバシギ・コウノトリ）
# 昔の人は鳥は月へ行くのだと → 1-5 の月の絵／けれどキョクアジサシは…地球と月を3往復 → 地球と月のあいだを点が3往復／そして今夜もあなたの頭の上を → 夜の日本の町と月。その手前を1羽の影が横切る
# 要確認：道すじはおおよそ。地球と月の図は縮尺どおりではない
from dougu import *
import sj12 as S12, sj13 as S13, sj15 as S15, kooba as KB
M, T_END = narr('sj33', tail=1.2)
KOU = Tori('sj25_kou.png'); C = Chizu(-180.0, 180.0, -52.0, 80.0, 14.6)
MICHI = [C.michi(p, n=80) for p in ([(142, 43), (148, 10), (152, -30)], [(152, -28), (124, 30), (122, 38)], [(122, 38), (160, 55), (179, 60)], [(-179, 60), (-160, 61)], [(-150, 64), (-100, 52), (-66, 44)], [(-66, 44), (-61, 25), (-60, 9)], [(-56, 5), (-70, 30), (-75, 39)], [(-75, 39), (-82, 55), (-88, 68)], [(-80, 70), (-30, 58), (-3, 52), (-4, 36), (-10, 14)], [(-10, 14), (-6, 36), (10, 51)], [(10, 51), (29, 41), (33, 15), (28, -27)], [(28, -27), (49, 10), (86, 23), (128, 50)], [(128, 50), (127, 38), (130, 32)])]
TSUKI = cv2.resize(cv2.imread(AI + 'sj04_yoru.png'), (W, H), interpolation=cv2.INTER_CUBIC)
T_TORI, T_TSUKI, T_AJI, T_YORU = M['5日間'] - 0.25, M['昔の人'] - 0.25, M['けれど'] - 0.2, M['そして今夜'] - 0.3
def chizu(t):
    cx, cy = C.XY(0, 20); im, P = C.view(cx + 0.0, cy, 0.73); g = seg(t, 0.3, T_TORI - 0.5) * len(MICHI)
    for i, r in enumerate(MICHI):
        if g > i: sen(im, P, r, min(g - i, 1.0), w=6, dot=(i == int(g)))
    return im
def toritachi(t):
    im = np.full((H, W, 3), (74, 52, 44), np.uint8); k = sum(t >= M[w] - 0.25 for w in ('5日間', '内臓を', '2週間で', 'ごみの山')) - 1; t0 = M[('5日間', '内臓を', '2週間で', 'ごみの山')[k]] - 0.25; a = seg(t, t0, t0 + 0.25); sc = 0.9 + 0.1 * (a + 0.3 * math.sin(a * math.pi))
    if k == 0: p = (t * 5.5) % 1.0; j = int(p * 8) % 8; put(im, S13.HANE[j], 760, 560, 1.5 * sc, anchor=S13.HA[j])
    elif k == 1: p = (t * 5.5) % 1.0; j = S15.HORD[int(p * 6)]; put(im, S15.TOBU[j], 700, 560, 1.3 * sc, anchor=S15.HB[j])
    elif k == 2: put(im, KB.FUTO, 960, 800, 1.5 * sc, anchor=KB.FT[3])
    else: KOU.tatsu(im, 960, 900, 1.15 * sc, 0)
    return im
def aji(t):
    im = np.full((H, W, 3), (58, 28, 22), np.uint8); e, m = (420, 560), (1560, 480); cv2.circle(im, e, 150, (200, 140, 60), -1, cv2.LINE_AA); cv2.ellipse(im, (e[0] - 30, e[1] - 20), (70, 90), 20, 0, 360, (110, 170, 90), -1, cv2.LINE_AA); cv2.ellipse(im, (e[0] + 60, e[1] + 50), (40, 50), -30, 0, 360, (110, 170, 90), -1, cv2.LINE_AA)
    cv2.circle(im, m, 60, (232, 236, 240), -1, cv2.LINE_AA); cv2.circle(im, (m[0] - 18, m[1] - 12), 14, (210, 216, 224), -1, cv2.LINE_AA)
    u = seg(t, M['一生'] - 0.2, M['3往復'] + 1.4) * 3; n = int(u); f = u - n; x0, x1 = e[0] + 160, m[0] - 70
    for i in range(min(n, 3) + (1 if n < 3 else 0)):
        ff = 1.0 if i < n else f; yy = 520 + 26 * (i - 1); pts = []
        for s in np.linspace(0, ff, 60): tri = 1 - abs(2 * s - 1); pts.append((x0 + (x1 - x0) * tri, yy - 90 * math.sin(math.pi * tri) * (1 if s < 0.5 else -1) * 0.5))
        cv2.polylines(im, [np.array(pts, np.int32)], False, (150, 220, 255), 4, cv2.LINE_AA)
        if i == n and n < 3: TR.kage(im, pts[-1][0], pts[-1][1], 34, (t * 6) % 1, (240, 236, 230), rot=0 if f < 0.5 else 180)
    return im
def yoru(t):
    im = S12.MURA.copy(); u = seg(t, M['誰かが'] - 0.8, T_END)
    TR.kage(im, 2300 - 1700 * u, 300 - 50 * u, 60, (t * 6) % 1, (44, 26, 30), rot=-3); return im
def frame(t):
    if t < T_TORI + 0.3: return toke(chizu(t), toritachi(max(t, T_TORI)), smooth(seg(t, T_TORI, T_TORI + 0.3)))
    if t < T_TSUKI + 0.35: return toke(toritachi(t), TSUKI, smooth(seg(t, T_TSUKI, T_TSUKI + 0.35)))
    if t < T_AJI + 0.35: return toke(TSUKI, aji(t), smooth(seg(t, T_AJI, T_AJI + 0.35)))
    return toke(aji(t), yoru(t), smooth(seg(t, T_YORU, T_YORU + 0.5)))
if __name__ == '__main__': run(frame, T_END, 'sj33')
