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
    """直すのは、本当に透けている所（地）のそばだけ。内がわ（目など、色のせいで少し透けた所）は元の色のまま、透けをなくす"""
    o, a = sp[0], sp[1].astype(np.float32); soto = (cv2.copyMakeBorder(a, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0) < 0.25).astype(np.uint8); soto = cv2.morphologyEx(soto, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)); dd = cv2.distanceTransform(1 - soto, cv2.DIST_L2, 5)[1:-1, 1:-1]; uchi = dd > 4.0
    a = np.where(uchi, 1.0, a).astype(np.float32); core = (cv2.erode(((a > 0.97) & (dd > 2.5)).astype(np.uint8), np.ones((2, 2), np.uint8)) == 0).astype(np.uint8)
    if core.all(): return o, a
    _, lab = cv2.distanceTransformWithLabels(core, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.where(core == 0); tab = np.zeros((lab.max() + 1, 3), np.uint8); tab[lab[ys, xs]] = o[ys, xs]
    d = cv2.distanceTransform(core, cv2.DIST_L2, 5); out = np.where(((core > 0) & (d < 5) & (dd < 3.2))[..., None], tab[lab], o); return out.astype(np.uint8), np.clip((a - 0.12) / 0.88, 0, 1)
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
def noboru_d(k, dy=760): return int(dy * (1 - min(max(k, 0), 1)) ** 2.4)      # せり上がる絵が、いま何ドット下にいるか
def noboru(back, front, fmask, k, dy=760, agaru=0, x0=40, chuo=False):      # chuo＝空の色を、横1列のまん中の値で取る（雲の色を拾わない）
    """カメラが地面へ降りる：手前の丘（front の空でない所）が下からせり上がって、奥の景色 back をかくす。空の色は front へ寄せる。k 0→1"""
    e = 1 - (1 - min(max(k, 0), 1)) ** 2.4; d = int(dy * (1 - e)); w = np.zeros((H, W), np.float32); fr = np.zeros_like(front); n = H - d; fr[d:] = front[:n]; w[d:] = fmask[:n].astype(np.float32) / 255
    s = smooth(seg(k, 0.55 if agaru else 0.25, 1.0)); n1 = min(int(agaru * e), H)      # agaru＝奥の景色（空の雲）も一緒に上へ流れて出ていく。x0＝着く先の空の色を取る縦の列
    if n1 > 0: back = np.vstack([back[n1:], np.repeat(np.repeat(np.median(back[-1:], 1, keepdims=True).astype(np.uint8), W, 1), n1, 0)])
    if s > 0:
        ys = np.where(fmask[:, x0] > 30)[0]; n0 = max(int(ys[0]) - 4 if len(ys) else H - 1, 1); c = front[:, x0:x0 + 1].copy() if not chuo else np.median(front[:, ::8], 1, keepdims=True).astype(np.uint8); c[n0:] = c[n0 - 1]; bk = cv2.addWeighted(back, 1 - s, np.repeat(c, W, 1), s, 0)      # 空だけを、着く先の空の色へ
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
# ---- 12コマの動きの絵（3段×4つ・12月24日のメモへの直し：前は羽ばたきが4コマで、カクッと切りかわっていた）----
def bu12(fn, rows=3, n=12, minA=3000):
    """マゼンタの地の3段×4つを、左上から順に切り出す（段は、かたまりのまん中の高さで分ける）"""
    t_ = cv2.imread(AI + fn).astype(np.float32); al = np.clip(1 - (np.minimum(t_[..., 0], t_[..., 2]) - t_[..., 1]) / 110.0, 0, 1); m = (al > 0.5).astype(np.uint8); hh = t_.shape[0]
    k, l, st, c = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((9, 9), np.uint8))); ids = [i for i in range(1, k) if st[i][4] > minA]; ids = sorted(ids, key=lambda i: -st[i][4])[:n]
    ys = sorted(ids, key=lambda i: c[i][1]); per = n // rows; order = [i for r in range(rows) for i in sorted(ys[r * per:(r + 1) * per], key=lambda i: c[i][0])]
    col = np.clip((t_ - (1 - al[..., None]) * np.array((255, 0, 255), np.float32)) / np.maximum(al[..., None], 0.3), 0, 255).astype(np.uint8); out = []
    bu12.box = [tuple(int(v) for v in st[i][:4]) for i in order]
    for i in order: x, y, w, h = [int(v) for v in st[i][:4]]; a = al * (l == i); out.append(fuchi((col[y:y + h, x:x + w].copy(), cv2.GaussianBlur(a[y:y + h, x:x + w], (0, 0), 0.7))))
    return out
