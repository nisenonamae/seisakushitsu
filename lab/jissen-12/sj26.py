# sj26「夜空のコウモリ」（4-14。駅3）。絵は全部プログラム（食べる所は影だけ・作り手の決まり：生々しく見せない）
# 小鳥の多くは夜、高い空を渡ります → 夜空を渡る小鳥の列（影絵）／そこへ下から影が → 下から上がるコウモリの影／超音波で追い → 口から輪が飛ぶ／真下へ長く追いかけて → 鳥とコウモリが下へ（雲が上へ流れる）
# そのまま降りずに…23分 → 高さのグラフ：上がって、真下へ落ちて、横ばい／手がかりは…ふんの中から鳥の羽 → 羽が1枚ひらひら／記録計には…超音波と鳥の声とかむ音 → 音の波形3本／25年 → 夜空の列
# 要確認：コウモリの形・グラフ・波形は説明のための形
from dougu import *
M, T_END = narr('sj26')
_r = np.random.RandomState(6); HOSHI = [(int(_r.uniform(0, W)), int(_r.uniform(0, H)), _r.choice([1, 1, 2])) for _ in range(170)]
RETSU = [(_r.uniform(0, 2400), 200 + 60 * math.sin(i) + _r.uniform(-30, 30), _r.uniform(0, 1), 30 + _r.uniform(0, 12)) for i in range(11)]
def sora(t, vy=0.0):
    im = np.zeros((H, W, 3), np.uint8); g = np.linspace(0, 1, H, dtype=np.float32)[:, None]; im[:] = (np.array((62, 26, 20), np.float32) * (1 - g) + np.array((104, 56, 40), np.float32) * g).astype(np.uint8)[:, None, :]
    for x, y, r in HOSHI: cv2.circle(im, (x, int((y - vy * 0.2) % H)), int(r), (200, 190, 180), -1, cv2.LINE_AA)
    for i in range(5): x = (i * 517 - t * 20) % (W + 500) - 250; y = (300 + i * 190 - vy) % (H + 300) - 150; cv2.ellipse(im, (int(x), int(y)), (260, 34), 0, 0, 360, (96, 58, 46), -1, cv2.LINE_AA)
    return im
def koumori(im, x, y, s, t, col=(24, 14, 12)):
    f = math.sin(t * 16); up = 0.25 + 0.75 * f
    for sg in (-1, 1):
        pts = [(x, y - 10 * s), (x + sg * 70 * s, y - 60 * s * up - 20 * s), (x + sg * 150 * s, y - 80 * s * up), (x + sg * 120 * s, y - 10 * s * up + 14 * s), (x + sg * 90 * s, y - 30 * s * up + 6 * s), (x + sg * 55 * s, y + 6 * s + 18 * s * (1 - up)), (x + sg * 25 * s, y - 6 * s), (x, y + 22 * s)]
        cv2.fillPoly(im, [np.array(pts, np.int32)], col, cv2.LINE_AA)
    cv2.ellipse(im, (int(x), int(y)), (int(17 * s), int(30 * s)), 0, 0, 360, col, -1, cv2.LINE_AA); cv2.circle(im, (int(x), int(y - 34 * s)), int(13 * s), col, -1, cv2.LINE_AA)
    for sg in (-1, 1): cv2.fillPoly(im, [np.array([(x + sg * 4 * s, y - 42 * s), (x + sg * 16 * s, y - 62 * s), (x + sg * 14 * s, y - 38 * s)], np.int32)], col, cv2.LINE_AA)
