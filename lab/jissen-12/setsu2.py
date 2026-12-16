# 説②「月まで飛んでいって冬を越す」：湖の場面から部屋へ戻る → スライドが送られる → 月の影絵へ寄って入る → 月の場面
#   作り手（2026-12-16）：部屋に一度戻ってスライドを送る形でよい。語りは「次に、…」で始める
# 言葉と画面
#   （語りの前）   → 湖の景色が丸の中へ縮み、幻灯機の部屋に戻る。影絵が横へ送られ、月の影絵に替わる
#   次に           → 月の影絵へ寄る。影絵が色のついた夜の景色に変わる
#   月まで飛んでいって → 村の上の夜空を、ツバメが3羽、上へ上へ飛んでいく（カメラも上へ）
#   冬を越すのだ   → 大きな月。月の上の巣で眠るツバメたち。飛んできた3羽が月へ着く
#   と考える人     → 月の巣にゆっくり寄る
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ['SS_FUDA'] = ''; os.environ['SS_LEAD3'] = '-0.2'
import zenza3 as Z3, sj03 as S3
from kumi import load, encode
from zenza3 import seg, smooth
W, H, FPS = 1920, 1080, 30
AI = Z3.AI
N = json.load(open('/tmp/narr_vv/sj04_yukkuri.json'))['all']
TA, TB, TP = 0.9, 0.55, 1.0                                          # 戻る・スライドを送る・寄る
T_IN = TA + TB + TP; LEAD = TA + TB + 0.15                            # 月の場面の始まり・語りの頭
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 1.0

# ---- 月の場面（縦に長い絵。下＝夜の村、上＝月と巣） ----
_a = load(AI + 'sj04_tsuki_tate.png'); SA = W / _a.shape[1]
TALL = cv2.resize(_a, (W, int(round(_a.shape[0] * SA))), interpolation=cv2.INTER_CUBIC); TH = TALL.shape[0]
Y_BOT, Y_TOP = TH - H / 2, 650.0; NEST = (940, 330)
T_UP0, T_UP1 = T_IN - 0.3, M['冬を越すのだ'] + 0.5
BIRDS3 = [(0, 0, 1.0, 0.0), (-230, 170, 0.8, 0.3), (210, 260, 0.72, 0.55)]
def moon_view(t):
    u = smooth(seg(t, T_UP0, T_UP1)); cy = Y_BOT + (Y_TOP - Y_BOT) * u
    z = 1 + 0.16 * smooth(seg(t, T_UP1 - 0.3, T_END + 0.4)); cx = W / 2 + (NEST[0] - W / 2) * (z - 1) / 0.16 * 0.5
    cyy = cy + (NEST[1] + 150 - cy) * (z - 1) / 0.16 * 0.6
    return np.array([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cyy * z]], np.float32), u
