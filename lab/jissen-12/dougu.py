# 本編の場面づくりの共通の道具（地図・道すじ・昼夜・部品の読みこみ）
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sj08 as S8, shirushi as SH, tori as TR
from kumi import encode, put
from zenza3 import seg, smooth
from sj01_v6 import catmull
W, H, FPS = 1920, 1080, 30
AI = '/home/claude/notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/ai/'; KX = S8.KX
def narr(name, lead=0.3, tail=0.45):
    n = json.load(open('/tmp/narr_vv/%s_yukkuri.json' % name))['all']; m = {w: lead + v for w, v in n['marks'].items()}; return m, lead + n['dur'] + tail
def bg(fn): return cv2.resize(cv2.imread(AI + fn), (W, H), interpolation=cv2.INTER_CUBIC)
def dan(fn, minA=6000):                                              # マゼンタの地の部品の絵（上の段 → 下の段、左から）
    t_ = cv2.imread(AI + fn).astype(np.float32); al = np.clip(1 - (np.minimum(t_[..., 0], t_[..., 2]) - t_[..., 1]) / 110.0, 0, 1); m = (al > 0.5).astype(np.uint8)
    n, l, st, c = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((15, 15), np.uint8))); hh = t_.shape[0]
    bx = sorted([tuple(int(v) for v in st[i][:4]) for i in range(1, n) if st[i][4] > minA], key=lambda r: (r[1] + r[3] / 2 > hh / 2, r[0]))
    col = np.clip((t_ - (1 - al[..., None]) * np.array((255, 0, 255), np.float32)) / np.maximum(al[..., None], 0.3), 0, 255).astype(np.uint8)
    return [(col[y:y + h, x:x + w].copy(), cv2.GaussianBlur(al[y:y + h, x:x + w], (0, 0), 0.7)) for x, y, w, h in bx]
def flip(sp): return (sp[0][:, ::-1], sp[1][:, ::-1])
class Chizu:
    """絵の地図。経度は L0〜L1（180度をこえてよい：東経100〜西経120 なら L0=100, L1=240）"""
    def __init__(s, L0, L1, B0, B1, PD):
        s.L0, s.B1, s.PD = L0, B1, PD
        if L1 > 180: s.art = np.hstack([S8.CE_.make(L0, 180.0, B0, B1, PD), S8.CE_.make(-180.0, L1 - 360.0, B0, B1, PD)])
        else: s.art = S8.CE_.make(L0, L1, B0, B1, PD)
        s.yoru = np.clip(s.art.astype(np.float32) * 0.34 + np.array((88, 32, 28), np.float32) * 0.66, 0, 255).astype(np.uint8)
    def XY(s, lon, lat):
        if lon < s.L0: lon += 360
        return ((lon - s.L0) * s.PD * KX, (s.B1 - lat) * s.PD)
    def michi(s, pts, n=300): return catmull([s.XY(*p) for p in pts], n=n)[0]
    def view(s, cx, cy, z, night=0.0):
        hh, ww = s.art.shape[:2]; z = max(z, W / ww, H / hh); cx = min(max(cx, W / 2 / z), ww - W / 2 / z); cy = min(max(cy, H / 2 / z), hh - H / 2 / z)
        A = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]); im = cv2.warpAffine(s.art, A, (W, H), flags=cv2.INTER_LINEAR)
        if night > 0.01: im = cv2.addWeighted(im, 1 - night, cv2.warpAffine(s.yoru, A, (W, H), flags=cv2.INTER_LINEAR), night, 0)
        return im, (lambda p: (int(p[0] * z + A[0, 2]), int(p[1] * z + A[1, 2])))
def ou(pts, g, c0=None, k=1.0):                                     # 点を追う画面の中心（c0 から点へ、k で寄せる）
    p = pts[max(int(g * (len(pts) - 1)), 0)]
    return (p[0], p[1]) if c0 is None else (c0[0] + (p[0] - c0[0]) * k, c0[1] + (p[1] - c0[1]) * k)