T_KAGE, T_OU, T_SHITA, T_GRAPH, T_HANE, T_NAMI, T_25 = M['そこへ'] - 0.2, M['高い空の'], M['真下へ'] - 0.2, M['そのまま'] - 0.2, M['手がかり'] - 0.2, M['背負わせた'] - 0.2, M['ここまで'] - 0.2
def yoru(t):
    fall = seg(t, T_SHITA, T_GRAPH); vy = 2600 * fall ** 1.4; im = sora(t, vy)
    for i, (x, y, ph, L) in enumerate(RETSU):
        xx = (x - 150 * t) % 2500 - 200
        if i == 5 and t > T_OU: xx = 1000 - 40 * (t - T_OU); y2 = 260 + 420 * smooth(fall); TR.kage(im, xx, y2, L * 1.5, (t * 9) % 1, (180, 160, 150), rot=-50 * smooth(fall)); hx, hy = xx, y2; continue
        if fall <= 0: TR.kage(im, xx, y, L, (t * 6 + ph) % 1, (176, 150, 140), rot=-3)
    if t > T_KAGE:
        u = smooth(seg(t, T_KAGE, T_OU + 1.5)); bx = 1000 - 40 * max(t - T_OU, 0) + 60; by = 1300 - (1300 - 520) * u + (420 * smooth(fall) - 130 * smooth(fall)); koumori(im, bx, by, 1.5, t)
        if T_OU + 0.5 < t < T_GRAPH:                                 # 超音波の輪
            for j in range(3): ph = ((t * 2.2) + j / 3.0) % 1.0; lay = im.copy(); cv2.ellipse(lay, (int(bx), int(by - 60)), (int(60 + 200 * ph), int(60 + 200 * ph)), -90, -40, 40, (230, 210, 150), 4, cv2.LINE_AA); im = cv2.addWeighted(im, ph, lay, 1 - ph, 0)
    return im
def graph(t):
    im = np.full((H, W, 3), (74, 52, 44), np.uint8); pts = [(260, 760), (520, 420), (760, 300), (860, 300), (900, 640), (1000, 660), (1300, 650), (1660, 655)]
    cv2.line(im, (220, 860), (1700, 860), (150, 130, 120), 4, cv2.LINE_AA); cv2.line(im, (220, 860), (220, 220), (150, 130, 120), 4, cv2.LINE_AA)
    g = seg(t, T_GRAPH + 0.3, M['相手は'] - 0.3); n = 200; P = np.array(catmull(pts, n=n)[0]); i = max(int(g * (len(P) - 1)), 1)
    cv2.polylines(im, [P[:i + 1].astype(np.int32)], False, (120, 214, 250), 9, cv2.LINE_AA); koumori(im, P[i][0], P[i][1] - 30, 0.5, t, (30, 20, 16))
    if g > 0.62: cv2.rectangle(im, (1000, 880), (int(1000 + 660 * seg(g, 0.62, 1.0)), 900), (120, 214, 250), -1)     # 23分のあいだ（横ばいの長さ）
    return im
def hane(t):
    im = sora(t); u = t - T_HANE; x = 960 + 120 * math.sin(u * 1.7); y = 200 + 110 * u; a = 30 * math.sin(u * 1.7)
    cv2.ellipse(im, (int(x), int(y)), (26, 110), a, 0, 360, (190, 176, 168), -1, cv2.LINE_AA); c, s = math.cos(math.radians(a + 90)), math.sin(math.radians(a + 90)); cv2.line(im, (int(x - 140 * c), int(y - 140 * s)), (int(x + 120 * c), int(y + 120 * s)), (120, 104, 98), 5, cv2.LINE_AA); return im
def nami(t):
    im = np.full((H, W, 3), (74, 52, 44), np.uint8)
    for j, (t0, col, f, amp) in enumerate(((M['追いつめる'], (230, 210, 150), 38.0, 1.0), (M['鳥の声'], (176, 200, 240), 14.0, 0.8), (M['かむ音'], (150, 150, 240), 5.0, 1.2))):
        a = smooth(seg(t, t0 - 0.2, t0 + 0.2)); y0 = 300 + 240 * j; xs = np.arange(260, 1660, 4); env = np.exp(-((xs - 960 - 300 * math.sin(t * 0.8 + j)) / 380.0) ** 2) if j < 2 else (np.sin(xs * 0.012 + t * 3) > 0.6) * 1.0
        ys = y0 + 80 * amp * a * env * np.sin(xs * 0.01 * f + t * (6 + 3 * j)); cv2.polylines(im, [np.stack([xs, ys], 1).astype(np.int32)], False, col, 5, cv2.LINE_AA)
    return im
def frame(t):
    if t < T_GRAPH + 0.35: return toke(yoru(t), graph(t), smooth(seg(t, T_GRAPH, T_GRAPH + 0.35)))
    if t < T_HANE + 0.35: return toke(graph(t), hane(t), smooth(seg(t, T_HANE, T_HANE + 0.35)))
    if t < T_NAMI + 0.35: return toke(hane(t), nami(t), smooth(seg(t, T_NAMI, T_NAMI + 0.35)))
    return toke(nami(t), yoru(t - T_25), smooth(seg(t, T_25, T_25 + 0.4)))
if __name__ == '__main__': run(frame, T_END, 'sj26')
