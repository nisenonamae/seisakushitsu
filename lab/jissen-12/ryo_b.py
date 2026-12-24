# ログ B（4-13〜）の場面の共通の道具：1枚の絵の中のカメラ・雲の中を抜けるつなぎ・歩くコウノトリ・輪をかくコウノトリ・小さな差し込み地図・時刻の色
from dougu import *
import tsunagi as TS, aruki as AK
def art(fn): return cv2.imread(AI + fn)
def cam(a, cx, cy, z, sh=0.0):
    """絵 a（横いっぱい＝1920 の座標）の中のカメラ。まん中 cx,cy・寄り z。返す物：画面と、絵の座標 → 画面の座標"""
    ps = W / a.shape[1]; ah = a.shape[0] * ps; z = max(z, H / ah, 1.0); cx = min(max(cx, W / 2 / z), W - W / 2 / z); cy = min(max(cy, H / 2 / z), ah - H / 2 / z); k = ps * z
    return cv2.warpAffine(a, np.float32([[k, 0, W / 2 - cx * z], [0, k, H / 2 - cy * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), (lambda x, y: ((x - cx) * z + W / 2, (y - cy) * z + H / 2)), z
def lerp(a, b, u): return a + (b - a) * u
def iro(im, mul, add=(0, 0, 0)):                                       # 時刻の色（BGR の倍率と足し）。表引きで速い
    if all(abs(m - 1) < 0.004 for m in mul) and not any(add): return im
    x = np.arange(256, dtype=np.float32); lut = np.stack([np.clip(x * m + a, 0, 255) for m, a in zip(mul, add)], 1).astype(np.uint8)[:, None, :].transpose(1, 0, 2); return cv2.LUT(im, lut)
def iro_mix(m0, m1, u): return tuple(lerp(a, b, u) for a, b in zip(m0, m1))
# ---- 雲の中を抜ける：カメラが雲に入り、出ると先の景色（u 0→1。まん中で画面が全部雲）。上がるときは雲が下へ流れる ----
def _kumo_ita(seed=1):
    hh = int(H * 3.2); h2, w2 = hh // 2, W // 2; a = np.zeros((h2, w2), np.uint8); s = np.zeros((h2, w2), np.uint8); r = np.random.RandomState(seed)
    cv2.rectangle(a, (0, int(h2 * .24)), (w2, int(h2 * .76)), 255, -1)
    for y0, sg in ((.24, -1), (.76, 1)):
        for i in range(26): x = r.uniform(0, w2); rr = r.uniform(50, 150); cv2.circle(a, (int(x), int(h2 * y0 + sg * r.uniform(-60, 40))), int(rr), 255, -1, cv2.LINE_AA)
    for i in range(60): x, y, rr = r.uniform(0, w2), r.uniform(h2 * .1, h2 * .95), r.uniform(60, 170); cv2.ellipse(s, (int(x), int(y)), (int(rr * 1.6), int(rr * .5)), 0, 0, 360, int(r.uniform(60, 200)), -1, cv2.LINE_AA)
    return cv2.GaussianBlur(a, (0, 0), 7), cv2.GaussianBlur(s, (0, 0), 14)
_KA = {}
def kumo_nuke(im, u, col=(252, 250, 246), kage=(238, 226, 214), ue=True, seed=1):
    if u <= 0 or u >= 1: return im
    if seed not in _KA: _KA[seed] = _kumo_ita(seed)
    a, s = _KA[seed]; hh = a.shape[0] * 2; y0 = lerp(-hh, H, u) if ue else lerp(H, -hh, u); M_ = np.float32([[2, 0, 0], [0, 2, y0]])
    al = cv2.warpAffine(a, M_, (W, H), flags=cv2.INTER_LINEAR); sl = cv2.warpAffine(s, M_, (W, H), flags=cv2.INTER_LINEAR); lay = np.empty_like(im); k = (sl.astype(np.float32) / 255)[..., None]
    lay[:] = (np.array(col, np.float32) * (1 - k) + np.array(kage, np.float32) * k).astype(np.uint8); w = (al.astype(np.float32) / 255)[..., None]; return (im * (1 - w) + lay * w).astype(np.uint8)
def nuke_u(t, tc, d=0.55): return seg(t, tc - d, tc + d)               # tc＝画面が全部雲になる時刻
# ---- 雲のかたまり（平ら・下だけ影） ----
def kumo(im, x, y, s, col=(250, 246, 240), kg=(236, 220, 206)):
    for c, dy, q in ((kg, 7, 1.0), (col, 0, 1.0)):
        for dx, dyy, r in ((0, 0, 42), (58, -18, 56), (126, -8, 46), (182, 8, 30), (-52, 8, 28)): cv2.circle(im, (int(x + dx * s), int(y + (dyy + dy) * s)), max(int(r * s * q), 1), c, -1, cv2.LINE_AA)
        cv2.ellipse(im, (int(x + 64 * s), int(y + (22 + dy) * s)), (max(int(152 * s), 1), max(int(22 * s), 1)), 0, 0, 360, c, -1, cv2.LINE_AA)
# ---- 部品のふち：マゼンタを抜いたあとのにじみ（緑・桃色）を、内側の色で埋める ----
def fuchi(sp):
    o, a = sp[0], sp[1].astype(np.float32); core = (cv2.erode((a > 0.97).astype(np.uint8), np.ones((3, 3), np.uint8)) == 0).astype(np.uint8)
    if core.all(): return o, a
    _, lab = cv2.distanceTransformWithLabels(core, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.where(core == 0); tab = np.zeros((lab.max() + 1, 3), np.uint8); tab[lab[ys, xs]] = o[ys, xs]
    d = cv2.distanceTransform(core, cv2.DIST_L2, 5); out = np.where(((core > 0) & (d < 4.5))[..., None], tab[lab], o); return out.astype(np.uint8), np.clip((a - 0.12) / 0.88, 0, 1)
def bu(fn, minA=6000): return [fuchi(s) for s in dan(fn, minA)]
def tori(fn, minA=6000): t_ = Tori(fn, minA); t_.sp = [fuchi(s) for s in t_.sp]; return t_
# ---- コウノトリ ----
KOU = tori('sj25_kou.png')
KWALK = AK.Aruki(KOU.sp[0], (148.0, 382.0), (142.0, 156.0), 236.0, 378.0, 246, 66.0, 80.0, 108.0, D=0.62, age=0.22, yubi=20, futo=6.5)
_a = KOU.sp[0][1].copy(); _a[244:, :212] = 0; KWALK.kara = (KOU.sp[0][0], _a)    # 足だけ消す（羽の先は残す）
WA = [None] * 8; _w = bu('sj25_kou_wa.png'); WA_AN = []
for _i, _s in enumerate(_w): ys, xs = np.where(_s[1] > 0.5); WA[_i] = _s; WA_AN.append((float(xs.mean()), float(ys.mean())))
WN = 330.0                                                              # 輪の絵の体の長さ（真横）
def wa(im, x, y, sc, muki_deg, rot=0.0, usui=0.0, tint=(235, 214, 190), mul=None):
    """すべって飛ぶコウノトリ。muki_deg：0＝左・90＝こちらへ・180＝右・270＝奥へ。8つの向きの間は、体を少し傾けて・幅をせばめてつなぐ"""
    m = (muki_deg % 360) / 45.0; k = int(round(m)) % 8; d = m - round(m); sp = WA[k]
    if mul is not None: sp = (iro(sp[0], mul), sp[1])
    put(im, sp, x, y, sc, anchor=WA_AN[k], sx=math.cos(d * 0.6), rot=rot - 10 * d * (1 if k in (1, 2, 3) else -1), **({'tint': (tint, usui)} if usui > 0 else {}))
def aruku(im, x, y, sc, dist, tatsu=0.0, gyaku=False, rot=0.0, iro_=None, kara=None): KWALK.draw(im, x, y, sc, dist / (KWALK.C * sc), tatsu, gyaku, iro=iro_, kara=kara, rot=rot)
def mini(im, C_, c, z, fn, a, box=(1320, 70, 530, 330)):               # 差し込み地図：その場でぽんと出る。a 0→1
    if a <= 0: return im
    m, P = C_.view(*C_.XY(*c), z); fn(m, P); x0, y0, w, h = box; sm = cv2.resize(m[:, int(W / 2 - H * w / h / 2):int(W / 2 + H * w / h / 2)] if w / h < W / H else m, (w, h), interpolation=cv2.INTER_AREA)
    lay = im.copy(); cv2.rectangle(lay, (x0 - 8, y0 - 8), (x0 + w + 8, y0 + h + 8), (250, 246, 240), -1, cv2.LINE_AA); lay[y0:y0 + h, x0:x0 + w] = sm; return TS.pon(im, lay, (x0 - 8, y0 - 8, x0 + w + 8, y0 + h + 8), a)
def pop(t, a, b, d=0.28): return smooth(seg(t, a, a + d)) * (1 - smooth(seg(t, b - d, b)))
# ---- つなぎ：透かして重ねない（鳥が二重に見えるため）----
def miageru(a, k, top, over=1.06):
    """カメラが鳥を追って見上げる：地面の絵 a が下へ出ていき、空の続きが上から見えてくる。空は a のいちばん上の色から top へ続く。k 0→1"""
    d = int(H * over * smooth(k) if k < 1 else H * over)
    if d <= 0: return a
    c0 = a[0].astype(np.float32).mean(0); g = np.linspace(1, 0, H * 2, dtype=np.float32)[:, None]; col = np.array(top, np.float32) * g + c0 * (1 - g)       # 2画面ぶんの空
    y = H * 2 - d; sky = np.vstack([col[max(y, 0):], np.repeat(c0[None], H, 0)])[:H]; out = np.repeat(np.clip(sky, 0, 255).astype(np.uint8)[:, None, :], W, axis=1)
    if d < H: out[d:] = a[:H - d]
    return out
def sorakesu(a, tol=3):                                # 絵の「空」の面（上のふちからつながった、似た色の所）を見つける → 地面だけの面（0〜1）
    f = a.copy(); m = np.zeros((a.shape[0] + 2, a.shape[1] + 2), np.uint8)
    for x in range(4, a.shape[1], 60):
        if m[3, x + 1] == 0: cv2.floodFill(f, m, (x, 2), 0, (tol,) * 3, (tol,) * 3, cv2.FLOODFILL_MASK_ONLY | (255 << 8) | 4)
    g = (m[1:-1, 1:-1] == 0).astype(np.uint8) * 255; g = cv2.morphologyEx(g, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); return cv2.GaussianBlur(g, (0, 0), 0.8)
def noboru(back, front, fmask, k, dy=760):
    """カメラが地面へ降りる：手前の丘（front の空でない所）が下からせり上がって、奥の景色 back をかくす。空の色は front へ寄せる。k 0→1"""
    e = 1 - (1 - min(max(k, 0), 1)) ** 2.4; d = int(dy * (1 - e)); w = np.zeros((H, W), np.float32); fr = np.zeros_like(front); n = H - d; fr[d:] = front[:n]; w[d:] = fmask[:n].astype(np.float32) / 255
    s = smooth(seg(k, 0.25, 1.0)); 
    if s > 0:
        ys = np.where(fmask[:, 40] > 30)[0]; n0 = max(int(ys[0]) - 4 if len(ys) else H - 1, 1); c = front[:, 40:41].copy(); c[n0:] = c[n0 - 1]; bk = cv2.addWeighted(back, 1 - s, np.repeat(c, W, 1), s, 0)      # 空だけを、着く先の空の色へ
    else: bk = back
    return (bk * (1 - w[..., None]) + fr * w[..., None]).astype(np.uint8)

def miki_nuke(im, u, col=(38, 28, 40), hi=(66, 46, 62), hidari=False, haba=2500):
    """すぐ近くの太い幹の前を通りすぎる（u 0→1。まん中で画面が全部かくれる）。カメラが左へ進むと、幹は左から右へ流れる"""
    if u <= 0 or u >= 1: return im
    x0 = lerp(-haba - 260, W + 60, u); x0 = W - x0 - haba if hidari else x0; ys = np.arange(-20, H + 40, 40); w1 = 46 * np.sin(ys * 0.006 + 1) + 20 * np.sin(ys * 0.017); w2 = 52 * np.sin(ys * 0.005 + 3) + 18 * np.sin(ys * 0.021)
    P = np.vstack([np.stack([x0 + w1, ys], 1), np.stack([x0 + haba + w2, ys], 1)[::-1]]).astype(np.int32); cv2.fillPoly(im, [P], col, cv2.LINE_AA)
    for a in (0.03, 0.22, 0.41, 0.63, 0.84): cx = x0 + haba * a; q = np.vstack([np.stack([cx + w1 * 1.4, ys], 1), np.stack([cx + 90 + 60 * a + w2, ys], 1)[::-1]]).astype(np.int32); cv2.fillPoly(im, [q], hi if a in (0.03, 0.41) else tuple(int(v * 0.8) for v in col), cv2.LINE_AA)
    return im

def mini2(im, C_, c, hdeg, fn, a, box):                                 # 差し込み地図：まん中 c（経度,緯度）・縦に入る緯度の幅 hdeg で、好きな範囲を出す
    if a <= 0: return im
    x0, y0, w, h = box; k = h / (hdeg * C_.PD); cx, cy = C_.XY(*c); A = np.float32([[k, 0, w / 2 - cx * k], [0, k, h / 2 - cy * k]]); hh, ww = C_.art.shape[:2]
    bx0, by0, bx1, by1 = [int(v) for v in (max(cx - w / 2 / k, 0), max(cy - h / 2 / k, 0), min(cx + w / 2 / k, ww), min(cy + h / 2 / k, hh))]
    q = cv2.resize(C_.art[by0:by1, bx0:bx1], (w, h), interpolation=cv2.INTER_AREA); fx, fy = w / (bx1 - bx0), h / (by1 - by0); fn(q, lambda p: (int((p[0] - bx0) * fx), int((p[1] - by0) * fy)))
    lay = im.copy(); cv2.rectangle(lay, (x0 - 8, y0 - 8), (x0 + w + 8, y0 + h + 8), (250, 246, 240), -1, cv2.LINE_AA); lay[y0:y0 + h, x0:x0 + w] = q; return TS.pon(im, lay, (x0 - 8, y0 - 8, x0 + w + 8, y0 + h + 8), a)
