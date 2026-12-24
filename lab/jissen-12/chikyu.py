# 小さな地球（本物の海岸線）を画面の隅に出して、道すじを引く部品（12月24日。4-5〜4-7 と、ほかのログでも使えるように）
#   G = make(まん中の経度, まん中の緯度, 半径)／ oku(im, G, cx, cy, [(経度, 緯度), …], g) … g（0〜1）まで道すじを引く／ hi(im, cx, cy, r, n, u) … 日数の点（n 個のうち u まで明るい）
#   絵は sj14 の「たとえ」の地球と同じ作り（S8.CE_ の地図を球に貼る。ふちが暗く左上が明るい）。出し入れは tsunagi.pon で（横からすべらせない）
import math, numpy as np, cv2
import sj08 as S8
_AC = {}
def make(lo0d, la0d, R):
    PDg = 6.0; A_ = _AC['a'] if 'a' in _AC else _AC.setdefault('a', S8.CE_.make(-180.0, 180.0, -84.0, 84.0, PDg)); n = 2 * R + 4; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); X = (xx - R - 2) / R; Y = -(yy - R - 2) / R; r2 = X * X + Y * Y; ins = r2 <= 1.0
    Z = np.sqrt(np.clip(1 - r2, 0, 1)); la0, lo0 = math.radians(la0d), math.radians(lo0d)
    lat = np.arcsin(np.clip(Y * math.cos(la0) + Z * math.sin(la0), -1, 1)); lon = lo0 + np.arctan2(X, Z * math.cos(la0) - Y * math.sin(la0)); lon = (np.degrees(lon) + 180) % 360 - 180; lat = np.degrees(lat)
    mx = ((lon + 180) * PDg * S8.KX).astype(np.float32); my = ((84 - np.clip(lat, -83.9, 83.9)) * PDg).astype(np.float32); g = cv2.remap(A_, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    sh = (0.62 + 0.38 * Z) * (1 + 0.16 * np.clip(-X * 0.5 + Y * 0.6, -1, 1)); g = np.clip(g * sh[..., None] + 10, 0, 255).astype(np.uint8)
    al = cv2.GaussianBlur((ins * 255).astype(np.uint8), (0, 0), 1.0)
    def pr(lo, la):
        la_, lo_ = math.radians(la), math.radians(lo) - lo0; x = math.cos(la_) * math.sin(lo_); y = math.cos(la0) * math.sin(la_) - math.sin(la0) * math.cos(la_) * math.cos(lo_); return (R + 2 + x * R, R + 2 - y * R)
    return {'im': g, 'al': al, 'pr': pr, 'R': R}
def oku(im, G, cx, cy, pts, g, iro=(80, 92, 226), w=6):
    R = G['R']; x0, y0 = int(cx - R - 2), int(cy - R - 2); n = 2 * R + 4
    cv2.circle(im, (int(cx), int(cy)), R + 7, (250, 246, 240), -1, cv2.LINE_AA)                      # 白いふち
    roi = im[y0:y0 + n, x0:x0 + n]; m = G['al'][..., None].astype(np.float32) / 255; roi[:] = (roi * (1 - m) + G['im'] * m).astype(np.uint8)
    if g > 0 and len(pts) > 1:
        N = 60; u = np.linspace(0, 1, len(pts)); lo = np.unwrap(np.radians([p[0] for p in pts])); la = [p[1] for p in pts]; k = max(int(g * N), 1)
        P = np.array([(x0 + q[0], y0 + q[1]) for q in (G['pr'](math.degrees(np.interp(i / N, u, lo)), np.interp(i / N, u, la)) for i in range(k + 1))], np.int32)
        cv2.polylines(im, [P], False, (255, 255, 255), w + 5, cv2.LINE_AA); cv2.polylines(im, [P], False, iro, w, cv2.LINE_AA); cv2.circle(im, tuple(int(v) for v in P[-1]), w + 4, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(im, tuple(int(v) for v in P[-1]), w, (95, 80, 210), -1, cv2.LINE_AA)
    return im
def hi(im, cx, cy, haba, n, u, on=(120, 214, 255), off=(120, 108, 116)):
    for i in range(n): cv2.circle(im, (int(cx - haba / 2 + haba * i / (n - 1)), int(cy)), 9, on if i < u * n else off, -1, cv2.LINE_AA)
    return im

def michi(im, G, cx, cy, pts, g, lo0d, la0d, iro=(80, 92, 226), w=6, N=90):
    """地球の上の道すじ（裏側に回った所は描かない）。地球が回っても使える"""
    if g <= 0 or len(pts) < 2: return
    R = G['R']; u = np.linspace(0, 1, len(pts)); lo = np.unwrap(np.radians([p[0] for p in pts])); la = [p[1] for p in pts]; k = max(int(g * N), 1); la0, lo0 = math.radians(la0d), math.radians(lo0d); seg_ = []; last = None
    for i in range(k + 1):
        a = np.interp(i / N, u, lo) - lo0; b = math.radians(np.interp(i / N, u, la)); x = math.cos(b) * math.sin(a); y = math.cos(la0) * math.sin(b) - math.sin(la0) * math.cos(b) * math.cos(a); z = math.sin(la0) * math.sin(b) + math.cos(la0) * math.cos(b) * math.cos(a)
        if z > 0.03: seg_.append((int(cx + x * R), int(cy - y * R))); last = seg_[-1] if i == k else None
        else:
            if len(seg_) > 1: cv2.polylines(im, [np.array(seg_, np.int32)], False, (255, 255, 255), w + 5, cv2.LINE_AA); cv2.polylines(im, [np.array(seg_, np.int32)], False, iro, w, cv2.LINE_AA)
            seg_ = []
    if len(seg_) > 1: cv2.polylines(im, [np.array(seg_, np.int32)], False, (255, 255, 255), w + 5, cv2.LINE_AA); cv2.polylines(im, [np.array(seg_, np.int32)], False, iro, w, cv2.LINE_AA)
    if last: cv2.circle(im, last, w + 4, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(im, last, w, iro, -1, cv2.LINE_AA)
