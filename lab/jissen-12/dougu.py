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