def sen(im, P, pts, g, w=9, dot=True, hamon_u=None):                 # 道すじを g（0〜1）まで引く。先に点
    i = max(int(g * (len(pts) - 1)), 0)
    if i > 1: SH.sen(im, [P(p) for p in pts[:i + 1:3]] + [P(pts[i])], w=w)
    if dot:
        x, y = P(pts[i])
        if hamon_u is not None and hamon_u > 0: SH.hamon(im, x, y, hamon_u)
        SH.ten(im, x, y, 13)
def chuuya(u, kai): return 0.5 - 0.5 * math.cos(2 * math.pi * kai * u)   # 昼と夜が kai 回入れかわる（0＝昼）
def toke(a, b, k): return b if k >= 1 else (a if k <= 0 else cv2.addWeighted(a, 1 - k, b, k, 0))
def run(frame, T_END, name):
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/%s_v.mp4' % name; encode(frame, int(T_END * FPS), out); print(out, T_END)

class Tori:
    """部品の絵（上の段＝地上4つ：立つ・歩く2コマ・つつく／下の段＝羽ばたき4コマ）を持つ鳥"""
    HORD = [0, 1, 2, 3, 2, 1]
    def __init__(s, fn, minA=6000):
        s.sp = dan(fn, minA); assert len(s.sp) == 8, (fn, len(s.sp)); s.ft = [TR.ashi(x) for x in s.sp[:4]]; s.hb = [TR.hashi(x) for x in s.sp[4:]]
    def tobu(s, im, x, y, sc, t, ph=0.0, hz=6.0, rot=0.0, muki=1, usui=1.0):
        p = (t * hz + ph) % 1.0; k = s.HORD[int(p * 6)]; sp = s.sp[4 + k]; an = s.hb[k]
        if muki < 0: sp = flip(sp); an = (sp[0].shape[1] - an[0], an[1])
        yy = y - 8 * sc * math.sin(2 * math.pi * p)
        if usui < 1: lay = im.copy(); put(lay, sp, x, yy, sc, anchor=an, rot=rot); im[:] = cv2.addWeighted(im, 1 - usui, lay, usui, 0)
        else: put(im, sp, x, yy, sc, anchor=an, rot=rot)
    def tatsu(s, im, x, y, sc, k=0, muki=1, sx=1.0, sy=1.0, rot=0.0):
        sp = s.sp[k]; an = s.ft[k]
        if muki < 0: sp = flip(sp); an = (sp[0].shape[1] - an[0], an[1])
        put(im, sp, x, y, sc, anchor=an, sx=sx, sy=sy, rot=rot)
    def aruku(s, im, x, y, sc, t, v=60.0, ph=0.0, muki=1):       # 歩いては、ときどきつつく
        c = (t * 0.5 + ph) % 3.0
        if c > 2.1: s.tatsu(im, x - muki * v * 2.1 / 0.5 * 0 , y, sc, 3, muki, rot=2 * math.sin(t * 9)); return
        s.tatsu(im, x, y - 3 * sc * abs(math.sin(t * 9 + ph)), sc, 1 + int(t * 4 + ph) % 2, muki)
    def oriru(s, im, t, t0, t1, p0, p1, sc, muki=1):               # p0 から p1 へ降りて着地。着いたら True
        u = seg(t, t0, t1)
        if u >= 1: w = t - t1; sq = 1 - 0.18 * math.exp(-w * 8) * math.cos(w * 20); s.tatsu(im, p1[0], p1[1], sc, 0, muki, sx=2 - sq, sy=sq); return True
        e = 1 - (1 - u) ** 2; s.tobu(im, p0[0] + (p1[0] - muki * 60 * sc - p0[0]) * e, p0[1] + (p1[1] - 260 * sc - p0[1]) * e ** 1.2 - 40 * math.sin(math.pi * u) * u, sc, t, hz=7 - 2 * u, rot=muki * 16 * smooth(seg(u, 0.55, 1)), muki=muki); return False
    def tatsu_tobu(s, im, t, t0, p, sc, muki=1, v=1.4):             # t0 に飛び立つ
        u = t - t0
        if u < 0: s.tatsu(im, p[0], p[1], sc, 0, muki); return
        d = (v * u + v * u * u) * 480 * sc; s.tobu(im, p[0] - muki * (80 * sc + d * 0.9), p[1] - 260 * sc - d * 0.45, sc, t, hz=7, rot=muki * 14, muki=muki)