class Hane:
    """羽ばたき12コマ（くちばしの先・鼻先をそろえて置く）。utsu＝打つ区間と、広げてすべる区間をまぜる（鳥ごとに ph と速さを変えて、そろわないようにする）"""
    def __init__(s, sp, anc=None, suberu=3): s.sp = sp; s.an = anc or [TR.hashi(x) for x in sp]; s.suberu = suberu; s.n = len(sp)
    def k(s, t, hz, ph=0.0, utsu=None):
        if utsu is None: return int(((t * hz + ph) % 1.0) * s.n)
        nb, nd = utsu; T = (nb + nd) / hz; c = (t + ph * T * 7.3) % T; b = c * hz                       # nb 回打って、nd 回ぶんすべる
        if b < nb: return (s.suberu + int(b * s.n)) % s.n
        return s.suberu
    def draw(s, im, x, y, sc, t, hz=2.4, ph=0.0, rot=0.0, muki=1, utsu=None, mul=None, usui=0.0, k=None):
        k = s.k(t, hz, ph, utsu) if k is None else k; sp, an = s.sp[k], s.an[k]; q = 2 * math.pi * (k / s.n)
        if mul: sp = (iro(sp[0], mul), sp[1])
        if muki < 0: sp = flip(sp); an = (sp[0].shape[1] - an[0], an[1]); rot = -rot
        put(im, sp, x, y - 7 * sc * math.sin(q), sc, anchor=an, rot=rot, **({'tint': ((235, 214, 190), usui)} if usui > 0 else {}))
def nagashi(sp, an, im, x, y, sc, u, jun, muki=1, rot=0.0, mul=None):   # 順番のある動き（飛び立ち・着地）：jun＝[(コマ, そのコマが終わる u)]
    k = next((a for a, b in jun if u < b), jun[-1][0]); s, a = sp[k], an[k]
    if mul: s = (iro(s[0], mul), s[1])
    if muki < 0: s = flip(s); a = (s[0].shape[1] - a[0], a[1]); rot = -rot
    put(im, s, x, y, sc, anchor=a, rot=rot); return k
# ---- コウノトリの新しい動き（12月24日のメモ）：羽ばたき12・助走して飛び立つ12・巣に降りる12・巣の上のしぐさ8。大きさは「立った背の高さ」を KOU（391px）にそろえる ----
HK = Hane(bu12('sj25_kou_hane12.png'), suberu=4); FT, FC, FS = 1.45, 1.18, 1.0        # 絵の束ごとの倍率（飛び立ち・着地・しぐさ）。飛ぶ絵は飛び立ちに合わせて 1.45 × s
TOB, CHK, SUW = bu12('sj25_kou_tobidachi12.png'), bu12('sj27_kou_chaku12.png'), bu12('sj27_kou_su8.png', 2, 8)
KOSHI = [126, 190, 210, 198, 207, 204, 212, 209, 215, 214, 218, 212]; _h = [TR.hashi(x) for x in TOB]; TJUN = [(1, .20), (2, .31), (3, .42), (4, .53), (5, .64), (6, .75), (7, .87), (8, .99), (9, 1.10), (10, 1.18), (11, 1.26)]; T_HANARE = .64
def _hashiri(u): v = max(u - .16, 0.0); return 150 * v + 620 * v * v         # 助走と飛び立ちで進む長さ（立った背の高さ 391px＝約1m のときの px。だんだん速く）
def tobidachi(im, x, y, s, u, muki=1, mul=None, noboru_=1.0):
    """x,y＝立っている足もと。u＝かがみ始めてからの秒。1.26秒で普通の飛ぶ姿になる。返す物：くちばしの先（ここから HK につなぐ）"""
    f = FT * s; g = -1 if muki < 0 else 1; hx = x - g * _hashiri(u) * s; k = next((a for a, b in TJUN if u < b), 11) if u > 0 else 0; sp, (bx, by) = TOB[k], _h[k]; hh = sp[0].shape[0]
    if k <= 5: an = (bx - 5 + KOSHI[k], hh - 2.0); yy = y; X, Y = hx, yy; tip = (hx - g * KOSHI[k] * f, y - (hh - by) * f)
    else: w = u - T_HANARE; tip = (hx - g * 212 * f, y - 133 * f - noboru_ * (150 * w + 260 * w * w) * s); an = (bx, by); X, Y = tip
    if mul: sp = (iro(sp[0], mul), sp[1])
    if muki < 0: sp = flip(sp); an = (sp[0].shape[1] - an[0], an[1])
    put(im, sp, X, Y, f, anchor=an); return tip
