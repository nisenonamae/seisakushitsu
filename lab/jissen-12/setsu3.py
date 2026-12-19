# 説③「冬のあいだだけネズミに姿を変えている」：月の場面から部屋へ戻る → スライドが送られる → ネズミの影絵へ寄って入る → 雪の野原
# 言葉と画面
#   （語りの前）     → 月の景色が丸の中へ縮み、幻灯機の部屋に戻る。影絵が横へ送られ、ネズミの影絵に替わる
#   さらには         → ネズミの影絵へ寄る。影絵が色のついた雪の野原に変わる
#   冬のあいだだけ   → 雪の上に立つツバメ。雪が降ってきて、寒さに身を縮める
#   ネズミに姿を変えているのだ → ぴょこ、ぴょこ、と少しずつネズミに変わっていく（耳が出る・しっぽが伸びる・灰色になる）
#   と言う人まで     → 自分の前足を見てびっくり → 切り株の根元の巣穴へ走りこむ
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import setsu2 as S2
import zenza3 as Z3, sj03 as S3
from kumi import load, encode, put, cells, shadow
from zenza3 import seg, smooth
from scipy.interpolate import PchipInterpolator as _P
W, H, FPS = 1920, 1080, 30
AI = Z3.AI
N = json.load(open('/tmp/narr_vv/sj05_yukkuri.json'))['all']
TA, TB, TP = 0.6, 0.4, 0.8
T_IN = TA + TB + TP; LEAD = TA + TB + 0.15
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.35

# ---- 雪の野原 ----
BG = load(AI + 'sj05_yukihara.png'); BW, BH = BG.shape[1], BG.shape[0]
CE = cells(load(AI + 'sj05_henshin.png'), 4, 3)
def _anc(sp):                                                         # 足もと（下の端の、まん中）を基準に置く
    o, a, off = sp; h = a.shape[0]; xs = np.where(a[int(h * 0.9):].max(axis=0) > 0.3)[0]
    return (float(xs.mean()), h - 2.0)
