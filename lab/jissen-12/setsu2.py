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
TA, TB, TP = 0.6, 0.4, 0.8                                          # 戻る・スライドを送る・寄る
T_IN = TA + TB + TP; LEAD = TA + TB + 0.15                            # 月の場面の始まり・語りの頭
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.35

# ---- 月の場面 2版（作り手・2026-12-16「月に飛んでいく動きがおかしい」「月の上にでかい燕を置くのではなく、宇宙の月で過ごしている燕を映す」）
#   夜の村：ツバメが右上の月へまっすぐ飛び去って点になる（前座と同じ、後ろ姿で遠ざかる形）→ 月へ寄る → 月の地面で冬を過ごすツバメたち
from kumi import put, cells
YORU = load(AI + 'sj04_yoru.png'); CHI = load(AI + 'sj04_tsuki_chijou.png'); MOON = (1219, 379, 60)
_sf = load(AI + 'sj01_flap.png'); SIDE = cells(_sf); SCW, SCH = _sf.shape[1] / 4, _sf.shape[0] / 3
T_FLY0, T_FLY1 = T_IN - 0.35, M['冬を越すのだ'] + 0.15
T_Z0, T_Z1 = M['冬を越すのだ'] - 0.15, M['冬を越すのだ'] + 0.85              # 月へ寄りきる
T_X0, T_X1 = T_Z1 - 0.4, T_Z1                                             # 月の色から、月の地面へ
PACK = [(0, 0, 1.0, 0.0), (-190, 120, 0.8, 0.12), (-60, 210, 0.7, 0.2)]
def night(t):
    k = smooth(seg(t, T_Z0, T_Z1)); Z = math.exp(math.log(Z3.FULL * (1 + 0.1 * seg(t, T_IN - 1, T_Z0))) * (1 - k) + math.log(22.0) * k)
    cx = 836 + (MOON[0] - 836) * (0.12 * seg(t, T_IN - 1, T_Z0) * (1 - k) + k); cy = 470.5 + (MOON[1] - 470.5) * (0.12 * seg(t, T_IN - 1, T_Z0) * (1 - k) + k)
    vx, vy = cx - W / 2 / Z, cy - H / 2 / Z
    if Z < 3: vx = min(max(vx, 0), 1672 - W / Z); vy = min(max(vy, 0), 941 - H / Z)
    Mx = np.array([[Z, 0, -vx * Z], [0, Z, -vy * Z]], np.float32)
    fr = cv2.warpAffine(YORU, Mx, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    for dx, dy, s0, dl in PACK:
        g = seg(t, T_FLY0 + dl, T_FLY1 + dl); d = (1 - g) ** 2.4
        if g >= 1: continue
        x = MOON[0] + (430 + dx - MOON[0]) * d; y = MOON[1] + (600 + dy - MOON[1]) * d - 14 * math.sin(t * 6.0 * 2 * math.pi) * d
        o, a, off = Z3.FL[Z3.flap_cell(t, dl * 3)]
        put(fr, (o, a), Mx[0, 0] * x + Mx[0, 2], Mx[1, 1] * y + Mx[1, 2], s0 * (1.25 * d + 0.015) * Z, anchor=(Z3.BC[0] / 2 - off[0], Z3.BC[1] / 2 - off[1]), alpha=min((1 - g) * 8, 1))
    return fr
CAMC = [(T_X0 - 0.1, 1130, 760, 2.5), (M['17世紀'] + 0.2, 860, 520, Z3.FULL * 1.02), (T_END + 1, 800, 480, Z3.FULL)]
from scipy.interpolate import PchipInterpolator as _P
_ct = [k[0] for k in CAMC]; _c = [_P(_ct, [k[i] for k in CAMC]) for i in (1, 2)]; _cz = _P(_ct, [math.log(k[3]) for k in CAMC])
# 月の空を飛ぶ仲間（作り手・2026-12-16「一番最初みたいに飛んでればいいだけ」）：sj01 の Flight をそのまま使う。
#   現実の速さ（体の大きさから換算）・羽ばたきと滑空の切り替え・目の位置で置く・道すじに合わせて体を傾ける。ゆっくり漂わせない（羽ばたいているのに進まない、になる）
os.environ.setdefault('SS_NARR', '/tmp/narr_vv/sj01_yukkuri.json')
import sj01_v6 as S1
_ta, _tb = M['17世紀'] - 0.25, M['計算した'] - 0.3
FLS = [S1.Flight(_ta, [(-220, 340), (300, 255), (800, 300), (1250, 205), (1950, 110)], speed=[(0, 5.5), (9, 5.5)], scale=[(0, 0.45), (1, 0.45)], flaps=[(0, 0.4), (0.62, 0.95), (1.2, 9)]),
       S1.Flight(_ta + 0.22, [(-220, 440), (300, 350), (820, 385), (1280, 295), (1950, 215)], speed=[(0, 5.5), (9, 5.5)], scale=[(0, 0.36), (1, 0.36)], flaps=[(0, 0.3), (0.5, 0.9), (1.15, 9)], ph=4),
       S1.Flight(_tb, [(1950, 170), (1420, 120), (1020, 235), (740, 390), (575, 470)], speed=[(0, 5.5), (9, 5.5)], brake=9, vend=1.2, scale=[(0, 0.42), (0.55, 0.26), (1, 0.06)], flaps=[(0, 0.45), (0.7, 9)])]   # 遠くのクレーターの巣へ帰っていく
rngm = np.random.RandomState(3); TW = [(rngm.uniform(0, 1672), rngm.uniform(0, 430), rngm.uniform(0, 6.28)) for _ in range(26)]
def chijou(t):
    Z = max(math.exp(float(_cz(t))), Z3.FULL); cx, cy = float(_c[0](t)), float(_c[1](t))
    vx = min(max(cx - W / 2 / Z, 0), 1672 - W / Z); vy = min(max(cy - H / 2 / Z, 0), 941 - H / Z)
    Mx = np.array([[Z, 0, -vx * Z], [0, Z, -vy * Z]], np.float32)
    fr = cv2.warpAffine(CHI, Mx, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    for x, y, ph in TW:                                                   # 星がまたたく
        b = 0.5 + 0.5 * math.sin(t * 2.2 + ph); sx, sy = Mx[0, 0] * x + Mx[0, 2], Mx[1, 1] * y + Mx[1, 2]
        if 0 < sx < W and 0 < sy < H and CHI[int(y), int(x)].sum() < 200: cv2.circle(fr, (int(sx), int(sy)), 3, (int(150 + 90 * b),) * 3, -1, cv2.LINE_AA)
    for f in FLS:                                                     # 仲間が空を横切っていく（4版：1場面めのツバメとまったく同じ飛ばし方）
        if not (f.t0 <= t < f.t0 + f.T - 0.02): continue
        p, th, sc, prog = f.at(t); flip = math.cos(math.radians(th)) < 0; k = f.frame(t); sp = S1.FL[k]; pv = S1.eye(sp) or S1.centre(sp)
        lift = -3 * sc * Z * math.sin(2 * math.pi * k / 12) if f.flapping(t - f.t0) else 0
        S1.draw(fr, sp, pv, Mx[0, 0] * p[0] + Mx[0, 2], Mx[1, 1] * p[1] + Mx[1, 2] + lift, sc * S1.K['FL'] * Z, rot=S1.rot_for(th, flip, f.lim), flip=flip, alpha=min((1 - prog) * 12, 1))
    return fr
def moon_frame(t):
    if t < T_X0: return S3.kuusou(night(t))
    if t < T_X1:
        k = smooth(seg(t, T_X0, T_X1)); return S3.kuusou(cv2.addWeighted(night(t), 1 - k, chijou(t), k, 0))
    return S3.kuusou(chijou(t))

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
