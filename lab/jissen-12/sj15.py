# sj15「干潟へ・バトンを受け取る鳥」（4-3。駅1：オオソリハシシギの頭）
# 言葉と画面
#   そこから海のほうへ目をやると        → 4-2 の湿地のオオジシギ。頭を右（海のほう）へ向ける → 画面がそちらへ流れて
#   潮の引いた干潟にくちばしの長い鳥が群れています → 朝の干潟。オオソリハシシギの群れ（歩く・泥をつつく・立つ。奥ほど小さい）
#   バトンを受け取るのはオオソリハシシギです → 手前の1羽に寄る（切り替え）。歩いて、つついて、顔を上げる
#   南半球に秋が近づく3月、この鳥は北へ向かいます → 群れがいっせいに飛び立つ。手前の1羽も
# 要確認：オオソリハシシギの絵は繁殖羽（赤茶）。3月のオーストラリアでは赤茶に変わりはじめるころ
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sj13 as D, sj14 as E, tsunagi as TS, aruki as AK
from kumi import encode, put
from zenza3 import seg, smooth
W, H, FPS = 1920, 1080, 30
N = json.load(open('/tmp/narr_vv/sj15_yukkuri.json'))['all']; LEAD = 0.3
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.45
SP = D._mag(D.AI + 'sj15_sori.png'); SP.sort(key=lambda s: 0)                            # _mag は左から並べるだけなので、下で段を分ける
def _dan(path):
    t_ = cv2.imread(path).astype(np.float32); al = np.clip(1 - (np.minimum(t_[..., 0], t_[..., 2]) - t_[..., 1]) / 110.0, 0, 1); m = (al > 0.5).astype(np.uint8)
    n, l, st, c = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((15, 15), np.uint8))); hh = t_.shape[0]
    bx = sorted([tuple(int(v) for v in st[i][:4]) for i in range(1, n) if st[i][4] > 6000], key=lambda r: (r[1] + r[3] / 2 > hh / 2, r[0]))
    col = np.clip((t_ - (1 - al[..., None]) * np.array((255, 0, 255), np.float32)) / np.maximum(al[..., None], 0.3), 0, 255).astype(np.uint8)
    return [(col[y:y + h, x:x + w].copy(), cv2.GaussianBlur(al[y:y + h, x:x + w], (0, 0), 0.7)) for x, y, w, h in bx]
SP = _dan(D.AI + 'sj15_sori.png'); assert len(SP) == 8, len(SP)
TATSU, ARUKU, TSUTSUKU, TOBU = SP[0], SP[1:3], SP[3], SP[4:8]; FT = [D.TR.ashi(x) for x in SP[:4]]; HB = [D.TR.hashi(x) for x in TOBU]; HORD = [0, 1, 2, 3, 2, 1]
# ================= 12月22日（夜・その3）：作り直し =================
# 作り手「場面と場面がつながってねぇな。この間を全く自然につくることはできないんかな」「この鳥歩き方が不自然。それと後ろの方見にくい」
#   ・湿地と干潟を、1枚の続いた海辺の絵（E.PANO）にした。4-2 でオオジシギが降りた泥の岸から、同じ絵の中をカメラが左へ動き、引いていくと、干潟と群れが見えてくる（絵を替えない・重ねない）
#   ・主役への寄りも切り替えにしない：同じ絵の中でカメラが寄り、飛び立つ前に引く
#   ・歩く鳥は足を計算で描く（aruki.Aruki。地面の足はすべらない）／寄ったときは、奥の鳥のもやを弱めて見えるようにする
# 座標は「海辺の絵の全体を画面いっぱいにしたとき」の px（E.umibe と同じ）
T_PAN, T_YORI, T_TATSU = 0.55, M['オオソリハシシギ'] - 0.35, M['3月'] + 0.25; PAN = 2.3
WALK = AK.Aruki(TATSU, FT[0], (235.0, 202.0), 184.0, 300.0, 193, 46.0, 74.0, 84.0, age=0.16, yubi=24, futo=6.5)
_r = np.random.RandomState(8); MURE = []
for y0, y1, n in ((500, 560, 26), (565, 700, 12), (730, 1000, 6)):
    for _ in range(n): MURE.append((_r.uniform(40, 840), _r.uniform(y0, y1), _r.uniform(0, 6.28), _r.choice([0, 0, 1, 2]), _r.uniform(0, 0.9), _r.rand() < 0.45))