def moon_frame(t):
    Mx, u = moon_view(t)
    fr = cv2.warpAffine(TALL, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    g = smooth(seg(t, T_UP0 - 0.2, T_UP1 + 0.25))                     # ツバメ：村の上から月の巣のあたりへ。遠ざかるので小さくなる
    for dx, dy, s0, ph in BIRDS3:
        gg = min(max((g - ph * 0.08) / (1 - ph * 0.08), 0), 1)
        x = 760 + (NEST[0] - 760) * gg + dx * (1 - 0.8 * gg) + 40 * math.sin(t * 1.4 + ph * 5) * (1 - gg)
        y = (TH - 620) + (NEST[1] - 60 - (TH - 620)) * gg + dy * (1 - 0.85 * gg)
        sc = s0 * (0.95 * (1 - gg) ** 1.6 + 0.07); al = 1 - seg(gg, 0.86, 0.97)
        if al <= 0: continue
        o, a, off = Z3.FL[Z3.flap_cell(t, ph)]
        from kumi import put
        put(fr, (o, a), Mx[0, 0] * x + Mx[0, 2], Mx[1, 1] * y + Mx[1, 2], sc * Mx[0, 0], anchor=(Z3.BC[0] / 2 - off[0], Z3.BC[1] / 2 - off[1]), alpha=al, rot=18)
    return S3.kuusou(fr)

# ---- 部屋：影絵を2枚（湖 → 月）。スライドを送ると、古い影絵が左へ出て、新しい影絵が右から入る ----
_g = load(AI + 'zenza_gentou.png'); _k = Z3.CIR[2] / 152
def _sil(cx):
    s = cv2.resize(_g[352 - 160:352 + 160, cx - 160:cx + 160], None, fx=_k, fy=_k, interpolation=cv2.INTER_CUBIC).astype(np.float32); r = s.shape[0] // 2; s = s[:2 * r, :2 * r]
    kk = np.clip((s.mean(axis=2, keepdims=True) - 150) / 70, 0, 1); return np.array((178, 224, 253), np.float32) * kk + np.array((92, 52, 84), np.float32) * (1 - kk)
SIL2 = _sil(1158); SR = SIL2.shape[0] // 2
def room_img(e):
    """e=0：湖の影絵 → e=1：月の影絵"""
    fr = Z3.ON.copy(); x0c = Z3.CIR[0] - SR; y0 = Z3.CIR[1] - SR
    for sil, dx in ((Z3.SIL, -int(e * 2.1 * Z3.CIR[2])), (SIL2, int((1 - e) * 2.1 * Z3.CIR[2]))):
        x0 = x0c + dx; xa, xb = max(x0, 0), min(x0 + 2 * SR, Z3.IW)
        if xb <= xa: continue
        lay = np.zeros_like(fr); mk = np.zeros((Z3.IH, Z3.IW, 1), np.float32); lay[y0:y0 + 2 * SR, xa:xb] = sil[:, xa - x0:xb - x0]; mk[y0:y0 + 2 * SR, xa:xb] = 1
        k = Z3.CM * mk; fr = fr * (1 - k) + lay * k
    return fr
def room_shot(t, e_zoom, e_sil, inner, a_in):
    """e_zoom：0＝部屋全体、1＝丸が画面いっぱい。inner：丸の中に出す色つきの景色、a_in：その濃さ"""
    tz = Z3.T_END + 6 + t; e = e_zoom
    Z = math.exp(math.log(Z3.FULL) + (math.log(5.3) - math.log(Z3.FULL)) * e)
    cx = 836 + (Z3.CIR[0] - 836) * min(e * 1.5, 1); cy = 470.5 + (Z3.CIR[1] - 470.5) * min(e * 1.5, 1)
    vx = min(max(cx - W / 2 / Z, 0), Z3.IW - W / Z); vy = min(max(cy - H / 2 / Z, 0), Z3.IH - H / Z)
    if e > 0.75: vx = cx - W / 2 / Z; vy = cy - H / 2 / Z
    Mr = np.array([[Z, 0, -vx * Z], [0, Z, -vy * Z]], np.float32)
    fr = Z3.outside(tz, vx, vy, Z)
    src = np.clip(Z3.ambient(room_img(e_sil), tz), 0, 255).astype(np.uint8)
    rc = cv2.warpAffine(src, Mr, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    ra = cv2.warpAffine(Z3.ROOM_A, Mr, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[..., None]
    fr = (rc * ra + fr * (1 - ra)).astype(np.uint8)
    if a_in > 0:
        sx, sy = (Z3.CIR[0] - vx) * Z, (Z3.CIR[1] - vy) * Z; rad = (Z3.CIR[2] - 6) * Z
        c0 = 2 * Z3.CIR[2] * Z3.FULL / H * 1.05; c = c0 + (1 - c0) * e
        Mc = np.array([[c, 0, sx - W / 2 * c], [0, c, sy - H / 2 * c]], np.float32)
        inn = cv2.warpAffine(inner, Mc, (W, H), flags=cv2.INTER_AREA if c < 0.7 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        m = np.zeros((H, W), np.float32); cv2.circle(m, (int(sx), int(sy)), int(rad), 1.0, -1, cv2.LINE_AA); m = (m * a_in)[..., None]
        fr = (fr * (1 - m) + inn * m).astype(np.uint8)
    return fr
LAKE_END = S3.frame(S3.T_END - 0.04)
def frame(t):
    if t < TA:                                                        # 湖の景色が丸の中へ縮み、影絵にもどる
        e = 1 - smooth(seg(t, 0, TA)); return room_shot(t, e, 0.0, LAKE_END, 1 - smooth(seg(t, TA * 0.35, TA * 0.95)))
    if t < TA + TB: return room_shot(t, 0.0, smooth(seg(t, TA + 0.05, TA + TB - 0.05)), LAKE_END, 0)     # スライドを送る
    if t < T_IN:
        u = t - TA - TB; return room_shot(t, smooth(seg(u, 0, TP)), 1.0, moon_frame(T_IN), smooth(seg(u, 0.1, 0.75)))
    return moon_frame(t)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/setsu2_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (255, 255, 255), 2)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else:
        def fmb(t):
            a = frame(t - 1 / 240).astype(np.uint16) + frame(t).astype(np.uint16) + frame(t + 1 / 240).astype(np.uint16); return (a // 3).astype(np.uint8)
        encode(fmb, int(T_END * FPS), out); print(out, T_END, LEAD)
