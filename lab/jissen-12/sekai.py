# 世界の絵の地図を1枚だけ持ち、真上から地平線までカメラを傾けられる（ログ E・12月25日。3-1 の終わり〜3-3 の頭で、同じ地図の中を動き続けるため。透かし・白い光を使わずに、空と地図をつなぐ）
#   chizu(lon, lat, s, kao=90, yoru=0..1 または夜の側の表) … s＝緯度1度が何 px か（真上から見たとき）。kao＝見下ろす角度（90＝真下・0＝地平線が画面のまん中・マイナス＝空だけ）
#   返り値：絵と、(経度, 緯度) → 画面の点
import math, numpy as np, cv2
import sj08 as S8
W, H = 1920, 1080; F = 1250.0; KX = S8.KX
L0, L1, B0, B1, PD = -180.0, 180.0, -60.0, 86.0, 24.0
ART = S8.CE_.make(L0, L1, B0, B1, PD); ART = np.hstack([ART, ART[:, :int(70 * PD * S8.KX)]]); MH, MW = ART.shape[:2]
YORU_C = np.array((88, 32, 28), np.float32); NIGHT = np.clip(ART.astype(np.float32) * 0.30 + YORU_C * 0.70, 0, 255).astype(np.uint8)
ART2 = cv2.resize(ART, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); NIGHT2 = cv2.resize(NIGHT, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
def XY(lon, lat): return ((lon - L0) * PD * KX, (B1 - lat) * PD)
_yy = np.arange(H, dtype=np.float32)[:, None, None]
def _hom(lon, lat, s, kao):
    cx, cy = XY(lon, lat); th = math.radians(kao); c, si = math.cos(th), math.sin(th); h = F * PD / s
    # dx = mx-cx, dy = cy-my,  den = dy*c + h*si
    den = np.array([0, -c, cy * c + h * si]); nx = np.array([F, 0, -F * cx]) + W / 2 * den; ny = np.array([0, F * si, -F * si * cy + F * h * c]) + H / 2 * den
    return np.stack([nx, ny, den])
def chizu(lon, lat, s, kao=90.0, yoru=0.0, sora=((236, 196, 150), (250, 226, 205)), kagami=None):
    """sora＝(空の上の色, 地平線の色)。yoru は 0〜1、または画面と同じ大きさの夜の濃さ（H×W×1）"""
    Hm = _hom(lon, lat, s, kao); half = s < PD * .75; A, N = (ART2, NIGHT2) if half else (ART, NIGHT)
    M = Hm @ np.diag([2.0, 2.0, 1.0]) if half else Hm
    wp = lambda im: cv2.warpPerspective(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=S8.CE_.SEA if im is A else tuple(int(v) for v in np.clip(np.array(S8.CE_.SEA) * .3 + YORU_C * .7, 0, 255)))
    arr = isinstance(yoru, np.ndarray)
    if arr: im = (wp(A) * (1 - yoru) + wp(N) * yoru).astype(np.uint8)
    elif yoru <= 0: im = wp(A)
    elif yoru >= 1: im = wp(N)
    else: im = cv2.addWeighted(wp(A), 1 - yoru, wp(N), yoru, 0)
    if kao < 89.5:
        yh = H / 2 - F * math.tan(math.radians(kao))                     # 地平線の高さ（画面）
        if yh > -260:
            if isinstance(sora, np.ndarray): d_ = yh - (H / 2 - F * math.tan(math.radians(kagami if kagami is not None else -26))); sky = cv2.warpAffine(sora, np.float32([[1, 0, 0], [0, 1, d_]]), (W, H), borderMode=cv2.BORDER_REPLICATE).astype(np.float32)   # 絵の空：カメラが下を向くと、空は上へ流れる（kagami＝その絵を見ていたときの角度）
            else: up, hz = (np.array(v, np.float32) for v in sora); g = np.clip((yh - _yy) / 620, 0, 1); sky = hz * (1 - g) + up * g
            m = np.clip((yh + 150 - _yy) / 150, 0, 1); m = m * m * (3 - 2 * m)   # 遠くの地面は、空の色へとけていく（ふつうの遠さの見え方）
            im = np.clip(im * (1 - m) + sky * m, 0, 255).astype(np.uint8)
    def P(lo, la):
        x, y = XY(lo, la); v = Hm @ np.array([x, y, 1.0]); return (float(v[0] / v[2]), float(v[1] / v[2])) if v[2] > 1e-6 else (-9999.0, -9999.0)
    return im, P
if __name__ == '__main__':
    ims = [cv2.resize(chizu(*a)[0], (640, 360)) for a in ((11, 45, 19, 90), (11, 45, 30, 60), (11, 45, 40, 30), (11, 45, 40, 8), (42, 9, 7.8, 90), (139, 37, 40, 90, 1), (139, 37, 40, 40, 1, ((100, 30, 20), (110, 40, 40))), (139, 37, 40, -30, 1, ((100, 30, 20), (110, 40, 40))))]
    cv2.imwrite('/tmp/k/sekai.jpg', np.vstack([np.hstack(ims[:4]), np.hstack(ims[4:])]))