MURE.sort(key=lambda b: b[1]); HERO = (700.0, 905.0); MOYA = np.array((226, 206, 196), np.float32); Y0F, Y1F = 500.0, 1010.0
def fuka(y): return min(max((y - Y0F) / (Y1F - Y0F), 0.0), 1.0)                          # 0＝いちばん奥 〜 1＝手前
def okisa(y): return 0.07 + 0.5 * fuka(y) ** 1.3
_OKU = {}
def oku(sp, d, key, yori=0.0):
    q = int(d * 4); yq = int(yori * 2); k = (key, q, yq)
    if k not in _OKU:
        dd = q / 4.0 * (1 - 0.5 * yq / 2.0)                                              # 寄っているときは、もやを半分に（奥が見えるように）
        o = np.clip(sp[0].astype(np.float32) * (1 - 0.55 * dd) + MOYA * 0.55 * dd, 0, 255).astype(np.uint8)
        if dd > 0.5 and yq == 0: o = cv2.GaussianBlur(o, (0, 0), 0.8 + 1.2 * dd)
        _OKU[k] = (o, sp[1])
    return _OKU[k]
def tori(im, x, y, sc, t, ph, kind, tk, d=0.0, gyaku=False, utsuri=True, yori=0.0, shu=False):
    """x,y,sc は画面の上の位置と大きさ。kind 0＝歩いてはつつく・1＝立って見回す・2＝つつきつづける。tk＝飛び立つまでの秒（負なら地上）"""
    def oku_put(sp, key, xx, yy, an, **kw):
        s2 = oku(sp, d, key, yori); a2 = an
        if gyaku: s2 = (s2[0][:, ::-1], s2[1][:, ::-1]); a2 = (s2[0].shape[1] - an[0], an[1])
        put(im, s2, xx, yy, sc, anchor=a2, **kw)
    def kage(xx, yy, sp, an):                                                            # 足もとの影と、ぬれた泥に映る姿
        if not utsuri: return
        cv2.ellipse(im, (int(xx), int(yy + 2 * sc)), (int(60 * sc), max(int(7 * sc), 1)), 0, 0, 360, (112, 122, 152), -1, cv2.LINE_AA)
        s2 = oku(sp, d, 'u' + str(id(sp) % 997), yori); a2 = an
        if gyaku: s2 = (s2[0][:, ::-1], s2[1][:, ::-1]); a2 = (s2[0].shape[1] - an[0], an[1])
        put(im, (s2[0][::-1], s2[1][::-1] * 0.2), xx, yy + 2 * sc, sc, anchor=(a2[0], s2[0].shape[0] - a2[1]), sy=0.7)
    if tk >= 0:                                                                          # 飛び立ち：かがむ → 急な角度で速く打つ → 1秒ほどでゆるむ
        if tk < 0.12: kage(x, y, TATSU, FT[0]); oku_put(TATSU, 'ta', x, y + 6 * sc, FT[0], sy=0.9); return
        u = tk - 0.12; hz = 9.0 - 3.0 * smooth(min(u / 1.0, 1)); p = (u * hz + ph * 0.3) % 1.0; k = HORD[int(p * 6)]; ang = math.radians(40 - 28 * smooth(min(u / 1.1, 1)))
        dist = (6.0 * u + 9.0 * u * u) * 520 * sc; dx = dist * math.cos(ang) * (1 if gyaku else -1); dy = (6.0 * u * math.sin(math.radians(40)) + 4.0 * u * u * math.sin(math.radians(16))) * 520 * sc
        s2 = oku(TOBU[k], d, 'to%d' % k, yori); an = HB[k]
        if gyaku: s2 = (s2[0][:, ::-1], s2[1][:, ::-1]); an = (s2[0].shape[1] - an[0], an[1])
        put(im, s2, x + (-120 if not gyaku else 120) * sc + dx, y - 250 * sc - dy - 14 * sc * math.sin(2 * math.pi * p), sc, anchor=an, rot=(1 if not gyaku else -1) * math.degrees(ang) * 0.55); return
    c = (t * 0.5 + ph) % 3.4                                                             # 2.1秒 歩く（3回り） → 1.3秒 つつく、のくり返し
    if kind == 1: kage(x, y, TATSU, FT[0]); oku_put(TATSU, 'ta', x, y, FT[0], sy=1 + 0.006 * math.sin(t * 6 + ph)); return
    if kind == 2 or c > 2.1:
        xx = x + (-1 if not gyaku else 1) * (3.0 * WALK.C * sc if kind != 2 else 0); kage(xx, y, TSUTSUKU, FT[3]); oku_put(TSUTSUKU, 'ts', xx, y, FT[3], rot=2.5 * math.sin(t * 11 + ph)); return
    w = c / 2.1; ws = w - 0.1 * math.sin(2 * math.pi * w) / math.pi; xx = x + (-1 if not gyaku else 1) * 3.0 * WALK.C * sc * ws; kage(xx, y, TATSU, FT[0])
    WALK.draw(im, xx, y, sc, 3.0 * ws, tatsu=smooth(seg(w, 0.9, 1.0)), gyaku=gyaku, kara=(oku(TATSU, d, 'ta', yori)[0], WALK.kara[1]), iro=lambda c_: c_ * (1 - 0.55 * d * (1 - 0.5 * yori)) + MOYA * 0.55 * d * (1 - 0.5 * yori))
