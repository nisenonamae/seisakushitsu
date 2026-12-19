# しるし（作り手・2026-12-19「円のやつが安っぽい」「経路の線も、ドイツの点も安っぽい」→ 丸い輪・丸い点・ただの線をやめる）
#   pin＝地図に落ちてきて はずむ ピン（2色の塗り分け・濃いふち・地面の影）／dashes＝角の丸い破線（濃いふち付き）／burst＝短い光のすじが放射に飛ぶ
import math, numpy as np, cv2
OUT = (60, 26, 52)
def pin(im, x, y, age, col=(70, 50, 235), col2=(50, 34, 190), r=27, s=1.0):
    """先が (x, y) に刺さる。age＝出てからの秒（0.28秒で落ちてきて、少し はずむ）。s＝大きさ（0で消える）"""
    if age <= 0 or s <= 0.03: return
    d = min(age / 0.28, 1.0); fall = (1 - d) ** 2 * 340; b = 0 if age < 0.28 else math.exp(-(age - 0.28) * 7) * math.sin((age - 0.28) * 22)
    sy, sx = 1 - 0.2 * b, 1 + 0.15 * b; r = r * s; ty = y - fall; cy = ty - 2.2 * r * sy
    ov = im.copy(); cv2.ellipse(ov, (int(x + 4 * s), int(y + 3 * s)), (int(r * 0.8 * (0.4 + 0.6 * d)), int(r * 0.28 * (0.4 + 0.6 * d))), 0, 0, 360, (40, 18, 50), -1, cv2.LINE_AA); cv2.addWeighted(ov, 0.5 * d, im, 1 - 0.5 * d, 0, im)
    def tear(rr, a0=140, a1=400, tip=0):
        th = np.radians(np.linspace(a0, a1, 44)); return np.array([(x + math.cos(a) * rr * sx, cy + math.sin(a) * rr * sy) for a in th] + [(x, ty + tip)], np.float32).round().astype(np.int32)
    cv2.fillPoly(im, [tear(r + 6 * s, tip=9 * s)], OUT, cv2.LINE_AA); cv2.fillPoly(im, [tear(r)], col, cv2.LINE_AA); cv2.fillPoly(im, [tear(r, 270, 400)], col2, cv2.LINE_AA)
    cv2.circle(im, (int(x), int(cy)), int(r * 0.42), (214, 240, 250), -1, cv2.LINE_AA); cv2.circle(im, (int(x - r * 0.42), int(cy - r * 0.45 * sy)), max(int(r * 0.13), 2), (255, 255, 255), -1, cv2.LINE_AA)
