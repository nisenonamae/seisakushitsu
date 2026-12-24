# デラウェア湾の浜（4-8〜4-11 で使う1つの場所）。作り手・2026-12-24：カブトガニは「等間隔に並んでるわけない」「生き物なんだから動く」→ 波打ちぎわにかたまって重なり、波に合わせて少しずつ這う
#   調べたこと：5〜6月の満月・新月の夜の満ち潮に、波のおだやかな湾の砂浜の波打ちぎわ（満潮の線）へ上がる。メスの後ろにオスが1匹つかまり、まわりにほかのオスが集まる。メスは砂にもぐって緑色の卵を産む。オスの方がずっと多い
from dougu import *
import kooba as KB
HM = cv2.imread(AI + 'sj20_hama.png')[:, :-10]; SB = max(W / HM.shape[1], H / HM.shape[0]); HY = 368.0
KA = dan('sj21_kabuto.png'); assert len(KA) == 8, len(KA); MESU, OSU, TSUGAI, MURE4, YOKO, HORU, FUNE, TAMAGO = [flip(k) for k in KA[:6]] + KA[6:]   # カブトガニは頭を右（浜の方）へ
_WY = np.array([380, 440, 500, 560, 620, 680, 740, 800, 860, 1000], np.float32); _WX = np.array([1400, 1310, 1204, 924, 678, 485, 350, 215, 13, -420], np.float32)
def nagisa(y): return float(np.interp(y, _WY, _WX))                # 波打ちぎわの x（絵の座標）
def oku(y): return max((y - HY) / (1114.0 - HY), 0.02)             # 奥行き：手前 1 → 水平線 0
def view(cx, cy, z, img=None):
    img = HM if img is None else img; s = SB * z; w, h = W / s, H / s; cx = min(max(cx, w / 2), img.shape[1] - w / 2); cy = min(max(cy, h / 2), img.shape[0] - h / 2)
    Mx = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]]); return cv2.warpAffine(img, Mx, (W, H), flags=cv2.INTER_LINEAR if z > 0.8 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE), (lambda x, y: (W / 2 + (x - cx) * s, H / 2 + (y - cy) * s)), s
# 時刻の色（同じ絵のまま、空と光だけ変える）：0＝昼 1＝夕方 2＝満月の夜 3＝夜明け
_IRO = np.array([[(1.0, 1.0, 1.0), (0, 0, 0)], [(0.84, 0.9, 1.06), (6, 4, 18)], [(0.66, 0.52, 0.42), (38, 16, 6)], [(0.98, 0.93, 1.04), (4, 6, 14)]], np.float32)
def iro(k):
    k = k % 4.0; i = int(k); f = k - i; a = _IRO[i] * (1 - f) + _IRO[(i + 1) % 4] * f; return a[0], a[1]
def nuru(im, k):                                                   # 画面の絵に時刻の色をかける（生き物もいっしょに）
    m, o = iro(k)
    if abs(m - 1).max() < 0.01: return im
    return cv2.merge([cv2.convertScaleAbs(c, alpha=float(m[i]), beta=float(o[i])) for i, c in enumerate(cv2.split(im))])
def yoru(k): k = k % 4.0; return max(0.0, 1 - abs(k - 2.0))        # 夜の度合い
def tsuki(im, P, s, a):                                            # 満月と、水面の月の道
    if a <= 0.02: return
    x, y = P(430, 150); r = int(46 * s); lay = im.copy(); cv2.circle(lay, (int(x), int(y)), int(r * 2.1), (120, 96, 70), -1, cv2.LINE_AA); cv2.circle(lay, (int(x), int(y)), r, (214, 240, 250), -1, cv2.LINE_AA)
    for i in range(26):                                             # 月の道：短い光のすじを、海の上にだけ
        yy = 384 + (i * 0.618 % 1.0) ** 1.4 * 360; q = oku(yy); xx = 430 + (i * 37 % 100 - 50) * (0.5 + 2.2 * q)
        if xx + 40 * q > nagisa(yy) - 30: continue
        X, Y = P(xx, yy); cv2.ellipse(lay, (int(X), int(Y)), (max(int((10 + 46 * q) * s), 2), max(int((1.2 + 3 * q) * s), 1)), 0, 0, 360, (176, 204, 220), -1, cv2.LINE_AA)
    cv2.addWeighted(lay, a, im, 1 - a, 0, im)