_c = [TR.ashi(x) for x in CHK]; _ch = [TR.hashi(x) for x in CHK]; CJUN = [(0, .22), (1, .36), (2, .50), (3, .64), (4, .78), (5, .90), (6, 1.0), (7, 1.16), (8, 1.28), (9, 1.42), (10, 1.58), (11, 9e9)]
def chakuchi(im, x, y, s, u, p0, muki=1, mul=None):
    """x,y＝降りる所（足もと）。p0＝u=0 のときのくちばしの先。1.0秒で足が着く → ひざで受けて、翼をたたむ"""
    f = FC * s; g = -1 if muki < 0 else 1; k = next(a for a, b in CJUN if u < b); sp = CHK[k]; hh = sp[0].shape[0]
    if k >= 6: an = (_c[k][0], hh - 3.0); X, Y = x, y
    else:
        e = 1 - (1 - min(u, 1.0)) ** 2.1; ax, ay = _c[6][0] - _ch[6][0], CHK[6][0].shape[0] - 3 - _ch[6][1]; q = (x - g * ax * f, y - ay * f); X, Y = lerp(p0[0], q[0], e), lerp(p0[1], q[1], e ** 1.25) + 26 * s * math.sin(math.pi * e); an = _ch[k]       # 少し下をくぐって、すくい上げるように着く
    if mul: sp = (iro(sp[0], mul), sp[1])
    if muki < 0: sp = flip(sp); an = (sp[0].shape[1] - an[0], an[1])
    put(im, sp, X, Y, f, anchor=an)
_s8 = [TR.ashi(x) for x in SUW]; _s8[1] = (_s8[1][0], _s8[1][1]); SUX = [198, 215, 128, 192, 178, 158, 118, 126]       # しぐさの絵の、足（すわる姿は体）のまん中の x
def shigusa8(im, x, y, s, k, muki=1, mul=None, sy=1.0, rot=0.0, sx=1.0):
    sp = SUW[k]; an = (float(SUX[k] if k not in (0,) else _s8[0][0]), sp[0].shape[0] - (10.0 if k not in (4, 5) else 4.0))
    if mul: sp = (iro(sp[0], mul), sp[1])
    if muki < 0: sp = flip(sp); an = (sp[0].shape[1] - an[0], an[1]); rot = -rot
    put(im, sp, x, y, s * FS, anchor=an, sx=sx, sy=sy, rot=rot)
