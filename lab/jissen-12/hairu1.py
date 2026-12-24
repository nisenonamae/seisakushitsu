# 幻灯機の影絵 → 説①の場面へ入る（案）：壁の丸い光へカメラが寄り、影絵が色のついた湖の景色に変わって、そのまま sj03 になる
import sys, os, math, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['SS_FUDA'] = ''; os.environ['SS_LEAD3'] = '-0.2'    # 語り「まず、」は寄っている途中から始まる
import zenza3 as Z3, sj03 as S3
from kumi import encode
W, H, FPS = 1920, 1080, 30
TP = 1.0                                                            # 寄るのにかける秒
T_END = TP + S3.T_END
F0 = S3.frame(-0.35)
def push(t):
    global F0; F0 = S3.frame(t - TP)                                # 中の景色も動かしておく（つぎ目で止まらない）
    e = Z3.smooth(Z3.seg(t, 0, TP)); tz = Z3.T_END + t
    Z = math.exp(math.log(Z3.FULL) + (math.log(5.3) - math.log(Z3.FULL)) * e)
    cx = 836 + (Z3.CIR[0] - 836) * min(e * 1.5, 1); cy = 470.5 + (Z3.CIR[1] - 470.5) * min(e * 1.5, 1)
    vx = min(max(cx - W / 2 / Z, 0), Z3.IW - W / Z); vy = min(max(cy - H / 2 / Z, 0), Z3.IH - H / Z)
    if e > 0.75: vx = cx - W / 2 / Z; vy = cy - H / 2 / Z            # 最後は輪をまん中に
    Mr = np.array([[Z, 0, -vx * Z], [0, Z, -vy * Z]], np.float32)
    fr = Z3.outside(tz, vx, vy, Z)
    src = np.clip(Z3.ambient(Z3.room_image(tz), tz), 0, 255).astype(np.uint8)
    rc = cv2.warpAffine(src, Mr, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    ra = cv2.warpAffine(Z3.ROOM_A, Mr, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None]
    fr = (rc * ra + fr * (1 - ra)).astype(np.uint8)
    # 輪の中：影絵 → 色のついた景色（sj03 の最初の絵）
    sx, sy = (Z3.CIR[0] - vx) * Z, (Z3.CIR[1] - vy) * Z; rad = (Z3.CIR[2] - 6) * Z
    c0 = 2 * Z3.CIR[2] * Z3.FULL / H * 1.05; c = c0 + (1 - c0) * e; c = max(c, min(rad, H / 2 + abs(sy - H / 2)) / (H / 2))   # 景色が輪より小さくならないように（上下に筋が出ていた）
    Mc = np.array([[c, 0, sx - W / 2 * c], [0, c, sy - H / 2 * c]], np.float32)
    inner = cv2.warpAffine(F0, Mc, (W, H), flags=cv2.INTER_AREA if c < 0.7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # 作り手・12月25日の下絵：透かして重ねない。影絵の上に、色が真ん中から広がる
    q = Z3.smooth(Z3.seg(t, 0.06, 0.72)); m = np.zeros((H, W), np.float32)
    if q > 0.01: cv2.circle(m, (int(sx), int(sy)), int(rad * q), 1.0, -1, cv2.LINE_AA)
    m = m[..., None]
    return (fr * (1 - m) + inner * m).astype(np.uint8)
def frame(t): return push(t) if t < TP else S3.frame(t - TP)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/hairu1_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else:
        def fmb(t):
            a = frame(t - 1 / 240).astype(np.uint16) + frame(t).astype(np.uint16) + frame(t + 1 / 240).astype(np.uint16); return (a // 3).astype(np.uint8)
        encode(fmb, int(T_END * FPS), out); print(out, T_END, TP + S3.LEAD)