def nami(t): return 0.5 + 0.5 * math.sin(t * 1.25) * (0.75 + 0.25 * math.sin(t * 0.37 + 1))   # 波の寄せ引き 0〜1
def nami_e(im, P, s, t, k):                                        # 寄せる波：波打ちぎわの線に沿って、うすい水と白い泡が砂の上へ上がって引く
    n = nami(t); d = 26 + 62 * n; ys = np.arange(385, 1130, 18.0); L = [P(nagisa(y) - 30 * oku(y), y) for y in ys]; R_ = [P(nagisa(y) + d * oku(y) * (1 + 0.18 * math.sin(y * 0.021 + t * 0.6)), y) for y in ys]
    m, o = iro(k); wc = tuple(float(v) for v in np.clip(np.array((196, 170, 124), np.float32) * m + o, 0, 255)); fc = tuple(float(v) for v in np.clip(np.array((244, 240, 232), np.float32) * m + o, 0, 255))
    lay = im.copy(); cv2.fillPoly(lay, [np.array(L + R_[::-1], np.int32)], wc, cv2.LINE_AA); cv2.addWeighted(lay, 0.55, im, 0.45, 0, im)
    cv2.polylines(im, [np.array(R_, np.int32)], False, fc, max(int(5 * s), 2), cv2.LINE_AA)
# カブトガニの群れ：かたまり（メス1＋オス数匹）を波打ちぎわにばらばらに。奥ほど小さい
_r = np.random.RandomState(7); KATA = []
for _i in range(30):
    y = 400 + 440 * _r.uniform(0, 1) ** 0.62; n = int(_r.choice([1, 2, 2, 3, 4, 5])); g = []
    for _j in range(n): g.append((_r.uniform(-190, 190) if _j else 0.0, _r.uniform(-80, 80) if _j else 0.0, _r.uniform(-24, 24), 0 if _j == 0 else 1, _r.uniform(0, 6.28), _r.uniform(0.85, 1.12)))
    KATA.append((y, _r.uniform(-50, 190), _r.uniform(0, 1), g))
KATA.sort(key=lambda q: q[0])
def kabuto(im, P, s, t, ryo, hikeru=0.0, n_max=30):
    """ryo 0→1：海から上がってくる割合（早い順は乱数）。hikeru 0→1：海へ帰っていく。波が来たときに少し進み、止まり、向きを変える"""
    for (y, off, jun, g) in KATA[:n_max]:
        a = min(max((ryo * 1.35 - jun) / 0.35, 0.0), 1.0); b = min(max((hikeru * 1.35 - (1 - jun)) / 0.35, 0.0), 1.0)
        if a <= 0 or b >= 1: continue
        k = oku(y); e = a * a * (3 - 2 * a) * (1 - b * b * (3 - 2 * b)); x0 = nagisa(y) + (off - 150 * (1 - e)) * k                      # 水の中（左）から浜へ
        for (dx, dy, rot, kind, ph, sz) in sorted(g, key=lambda q: q[1]):
            st = math.floor(t * 0.5 + ph); u = (t * 0.5 + ph) % 1.0; r1 = np.random.RandomState(int(st * 7 + ph * 1000) % 100000).uniform(-1, 1, 2); r0 = np.random.RandomState(int((st - 1) * 7 + ph * 1000) % 100000).uniform(-1, 1, 2)
            mv = smooth(min(u / 0.35, 1.0)); jx, jy = (r0[0] + (r1[0] - r0[0]) * mv) * 9, (r0[1] + (r1[1] - r0[1]) * mv) * 5; wig = 3.5 * math.sin(t * 9 + ph) * (1 - mv) * (0.3 if e >= 1 else 1)   # 少し進んで止まる。這うとき体が左右にゆれる
            sp = MESU if kind == 0 else OSU; sc = 0.95 * sz * k * s / SB; X, Y = P(x0 + (dx * e + jx) * k, y + (dy + jy) * k)
            if -200 < X < W + 200 and -100 < Y < H + 100: put(im, sp, X, Y, sc, rot=rot * e + wig + (r0[0] + (r1[0] - r0[0]) * mv) * 7)