SU = bu('sj27_su.png', 20000)[0]                                       # 巣：実物は、枝を積み重ねた厚い円柱の台（直径 0.8〜1.5m・厚さ 1〜2m）。上はほぼ平ら
def soroe(nx, ny, cw=418.0, ch=313.5, cols=4):                          # 「頭と胴はどのコマも同じ位置」の絵：マスの中の1点（nx,ny）をどのコマでも基準にする（bu12 のすぐあとに呼ぶ）
    return [((i % cols) * cw + nx - b[0], (i // cols) * ch + ny - b[1]) for i, b in enumerate(bu12.box)]
# ---- 屋根の巣を、実物の形（厚い円柱の台）に替えた絵 ----
NEST = (648.0, 618.0)                                                   # 立つ所（絵の座標・横1920）
def yane_e():
    a = art('sj27_yane.png'); k = a.shape[1] / 1920.0; a = cv2.resize(a, (1920, int(round(a.shape[0] / k))), interpolation=cv2.INTER_CUBIC); cv2.fillPoly(a, [np.array([(478, 778), (822, 778), (808, 796), (492, 796)], np.int32)], (52, 74, 104), cv2.LINE_AA); cv2.rectangle(a, (478, 768), (822, 780), (74, 104, 142), -1, cv2.LINE_AA)
    m = np.zeros(a.shape[:2], np.float32); lay = np.zeros_like(a); put(lay, SU, 650, 792, 0.335, anchor=(SU[0].shape[1] / 2.0, SU[0].shape[0])); w = np.zeros_like(a); put(w, (np.full_like(SU[0], 255), SU[1]), 650, 792, 0.335, anchor=(SU[0].shape[1] / 2.0, SU[0].shape[0])); put(a, SU, 650, 792, 0.335, anchor=(SU[0].shape[1] / 2.0, SU[0].shape[0]))
    xs = np.arange(1920); fy = 616 + 17 * np.sqrt(np.clip(1 - ((xs - 650) / 236.0) ** 2, 0, 1)); w[np.arange(a.shape[0])[:, None] < fy[None, :]] = 0; return a, w      # w＝手前のふちから下（ひなの体をかくす）
# ---- 白もや（雲の中を抜ける kumo_nuke）は使わない（作り手・12月24日「白もや禁止！！！」）。代わりのつなぎ ----
def miorosu(tex, cx, cy, z, pitch, sora, moya=(232, 214, 196)):
    """真上から見た絵 tex を地面に敷いて、カメラの向き pitch（度。-32＝空だけ・0＝水平・90＝真下）で見る。90 のとき cam(tex, cx, cy, z) と同じ。sora＝空の色（画面の縦に並んだ色か、1色）"""
    p = math.radians(min(pitch, 89.99)); F = 1150.0; h = F / z; ps = tex.shape[1] / 1920.0; c, s = math.cos(p), math.sin(p)
    w = np.array([0, c / h, (F * s - H / 2 * c) / h]); X = cx * w + np.array([1, 0, -W / 2.0]); Y = -cy * w + np.array([0, -s, F * c + H / 2 * s]); G = np.array([X * ps, -Y * ps, w])
    im = np.empty((H, W, 3), np.uint8); im[:] = sora if np.ndim(sora) == 1 else np.asarray(sora)[:, None, :]; hz = H / 2 - F * s / max(c, 1e-6)
    if hz >= H: return im
    y0 = max(int(hz) + 2, 0); g = cv2.warpPerspective(tex, G, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT); im[y0:] = g[y0:]
    if hz > -900:                                                       # 遠くほど空の色にかすむ
        ys = np.arange(H, dtype=np.float32); d = np.clip((ys - hz) / 520.0, 0, 1); a = ((1 - d) ** 3 * min(1, (hz + 900) / 500.0))[:, None, None]; a[:y0] = 0; b = np.array(moya, np.float32); im = (im * (1 - a) + b * a).astype(np.uint8)
        q = np.clip(1 - (hz - ys) / 260.0, 0, 1) ** 2 * (ys < y0) * 0.9; im = (im * (1 - q[:, None, None]) + b * q[:, None, None]).astype(np.uint8)
    return im
def kaku(k): return lerp(-32.0, 90.0, smooth(min(max(k, 0), 1)))        # 空だけ → 真下
def kakumaze(a, b, u): d = (b - a + 180) % 360 - 180; return a + d * u
def masu(fn, rows, cols):                                               # マス目のまま切り出す（どのコマもマスの中の位置で合わせられる）
    t_ = cv2.imread(AI + fn).astype(np.float32); al = np.clip(1 - (np.minimum(t_[..., 0], t_[..., 2]) - t_[..., 1]) / 110.0, 0, 1); col = np.clip((t_ - (1 - al[..., None]) * np.array((255, 0, 255), np.float32)) / np.maximum(al[..., None], 0.3), 0, 255).astype(np.uint8); hh, ww = al.shape; out = []
    for i in range(rows * cols):
        r, c = divmod(i, cols); y0, y1, x0, x1 = [int(round(v)) for v in (r * hh / rows, (r + 1) * hh / rows, c * ww / cols, (c + 1) * ww / cols)]; a = al[y0:y1, x0:x1].copy(); a[:2] = 0; a[-2:] = 0; a[:, :2] = 0; a[:, -2:] = 0
        out.append(fuchi((col[y0:y1, x0:x1].copy(), cv2.GaussianBlur(a, (0, 0), 0.7))))
    return out
def noboru_sora(back, front, k, dy=H, boke=520):
    """空（夜空など）の下から、次の景色が空ごと上がってくる。空の境目は、上の空の色から下の空の色へなだらかに続く（もやは使わない）"""
    d = int(dy * (1 - min(max(k, 0), 1)) ** 2.2)
    if d <= 0: return front
    r = max(boke * (d / dy) ** 0.5, 1.0); q = smooth(seg(k, 0.0, 0.5)); back = back if q <= 0 else cv2.addWeighted(back, 1 - q, np.repeat(np.repeat(front[:1, :1], H, 0), W, 1), q, 0)      # 上の空も、先に次の空の色へ明るんでいく（境目の線を出さない）
    f = np.vstack([np.repeat(front[:1], min(d, H), 0), front[:max(H - d, 0)]])[:H]; a = np.clip((np.arange(H) - d + r * 0.35) / r, 0, 1); a = (smooth(a) if False else a * a * (3 - 2 * a))[:, None, None].astype(np.float32)
    return (back * (1 - a) + f * a).astype(np.uint8)