# ---- はじめの場面移動（作り手・12月25日「ここの場面移動が酷すぎる」）----
#   前の版：鳥が画面の外へ逃げ、カメラがあとから追った／1枚の絵を縮めながら横へずらすだけで、手前も奥も同じ速さ＝絵が縮んで見えた
#   直し：鳥は斜め奥（左の沖）へ飛んで小さくなる。カメラは飛び立ちと同時に動きだし、鳥をずっと画面の中に入れたまま追う。地面は手前の行ほど速く流れる
T_S0, T_TSUKU = 0.20, 3.05; HZW = 444.0; CAM1 = (947.0, 560.0, 1.22); ZURE = 160.0           # 飛び立ち・カメラが着く時・絵の中の水平線・着く所・手前の行がよけいに流れる量
def ou(t):
    """カメラの進みぐあい 0〜1：鳥と一緒にすっと動きだし、長くゆるめて止まる"""
    v = seg(t, T_S0 + 0.05, T_TSUKU); return v * v * (3 - 2 * v) * (1 - v) + (1 - (1 - v) ** 3) * v
CAM_Z = [(T_TSUKU, CAM1), (T_YORI, CAM1), (T_YORI + 0.9, (HERO[0] - 60, HERO[1] - 170, 1.9)), (T_TATSU - 1.1, (HERO[0] - 60, HERO[1] - 170, 1.9)), (T_TATSU - 0.2, (960.0, 540.0, 1.0)), (T_END + 1, (960.0, 540.0, 1.0))]
def cam(t):                                                                              # 止まる → ゆっくり動きだす → 着く前にゆるめる
    if t < T_TSUKU: a, b, k = E.WCAM, CAM1, ou(t)
    else: i = min(max(j for j, (tt, _) in enumerate(CAM_Z) if tt <= t), len(CAM_Z) - 2); (t0, a), (t1, b) = CAM_Z[i], CAM_Z[i + 1]; k = smooth(seg(t, t0, t1))
    return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, math.exp(math.log(a[2]) * (1 - k) + math.log(b[2]) * k)
def zure(t): return ZURE * ou(t) * (1 - smooth(seg(t, T_YORI, T_YORI + 0.9)))
def gyou(y): return np.clip((y - 600.0) / 380.0, 0, 1.4)                                   # 手前の行ほど大きい（草の生えている奥はまっすぐのまま）
def umibe2(cx, cy, z, s):
    """E.umibe と同じ絵。s だけ、手前の行のカメラがよけいに左へ進む"""
    if s < 0.5: return E.umibe(cx, cy, z)
    cx = min(max(cx, W / 2 / z), W - W / 2 / z); cy = min(max(cy, H / 2 / z), E.PANO.shape[0] * E.PS - H / 2 / z); Y = (np.arange(H, dtype=np.float32) - H / 2) / z + cy; X = (np.arange(W, dtype=np.float32) - W / 2) / z + cx
    mx = (X[None] - (s * gyou(Y))[:, None]) / E.PS; my = np.repeat((Y / E.PS)[:, None], W, 1)
    return cv2.remap(E.PANO, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), (lambda x, y: ((x - cx + s * float(gyou(y))) * z + W / 2, (y - cy) * z + H / 2))