# 砂の上の卵（緑の小さな点）：波打ちぎわの少し上に、帯になって散らばる
_r2 = np.random.RandomState(3); TMG = [(400 + 520 * _r2.uniform(0, 1) ** 0.6, _r2.uniform(20, 150), _r2.uniform(0, 1)) for _ in range(900)]
def tamago(im, P, s, ryo, k):
    m, o = iro(k); c = tuple(float(v) for v in np.clip(np.array((70, 172, 118), np.float32) * m + o, 0, 255))
    for (y, off, j) in TMG:
        if j > ryo: continue
        q = oku(y); X, Y = P(nagisa(y) + off * q, y); r = max(int(7.5 * q * s / SB), 2)
        if 0 <= X < W and 0 <= Y < H: cv2.circle(im, (int(X), int(Y)), r, c, -1, cv2.LINE_AA)
# 浜のコオバシギ：歩く（足を交互に）→ 止まる → ついばむ をばらばらの間で。奥ほど小さい
def _ashi2(im, X, Y, sc, ph, col=(58, 62, 66)):                    # 歩く足：2本を交互に前後へ（絵の足の代わりに計算で）
    for i in (0, 1):
        a = math.sin(ph * 2 * math.pi + i * math.pi); fx = X + (10 + 16 * a) * sc * (1 if True else -1); ky = Y - 30 * sc; lift = max(0.0, math.cos(ph * 2 * math.pi + i * math.pi)) * 9 * sc
        cv2.line(im, (int(X + 4 * sc), int(ky - 22 * sc)), (int(X + (6 + 8 * a) * sc), int(ky)), col, max(int(5 * sc), 1), cv2.LINE_AA); cv2.line(im, (int(X + (6 + 8 * a) * sc), int(ky)), (int(fx), int(Y - lift)), col, max(int(4 * sc), 1), cv2.LINE_AA)