def dashes(im, pts, dash=22.0, gap=16.0, w=9, col=(255, 255, 255), pop=3):
    """pts（N×2）にそって、角の丸い破線。先頭の pop 本は小さめ（出てきたばかり）"""
    p = np.asarray(pts, np.float32)
    if len(p) < 2: return
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); per = dash + gap; n = int(L[-1] // per) + 1; segs = []
    for i in range(n):
        a, b = i * per, min(i * per + dash, L[-1])
        if b - a < 2: continue
        m = (L >= a) & (L <= b); q = p[m]
        if len(q) >= 2: segs.append((q.round().astype(np.int32), min((n - i) / pop, 1.0)))
    for q, f in segs: cv2.polylines(im, [q], False, OUT, int((w + 8) * (0.5 + 0.5 * f)), cv2.LINE_AA); [cv2.circle(im, tuple(int(v) for v in e), int((w + 8) * (0.5 + 0.5 * f) / 2), OUT, -1, cv2.LINE_AA) for e in (q[0], q[-1])]
    for q, f in segs: cv2.polylines(im, [q], False, col, max(int(w * (0.5 + 0.5 * f)), 2), cv2.LINE_AA); [cv2.circle(im, tuple(int(v) for v in e), max(int(w * (0.5 + 0.5 * f) / 2), 1), col, -1, cv2.LINE_AA) for e in (q[0], q[-1])]
def burst(im, x, y, u, n=9, r0=34, r1=120, ln=46, col=(214, 240, 250)):
    """u：0→1。短い光のすじが放射に飛んで消える"""
    if not 0 < u < 1: return
    e = 1 - (1 - u) ** 2
    for i in range(n):
        a = -math.pi / 2 + (i - (n - 1) / 2) * (math.pi * 1.5 / n); ra = r0 + (r1 - r0) * e; rb = ra + ln * (1 - u)
        p0 = (int(x + math.cos(a) * ra), int(y + math.sin(a) * ra)); p1 = (int(x + math.cos(a) * rb), int(y + math.sin(a) * rb))
        cv2.line(im, p0, p1, OUT, 15, cv2.LINE_AA); cv2.line(im, p0, p1, col, 8, cv2.LINE_AA)

# ===== 地図の絵柄に合わせたしるし（作り手・2026-12-19「場所を示す点も鳥の経路も、世界地図の世界観に合わせて。チグハグ」）=====
#   地図と同じ作り：ベタ塗り2色＋岸と同じ水色の帯でふちどる。場所は「その土地の小さな目じるし」（山と同じ描き方）、経路は「飛び石」
DK = (110, 20, 40); B1 = (255, 214, 140); B2 = (255, 120, 72)
def dot(im, x, y, r, col=(250, 240, 236)):
    x, y = int(x), int(y); cv2.circle(im, (x, y), int(r + 7), DK, -1, cv2.LINE_AA); cv2.circle(im, (x, y), int(r + 4), B1, -1, cv2.LINE_AA); cv2.circle(im, (x, y), int(r), col, -1, cv2.LINE_AA)
def dots(im, pts, step=34.0, r=8, col=(250, 240, 236), pop=3):
    p = np.asarray(pts, np.float32)
    if len(p) < 2: return
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); n = int(L[-1] // step)
    for i in range(n + 1):
        j = int(np.searchsorted(L, i * step)); j = min(j, len(p) - 1); f = min((n - i + 1) / pop, 1.0); dot(im, p[j][0], p[j][1], r * (0.45 + 0.55 * f), col)
def mark(im, x, y, kind, age, s=1.0):
    """kind：'ie'＝赤い屋根の家（ドイツ）／'ki'＝アカシアの木と丸い小屋（ナイル川の上流）。age＝出てからの秒（下からぽんと生える）"""
    if age <= 0 or s <= 0.03: return
    d = min(age / 0.3, 1.0); pop = (d + 0.28 * math.sin(d * math.pi)) * s; u = 30 * pop
    for rr, c in ((2.05, DK), (1.85, B2), (1.5, B1)): cv2.ellipse(im, (int(x), int(y)), (int(u * rr), int(u * rr * 0.5)), 0, 0, 360, c, -1, cv2.LINE_AA)
    cv2.ellipse(im, (int(x), int(y)), (int(u * 1.3), int(u * 0.62)), 0, 0, 360, (96, 208, 160) if kind == 'ie' else (96, 200, 252), -1, cv2.LINE_AA)
    P = lambda a, b: (int(x + a * u), int(y - b * u)); poly = lambda pts, c: cv2.fillPoly(im, [np.array([P(*q) for q in pts], np.int32)], c, cv2.LINE_AA)
    if kind == 'ie':
        poly([(-.78, 0), (-.78, .95), (.78, .95), (.78, 0)], DK); poly([(-.66, .06), (-.66, .9), (0, .9), (0, .06)], (226, 240, 250)); poly([(0, .06), (0, .9), (.66, .9), (.66, .06)], (196, 214, 232))
        poly([(-1.02, .84), (0, 1.86), (1.02, .84)], DK); poly([(-.86, .9), (0, 1.72), (0, .9)], (70, 60, 232)); poly([(0, .9), (0, 1.72), (.86, .9)], (52, 40, 184))
        poly([(-.14, .06), (-.14, .5), (.14, .5), (.14, .06)], (60, 60, 130)); poly([(.36, 1.2), (.36, 1.75), (.58, 1.75), (.58, 1.0)], DK)
    else:
        poly([(-.16, 0), (-.1, 1.15), (.1, 1.15), (.16, 0)], DK); poly([(-.07, .04), (-.04, 1.1), (.04, 1.1), (.07, .04)], (60, 90, 150))
        cv2.ellipse(im, P(0, 1.38), (int(u * 1.12), int(u * 0.5)), 0, 0, 360, DK, -1, cv2.LINE_AA); cv2.ellipse(im, P(0, 1.4), (int(u * 1.0), int(u * 0.4)), 0, 0, 360, (58, 150, 78), -1, cv2.LINE_AA); cv2.ellipse(im, P(-.2, 1.48), (int(u * 0.62), int(u * 0.22)), 0, 0, 360, (72, 190, 120), -1, cv2.LINE_AA)
        poly([(.5, 0), (.5, .42), (1.1, .42), (1.1, 0)], DK); poly([(.56, .04), (.56, .4), (1.04, .4), (1.04, .04)], (150, 200, 235)); poly([(.4, .38), (.8, .86), (1.2, .38)], DK); poly([(.5, .42), (.8, .78), (1.1, .42)], (70, 120, 190))