import yori as YR, yoria as YA
YS = YR.Yori('oosori'); T_Y0, T_Y1 = T_YORI + 0.35, T_TATSU - 1.0                    # 近づいて見せる（12月24日・作り手の指示）：手前の1羽がくちばしを根元まで差し、ゴカイを引き出して飲む
def higata(t, c=None):
    cY = YA.chika(t, T_Y0, T_Y1, 0.7, 0.55) if c is None else 0.0; cx, cy, z = cam(t) if c is None else c
    if cY > 0: cx, cy, z = YA.yoseru((cx, cy, z), cY, (HERO[0] - 3.0 * WALK.C * 0.6 - 30, HERO[1] - 120), 3.6)
    im, P = umibe2(cx, cy, z, zure(t) if c is None else 0.0); yori = smooth(seg(z, 1.2, 1.8)); lv = np.array((0.95, 0.97, 1.0), np.float32)
    for j in range(7):                                                                   # 沖を低く飛んで移っていく小さな群れ
        fx, fy = P(820 - 70 * t - 30 * j - 10 * (j % 2), 452 - 6 * (j % 3) + 4 * math.sin(t * 2 + j)); k = HORD[int(((t * 6.5 + j * 0.23) % 1.0) * 6)]; s2 = oku(TOBU[k], 1.0, 'to%d' % k, yori)
        if -100 < fx < W + 100: put(im, s2, fx, fy, 0.07 * z, anchor=HB[k])
    for x, y, ph, kind, dl, gy in MURE:
        f = fuka(y); tk = t - T_TATSU - dl * 0.7 - 0.5 * (1 - f); X, Y = P(x, y); sc = okisa(y) * z
        if -300 < X < W + 300 and Y < H + 300: tori(im, X, Y, sc, t, ph, kind, tk, d=1 - f, gyaku=gy and tk < 0, yori=yori)
    X, Y = P(*HERO)
    if cY > 0.5: sy_ = 0.6 * z * TATSU[0].shape[1] / 700.0; YS.kaku(im, X - 3.0 * WALK.C * 0.6 * z + 40 * sy_, Y - 236 * sy_, sy_, (t - T_Y0 - 0.3) * 1.5, t, kurikaesu=False)      # 近くの絵（寄っている途中で入れかえる）
    else: tori(im, X, Y, 0.6 * z, t, 0.4, (2 if cY > 0 else 0) if t < T_TATSU - 0.6 else 1, t - T_TATSU - 1.0, yori=yori)   # 主役
    # 4-2 のオオジシギ：かがんで、すぐ斜め奥へ飛び出す。遠ざかるほど小さく、水平線に近づく（d＝何倍遠くなったか）
    x0, y0 = E.LANDW[0] - 150 / E.WCAM[2], E.LANDW[1]; s0 = E.SW / E.WCAM[2]; T0 = T_S0 - 0.08
    if t < T0: X, Y = P(x0, y0); put(im, E.TATSU[0], X, Y, s0 * z, anchor=E.TA_[0])
    elif t < T_S0: X, Y = P(x0, y0); put(im, E.TATSU[3], X, Y, s0 * z, anchor=E.TA_[3], sy=0.92)
    elif t < T_S0 + 4.2:
        u = t - T_S0; d_ = 1 + 1.15 * u + 0.5 * u * u; g = 1 - math.exp(-u * 0.72); hi = 120 + 330 * (1 - math.exp(-u * 1.7)); xw = x0 - 70 - 900 * g; yw = HZW + (y0 - HZW - hi) / d_ - 26 * smooth(seg(u, 0.8, 3.0)); X, Y = (xw - cx) * z + W / 2, (yw - cy) * z + H / 2
        if d_ < 14: E.tobu(im, t, X, Y, s0 * z / d_ ** 0.85, lv, hz=9.0 - 2.5 * seg(u, 0, 0.8), rot=30 * (1 - smooth(seg(u, 0.1, 0.9))) + 4)
    return im
def frame(t): return higata(t)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj15_v.mp4'
    encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