_r3 = np.random.RandomState(11); TORI = sorted([(430 + 430 * _r3.uniform(0, 1) ** 0.7, _r3.uniform(40, 560), _r3.uniform(0, 100), _r3.uniform(0, 1), _r3.choice([-1, 1])) for _ in range(40)], key=lambda q: q[0])
def tori(im, P, s, t, n, futo=0.0, tatsu=None, oriru=None, t_or=0.0):
    """n 羽。futo 0〜1。oriru＝降りてくる時刻（それより前はいない）。tatsu＝飛び立つ時刻"""
    for i, (y, off, ph, jun, mk) in enumerate(TORI):
        if jun * 40 >= n: continue
        q = oku(y); sc = 0.62 * q * s / SB; cyc = 5.2 + (ph % 2.3); u = ((t + ph) % cyc) / cyc; wx = 40 * math.sin((t + ph) * 0.23) + 26 * math.sin((t + ph) * 0.41 + 2)            # ゆっくり歩きまわる
        X, Y = P(nagisa(y) + (off + wx) * q, y)
        if oriru is not None:
            v = (t - oriru - jun * 1.6) / 1.3
            if v < 0: continue
            if v < 1: e = 1 - (1 - v) ** 2; KB.tobu(im, X + (1 - e) * 520 * q * s / SB + 20 * sc, Y - (1 - e) ** 1.5 * 430 * q * s / SB - 150 * sc * (1 - v), sc, t, ph, rot=-10 * (1 - v)); continue
        if tatsu is not None and t > tatsu + jun * 1.2:
            v = t - tatsu - jun * 1.2; d = (9 * v + 16 * v * v) * 355 * sc; KB.tobu(im, X - d * 0.9, Y - 150 * sc - d * 0.42, sc, t, ph, hz=9, rot=18)      # 飛び立ち：はじめから1秒に体9こぶん、1秒後には25こぶん（小さなシギは数秒で時速 50 km をこえる）
            continue
        fx = 1 + 0.26 * futo; fy = 1 + 0.12 * futo; aruku = u < 0.42 and abs(math.cos((t + ph) * 0.23)) > 0.25
        if aruku:
            sp, an = KB.TATSU, KB.FT[1]; put(im, sp, X, Y - 3 * sc * abs(math.sin((t + ph) * 9)), sc, anchor=an, sx=fx, sy=fy)
        elif u < 0.52: put(im, KB.TATSU if futo < 0.7 else KB.FUTO, X, Y, sc, anchor=KB.FT[1 if futo < 0.7 else 3], sx=fx if futo < 0.7 else 1, sy=fy if futo < 0.7 else 1)
        else: put(im, KB.TSUIBAMU, X, Y, sc, anchor=KB.FT[2], rot=5 * math.sin((t + ph) * 15), sx=fx, sy=fy)
def fune(im, P, s, t, a, k):                                       # 沖の漁船（小さく・ゆっくり右へ）
    if a <= 0.02: return
    X, Y = P(250 + 26 * t, 380); m, o = iro(k); sp = (np.clip(FUNE[0].astype(np.float32) * m + o, 0, 255).astype(np.uint8), FUNE[1] * a); put(im, sp, X, Y + 2 * math.sin(t * 1.1), 0.27 * s / SB, anchor=(FUNE[0].shape[1] // 2, FUNE[0].shape[0] - 6), rot=1.5 * math.sin(t * 0.9))

# 空を飛ぶコオバシギの群れ（頭は左）。nuke＝(始まり, 終わり, 残す数)：その間に、後ろの鳥から1羽ずつ遅れて画面の外へ落ちていく
_r4 = np.random.RandomState(5); SORA = sorted([(_r4.uniform(-60, 760), _r4.uniform(-190, 210), _r4.uniform(0, 1), _r4.uniform(0, 1)) for _ in range(24)], key=lambda q: q[0])
def mure_sora(im, t, n=12, x0=640, y0=470, nuke=None, dx=0.0, dy=0.0, sc0=0.52):
    for i, (ax, ay, ph, jun) in enumerate(SORA[:n]):
        x = x0 + ax + dx + 10 * math.sin(t * 0.7 + ph * 6); y = y0 + ay + dy + 9 * math.sin(t * 0.9 + ph * 9); sc = sc0 * (1 + ay / 900.0)
        if nuke and i >= nuke[2]:
            v = max(t - nuke[0] - (nuke[1] - nuke[0]) * (n - 1 - i) / max(n - nuke[2], 1), 0.0); x += 260 * v * v; y += 90 * v * v      # 遅れて、下がって、画面の外へ
        if -300 < x < W + 300 and -200 < y < H + 200: KB.tobu(im, x, y, sc, t, ph, hz=7.5 + ph)
def chikyu_e(im, G, cx, cy, pts, g, a, lo0, la0, iro=(80, 92, 226)):   # 小さな地球をその場にぽんと出す（a 0→1）
    if a <= 0.02: return im
    import chikyu as CK, tsunagi as TS
    lay = im.copy(); CK.oku(lay, G, cx, cy, [], 0); CK.michi(lay, G, cx, cy, pts, g, lo0, la0, iro); R = G['R'] + 12; return TS.pon(im, lay, (int(cx - R), int(cy - R), int(cx + R), int(cy + R)), a)
