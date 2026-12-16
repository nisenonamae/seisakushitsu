# 絵の AI の絵を「置く・少し回す・つなぐ」ための道具（jissen-11 の v6/v16 から抜き出して1つにまとめた）
# 前は /tmp/w/clip4/mk.py に頼っていて、新しい作業場では動かなかった。これからはこのファイルを import する
import os, math, numpy as np, cv2

AI = os.environ.get('SS_AI', os.path.join(os.path.dirname(__file__), '../../../notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/ai/'))

def load(name):
    p = name if os.path.isabs(name) else os.path.join(AI, name)
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED)
    if im is None: raise FileNotFoundError(p)
    return im[..., :3]

def keyG(im):
    """緑 #00D060 地を抜く → (絵, 不透明度)"""
    b, g, r = [im[..., i].astype(np.float32) for i in range(3)]
    gn = g - np.maximum(r, b); a = np.clip(1 - (gn - 25) / 60, 0, 1)
    a = cv2.erode(a, np.ones((3, 3), np.uint8)); a = cv2.GaussianBlur(a, (0, 0), 0.7); a[a < 0.05] = 0
    o = im.copy(); o[..., 1] = np.where(a < 0.98, np.minimum(g, np.maximum(r, b) + 10), g).astype(np.uint8)
    return o, a

def comps(o, a, minA=2500, rows=1, band=None, grow=9):
    """抜いた絵を、つながった塊ごとに切り出す（上の段から、左から順）"""
    m = (a > 0.3).astype(np.uint8)
    if band: m[:band[0]] = 0; m[band[1]:] = 0
    m = cv2.dilate(m, np.ones((grow, grow), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m); ids = [i for i in range(1, n) if st[i, 4] > minA]
    H = (band[1] - band[0]) if band else o.shape[0]; y0b = band[0] if band else 0
    ids = sorted(ids, key=lambda i: (int((cen[i][1] - y0b) // (H / rows)), st[i, 0])); out = []
    for i in ids:
        mm = (lab == i).astype(np.float32); ys, xs = np.where(mm > 0)
        x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        out.append((o[y0:y1, x0:x1].copy(), (a * mm)[y0:y1, x0:x1].copy()))
    return out

def cells(im, cols=4, rows=3, key=keyG, minA=300):
    """コマの並んだシートを、マスごとに切り出す。各マスでいちばん大きい塊だけ残す。
    返す物：[(絵, 不透明度, (マスの中での左上x, y))]  ← 位置もそろえて使えるように"""
    H, W = im.shape[:2]; CW, CH = W / cols, H / rows; out = []
    for r in range(rows):
        for c in range(cols):
            x0, y0 = int(c * CW), int(r * CH); sub = im[y0:int((r + 1) * CH), x0:int((c + 1) * CW)].copy()
            o, al = key(sub); m = cv2.dilate((al > 0.3).astype(np.uint8), np.ones((7, 7), np.uint8))
            n, lab, st, _ = cv2.connectedComponentsWithStats(m)
            if n < 2: out.append(None); continue
            k = 1 + np.argmax(st[1:, 4]); al = al * (lab == k); ys, xs = np.where(al > 0.05)
            out.append((o[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy(), al[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.float32), (xs.min(), ys.min())))
    return out

def blend(dst, src, al, ox, oy):
    h, w = src.shape[:2]; X0, Y0 = max(ox, 0), max(oy, 0); X1, Y1 = min(ox + w, dst.shape[1]), min(oy + h, dst.shape[0])
    if X1 <= X0 or Y1 <= Y0: return
    S = src[Y0 - oy:Y1 - oy, X0 - ox:X1 - ox].astype(np.float32); Al = al[Y0 - oy:Y1 - oy, X0 - ox:X1 - ox]
    if Al.ndim == 2: Al = Al[..., None]
    dst[Y0:Y1, X0:X1] = (S * Al + dst[Y0:Y1, X0:X1].astype(np.float32) * (1 - Al)).astype(np.uint8)

def xform(sp, sc, rot=0, sx=1, sy=1, shear=0, anchor=None, flip=False):
    o, a = sp[0], sp[1]
    if flip: o = o[:, ::-1].copy(); a = a[:, ::-1].copy()
    h, w = o.shape[:2]; ax, ay = anchor if anchor else (w / 2, h / 2)
    if flip: ax = w - ax
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    M = np.array([[sc * sx * c, -(sc * sy * s) + shear * sc, 0], [sc * sx * s, sc * sy * c, 0]], np.float32)
    pad = int((w + h) * sc * 1.05) + 20; M[0, 2] = pad - (M[0, 0] * ax + M[0, 1] * ay); M[1, 2] = pad - (M[1, 0] * ax + M[1, 1] * ay)
    it = cv2.INTER_AREA if sc < 0.8 else cv2.INTER_LINEAR
    return cv2.warpAffine(o, M, (2 * pad, 2 * pad), flags=it, borderMode=cv2.BORDER_REPLICATE), cv2.warpAffine(a, M, (2 * pad, 2 * pad), flags=it), pad

def put(dst, sp, x, y, sc, anchor=None, tint=None, alpha=1.0, **k):
    """sp の anchor（既定は真ん中）を、画面の (x, y) に置く"""
    o, a, pad = xform(sp, sc, anchor=anchor, **k)
    if tint is not None: o = cv2.addWeighted(o, 1 - tint[1], np.full_like(o, tint[0]), tint[1], 0)
    blend(dst, o, a * alpha, int(round(x - pad)), int(round(y - pad)))

def shadow(dst, x, y, rx, ry, al, col=(60, 20, 30)):
    if al <= 0: return
    lay = np.zeros((int(ry * 2 + 8), int(rx * 2 + 8)), np.float32)
    cv2.ellipse(lay, (lay.shape[1] // 2, lay.shape[0] // 2), (int(rx), int(ry)), 0, 0, 360, 1, -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), max(ry * 0.4, 1))
    c = np.empty(lay.shape + (3,), np.uint8); c[:] = col; blend(dst, c, lay * al, int(x - lay.shape[1] / 2), int(y - lay.shape[0] / 2))

ease = lambda u: (lambda v: v * v * (3 - 2 * v))(min(max(u, 0), 1))
eout = lambda u: 1 - (1 - min(max(u, 0), 1)) ** 3
ein = lambda u: min(max(u, 0), 1) ** 2

def bez(p0, p1, p2, p3, u):
    """3次ベジェ。ツバメの飛ぶ道すじに使う"""
    v = 1 - u
    return (v**3 * p0[0] + 3 * v * v * u * p1[0] + 3 * v * u * u * p2[0] + u**3 * p3[0],
            v**3 * p0[1] + 3 * v * v * u * p1[1] + 3 * v * u * u * p2[1] + u**3 * p3[1])

def encode(frames_fn, n, out, fps=30, size=(1920, 1080), crf=20):
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % size, '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf), '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(np.ascontiguousarray(frames_fn(i / fps)).tobytes())
    p.stdin.close(); p.wait()