ANC = [_anc(s) for s in CE]
KS = 0.66                                                             # シートの絵 → 野原の絵の大きさ
X0, Y0 = 700.0, 872.0; HOLE = (1424.0, 790.0); PM = (1405.0, 886.0)   # 走る道すじ：手前を右へ → 穴の前で奥へ曲がる
# なめらかな変身：コマとコマの間を、形の「ふちからの距離」を混ぜてつなぐ（輪郭が少しずつ動く）。色は溶かす
MCW, MCH = 440, 400; MANC = (220.0, 384.0)
def _prep(i):
    o, a_ = CE[i][:2]; Mx = np.float32([[1, 0, MANC[0] - ANC[i][0]], [0, 1, MANC[1] - ANC[i][1]]])
    A = cv2.warpAffine(a_, Mx, (MCW, MCH)); O = cv2.warpAffine(o, Mx, (MCW, MCH)); m = (A > 0.5).astype(np.uint8)
    sd = cv2.distanceTransform(m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5)
    _, lab = cv2.distanceTransformWithLabels(1 - m, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    idx = np.zeros(lab.max() + 1, np.int64); idx[lab[m == 1]] = np.flatnonzero(m.ravel() == 1)
    return sd.astype(np.float32), O.reshape(-1, 3)[idx[lab]].astype(np.float32)   # 距離の場・外まで塗りのばした色
MOR = {i: _prep(i) for i in range(1, 8)}
def henshin(p):
    i = min(int(p), 6); f = min(max(p - i, 0.0), 1.0); (s0, c0), (s1, c1) = MOR[i], MOR[i + 1]
    sd = s0 * (1 - f) + s1 * f; return (np.clip(c0 * (1 - f) + c1 * f, 0, 255).astype(np.uint8), np.clip(sd * 0.8 + 0.5, 0, 1))
SW = [M['ネズミに'] - 0.02 + 0.25 * i for i in range(5)]               # 変身のコマを送る時刻（コマ 2→3→4→5→6→7）
T_SHV = M['冬のあいだ'] + 0.45; T_M0 = M['ネズミに'] - 0.25; T_M1 = SW[-1] + 0.45; T_BIK = T_M1 + 0.2; T_R0 = M['と言う人'] + 0.1; T_R1 = T_R0 + 1.05
CAM = [(T_IN - 1.2, 770, 690, 1.9), (M['ネズミに'], 745, 730, 2.3), (T_R0, 760, 735, 2.4), (T_R1 - 0.1, 1215, 700, 1.95), (T_END + 0.6, 1240, 692, 1.88)]
_ct = [k[0] for k in CAM]; _c = [_P(_ct, [k[i] for k in CAM]) for i in (1, 2)]; _cz = _P(_ct, [math.log(k[3]) for k in CAM])
rng = np.random.RandomState(5); FLK = [(rng.uniform(0, BW), rng.uniform(0, BH), rng.uniform(22, 48), rng.uniform(1.6, 3.6), rng.uniform(0, 6.28)) for _ in range(70)]
def field(t):
    tt = min(max(t, _ct[0]), _ct[-1]); Z = math.exp(float(_cz(tt))); cx, cy = float(_c[0](tt)), float(_c[1](tt))
    vx = min(max(cx - W / 2 / Z, 0), BW - W / Z); vy = min(max(cy - H / 2 / Z, 0), BH - H / Z)
    Mx = np.array([[Z, 0, -vx * Z], [0, Z, -vy * Z]], np.float32)
    fr = cv2.warpAffine(BG, Mx, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    S = lambda x, y: ((x - vx) * Z, (y - vy) * Z)
    # --- 主役 ---（2版：作り手・2026-12-19「もっとぬるぬるっと。跳ねるやつをやめて」→ 跳ねない。形は少しずつ変わり、色は溶ける）
    x, y, sc, al = X0, Y0, 1.0, 1.0; sp, anc = None, None
    if t < T_SHV: i = 0
    elif t < T_M0: i = 1; x += 1.6 * math.sin(t * 52) * (1 - seg(t, T_M0 - 0.3, T_M0))   # 寒さでふるえる
    elif t < T_M1: sp, anc = henshin(1 + 5 * smooth(seg(t, T_M0, T_M1)) ), MANC
    elif t < T_R0: sp, anc = henshin(6.0), MANC                         # 白目でびっくりするコマは使わない（作り手・2026-12-19）
    else:
        u = seg(t, T_R0, T_R1); d = u ** 1.6; x = (1 - d) ** 2 * X0 + 2 * d * (1 - d) * PM[0] + d * d * HOLE[0]; y = (1 - d) ** 2 * Y0 + 2 * d * (1 - d) * PM[1] + d * d * HOLE[1]
        sc = 1 - 0.5 * d ** 2.2; i = 8 + int(d * 17) % 4; al = 1 - seg(d, 0.93, 1.0)
    if sp is None: sp, anc = CE[i][:2], ANC[i]
    sx, sy = S(x, y)
    if al > 0:
        shadow(fr, sx, sy + 2 * Z, 46 * KS * Z * sc * 1.6, 7 * KS * Z * sc * 1.6, 0.3 * al, col=(150, 105, 125))
        put(fr, sp, sx, sy, KS * sc * Z, anchor=anc, alpha=al)
    # --- 雪 ---
    ov = fr.copy()
    for fx, fy, v, r, ph in FLK:
        yy = (fy + v * t) % BH; xx = fx + 9 * math.sin(t * 0.9 + ph); px, py = S(xx, yy)
        if -5 < px < W + 5 and -5 < py < H + 5: cv2.circle(ov, (int(px), int(py)), max(int(r * Z * 0.55), 1), (255, 250, 250), -1, cv2.LINE_AA)
    cv2.addWeighted(ov, 0.8, fr, 0.2, 0, fr)
    return fr
def mouse_frame(t): return S3.kuusou(field(t))

# ---- 部屋：影絵を2枚（月 → ネズミ） ----
SIL3 = S2._sil(1477); SR = S2.SR
def room_img(e):
    fr = Z3.ON.copy(); x0c = Z3.CIR[0] - SR; y0 = Z3.CIR[1] - SR
    for sil, dx in ((S2.SIL2, -int(e * 2.1 * Z3.CIR[2])), (SIL3, int((1 - e) * 2.1 * Z3.CIR[2]))):
        x0 = x0c + dx; xa, xb = max(x0, 0), min(x0 + 2 * SR, Z3.IW)
        if xb <= xa: continue
        lay = np.zeros_like(fr); mk = np.zeros((Z3.IH, Z3.IW, 1), np.float32); lay[y0:y0 + 2 * SR, xa:xb] = sil[:, xa - x0:xb - x0]; mk[y0:y0 + 2 * SR, xa:xb] = 1
        k = Z3.CM * mk; fr = fr * (1 - k) + lay * k
    return fr
S2.room_img = room_img
MOON_END = S2.moon_frame(S2.T_END - 0.04); _IN0 = None
def frame(t):
    global _IN0
    if t < TA:
        e = 1 - smooth(seg(t, 0, TA)); return S2.room_shot(t, e, 0.0, MOON_END, 1 - smooth(seg(t, TA * 0.35, TA * 0.95)))
    if t < TA + TB: return S2.room_shot(t, 0.0, smooth(seg(t, TA + 0.05, TA + TB - 0.05)), MOON_END, 0)
    if t < T_IN:
        if _IN0 is None: _IN0 = mouse_frame(T_IN)
        u = t - TA - TB; return S2.room_shot(t, smooth(seg(u, 0, TP)), 1.0, _IN0, smooth(seg(u, 0.1, 0.75)))
    return mouse_frame(t)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/setsu3_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (255, 255, 255), 2)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else:
        def fmb(t):
            if t < T_IN: a = frame(t - 1 / 240).astype(np.uint16) + frame(t).astype(np.uint16) + frame(t + 1 / 240).astype(np.uint16); return (a // 3).astype(np.uint8)
            return frame(t)
        encode(fmb, int(T_END * FPS), out); print(out, T_END, LEAD)
