# sj29「道は生まれつきか」（4-17）
# 東へ渡る群れのひなを西の群れのすむ土地へ運んで → 地図：東ヨーロッパから西へ、箱の印が動く／秋…みな発ったあとで放しました → だれもいない秋の空（屋根の絵）に1羽／それでも若鳥が向かったのは南東 → 地図：放した所から南東へ矢印
# 別の小鳥では、南西と南東を掛け合わせると…真南 → 3本の矢印：南西（親）・南東（親）・まん中の真南（子）
# 要確認：運んだ場所（バルト海の東 → ドイツ西部）はおおよそ。昔の実験の話
from dougu import *
M, T_END = narr('sj29')
KOU = Tori('sj25_kou.png'); YANE = bg('sj27_yane.png'); C = Chizu(-20.0, 55.0, -36.0, 60.0, 26.0); A0, A1 = (21.0, 54.5), (7.0, 51.5)
HAKOBU = C.michi([A0, (14, 54), A1], n=120); MUKI = C.michi([A1, (11, 47), (15, 43)], n=120)
T_SORA, T_MAP2, T_YA = M['そして秋'] - 0.2, M['それでも'] - 0.2, M['別の小鳥'] - 0.2
def ya(im, p0, th, L, col, w=14):
    p1 = (int(p0[0] + L * math.cos(th)), int(p0[1] + L * math.sin(th))); cv2.line(im, (int(p0[0]), int(p0[1])), p1, col, w, cv2.LINE_AA)
    for d in (2.6, -2.6): cv2.line(im, p1, (int(p1[0] + 46 * math.cos(th + d)), int(p1[1] + 46 * math.sin(th + d))), col, w, cv2.LINE_AA)
def map1(t):
    g = smooth(seg(t, M['東へ渡る'] + 0.6, M['運んで'] + 1.2)); cx, cy = C.XY(13, 51); im, P = C.view(cx, cy, 1.7); sen(im, P, HAKOBU, g, w=7, dot=False)
    x, y = P(HAKOBU[int(g * (len(HAKOBU) - 1))]); cv2.rectangle(im, (x - 26, y - 22), (x + 26, y + 22), (120, 170, 214), -1, cv2.LINE_AA); cv2.rectangle(im, (x - 26, y - 22), (x + 26, y - 10), (96, 140, 190), -1); return im
def sora(t): im = YANE.copy(); KOU.tobu(im, 2100 - 330 * (t - T_SORA), 300 + 20 * math.sin(t * 2), 0.42, t, hz=2.2); return im
def map2(t):
    g = smooth(seg(t, T_MAP2 + 0.4, M['生まれた群れ'] + 0.6)); cx, cy = C.XY(11, 48); im, P = C.view(cx, cy, 1.7); sen(im, P, MUKI, g, w=9); x, y = P(C.XY(*A1)); SH.ten(im, x, y, 13); return im
def yajirushi(t):
    im = np.full((H, W, 3), (74, 52, 44), np.uint8); c = (960, 330); a1 = smooth(seg(t, T_YA + 0.4, T_YA + 0.9)); a2 = smooth(seg(t, M['掛け合わせ'] - 1.2, M['掛け合わせ'] - 0.7)); a3 = smooth(seg(t, M['まん中'] - 0.2, M['真南'] + 0.3))
    if a1 > 0: ya(im, c, math.radians(135), 520 * a1, (150, 170, 200))
    if a2 > 0: ya(im, c, math.radians(45), 520 * a2, (150, 170, 200))
    if a3 > 0: ya(im, c, math.radians(90), 560 * a3, (120, 214, 250), 18)
    cv2.circle(im, c, 22, (240, 230, 220), -1, cv2.LINE_AA); return im
def frame(t):
    if t < T_SORA + 0.35: return toke(map1(t), sora(t), smooth(seg(t, T_SORA, T_SORA + 0.35)))
    if t < T_MAP2 + 0.35: return toke(sora(t), map2(t), smooth(seg(t, T_MAP2, T_MAP2 + 0.35)))
    return toke(map2(t), yajirushi(t), smooth(seg(t, T_YA, T_YA + 0.4)))
if __name__ == '__main__': run(frame, T_END, 'sj29')
