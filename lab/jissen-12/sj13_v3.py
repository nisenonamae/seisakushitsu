# sj13「オオジシギ・牧草地の鳥」（本編の1つめ。3版。2版は sj13_v2.py）
# 作り手（2026-12-21）：電柱を線でつなぐ／そのうちの1本にアップしていくと鳥が現れる／鳥は静止させない／電柱は現実に即して／飛び立ちはリアルに・飛んだら場面が変わる／春から夏へ自然な導入
# 言葉と画面
#   出発は北海道の牧草地                       → 春の牧草地の広い風景（3層。電線がつながっている）
#   春、電柱のてっぺんに物差しくらいの長さの鳥が → 道ぞいの電柱の1本へぐっと寄る → 電柱のてっぺん（現実どおりの木の電柱）に鳥。首を振る・鳴く。物差し
#   この鳥は空高く舞い上がると                 → かがんで、羽ばたいて飛び立つ（画面の外へ）→ 場面が変わる：空。鳥を追って上がる（雲が下へ流れる）
#   おばねを広げて一気に急降下し、風を切る大きな音 → 尾羽を扇に広げて落ちる（雲が上へ飛ぶ・音の弧）
#   夏のあいだは草原で子育てをし、その夏が終わるころになると → 同じ広い風景に戻る。同じ構図のまま、春の朝 → 夏の終わりの夕方へ移り変わる
#   草の中にもぐって、すっかり姿を見せなくなります → 夕方の草むら（鳥は見えない）
#   重さは200グラムほど。缶コーヒー1本と        → 右へ動くと草の中に鳥。横に缶
# 要確認：全長 約30センチ・缶の高さ 約10センチ。急降下の向き・高さは絵としての形。子育ては草原の巣で卵4つ（環境省 RDB 2026）
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sj12 as S12, sj11 as S11, tori as TR
from kumi import encode, put
from zenza3 import seg, smooth
W, H, FPS = 1920, 1080, 30
N = json.load(open('/tmp/narr_vv/sj13_yukkuri.json'))['all']; LEAD = 0.3
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.4
AI = S11.AI; K0 = W / 1672.0; KF = 1.14
_b = TR.kiru(AI + 'sj13_tori2.png'); HANE, TATSU = _b[:4], _b[4:]; HORD = [0, 1, 2, 3, 2, 1]; HA = [TR.hashi(x) for x in HANE]; TA_ = [TR.ashi(x) for x in TATSU]   # 羽ばたき4コマ／立つ：前を見る・振り向く・鳴く・かがむ
OTIRU = TR.kiru(AI + 'sj13_tori.png')[3]                                                # 尾羽を広げて急降下する姿
SCB = 200.0 / TATSU[0][0].shape[1]
# ---- 広い風景（春・夏の終わり。同じ構図）----
def _wide(fn):
    im = cv2.resize(cv2.imread(AI + fn), (int(W * KF), int(H * KF)), interpolation=cv2.INTER_CUBIC); return im
FK, FN = _wide('sj13_fukei.png'), _wide('sj13_fukei_natsu.png')
PL = [(912.5, 553), (1091.7, 576), (1187.5, 579), (1260, 569), (1326.7, 527), (1283.8, 519.6), (1250.8, 514)]   # 道ぞいの電柱の腕木の位置（もとの絵の座標）
def densen(im, col):                                                                     # 電柱どうしを電線でつなぐ（たるませる）
    P = [(x * K0 * KF, y * K0 * KF) for x, y in PL]; P = [(P[0][0] - 520, P[0][1] - 40)] + P
    for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
        d = math.hypot(x1 - x0, y1 - y0); sag = min(d * 0.05, 14); th = 1
        for dy in ((0, 4) if d > 90 else (0,)):
            pts = np.array([[x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + dy + sag * 4 * u * (1 - u)] for u in np.linspace(0, 1, 24)], np.int32); cv2.polylines(im, [pts], False, col, th, cv2.LINE_AA)
densen(FK, (96, 92, 104)); densen(FN, (84, 66, 92))
_t = cv2.imread(AI + 'sj13_temae.png').astype(np.float32); _al = np.clip(1 - (np.minimum(_t[..., 0], _t[..., 2]) - _t[..., 1]) / 120.0, 0, 1)
_col = np.clip((_t - (1 - _al[..., None]) * np.array((255, 0, 255), np.float32)) / np.maximum(_al[..., None], 0.25), 0, 255)
_sc = W * 1.3 / _t.shape[1]; TE = cv2.resize(_col, None, fx=_sc, fy=_sc, interpolation=cv2.INTER_CUBIC); TA = cv2.GaussianBlur(cv2.resize(_al, None, fx=_sc, fy=_sc, interpolation=cv2.INTER_CUBIC), (0, 0), 0.8)
TEN = np.clip(TE * np.array((0.45, 0.78, 0.86), np.float32) + np.array((10, 20, 40), np.float32), 0, 255)   # 夏の終わりの夕方の色の草
def kumo(im, x, y, s, a=0.92):
    if a <= 0.02 or x < -260 * s or x > W + 120 * s or y < -80 * s or y > H + 80 * s: return im
    lay = im.copy(); base = tuple(int(v) for v in im[int(min(max(y + 75 * s, 0), H - 1)), int(min(max(x, 0), W - 1))])
    for dx, dy, r in ((0, 0, 46), (58, -18, 60), (126, -6, 50), (182, 8, 36), (-52, 10, 32)): cv2.circle(lay, (int(x + dx * s), int(y + dy * s)), int(r * s), (246, 250, 255), -1, cv2.LINE_AA)
    cv2.rectangle(lay, (int(x - 90 * s), int(y + 16 * s)), (int(x + 224 * s), int(y + 62 * s)), base, -1)
    return cv2.addWeighted(im, 1 - a, lay, a, 0)
def fukei(t, px, kisetsu=0.0):
    x0 = int((FK.shape[1] - W) / 2 + px * 0.5); y0 = int((FK.shape[0] - H) * 0.55); im = FK[y0:y0 + H, x0:x0 + W]
    im = im.copy() if kisetsu <= 0 else cv2.addWeighted(im, 1 - kisetsu, FN[y0:y0 + H, x0:x0 + W], kisetsu, 0)
    for cx, cy, s, v in ((300, 150, 1.0, 16), (1050, 95, 0.7, 11), (1650, 210, 1.25, 20)): im = kumo(im, cx - v * t - px * 0.25, cy, s, 0.92 * (1 - kisetsu))
    th, tw = TE.shape[:2]; sx = int((tw - W) / 2 + px * 1.5); yy = H - th + 70; sh = 9 * math.sin(t * 1.7)
    Msh = np.float32([[1, -sh / th, sh - sx], [0, 1, 0]]); src = TE if kisetsu <= 0 else TE * (1 - kisetsu) + TEN * kisetsu
    col = cv2.warpAffine(src, Msh, (W, th), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); al = cv2.warpAffine(TA, Msh, (W, th), flags=cv2.INTER_LINEAR, borderValue=0)[..., None]
    y1 = min(yy + th, H); reg = im[yy:y1].astype(np.float32); im[yy:y1] = (reg * (1 - al[:y1 - yy]) + col[:y1 - yy] * al[:y1 - yy]).astype(np.uint8)
    return im, (PL[1][0] * K0 * KF - x0, PL[1][1] * K0 * KF - y0 - 14)                   # 絵と、寄っていく電柱のてっぺんの画面上の位置
# ---- 電柱のてっぺん（現実どおりの木の電柱：丸太・腕木・がいし・電線3本・支えの金具）----
DC = cv2.resize(cv2.imread(AI + 'sj13_denchu.png'), (W, H), interpolation=cv2.INTER_CUBIC); TOP = (1016 * K0 + 2, 313 * K0)
T_ZOOM, T_CU = M['春'] - 0.2, M['春'] + 0.5
T_KAG, T_TOBU, T_SORA = M['この鳥は'] + 0.25, M['舞い上がる'] - 0.3, M['おばね'] - 0.25
T_DV, T_MODORU = M['急降下'] - 0.2, M['夏のあいだ'] - 0.15
T_KUSA = M['草の中に'] - 0.25; T_FIND, T_CAN = M['重さは'] - 0.3, M['缶コーヒー'] - 0.1
POSE = [(T_CU, 0), (M['電柱の'] + 0.5, 1), (M['物差し'] + 0.55, 0), (M['止まって'] + 0.2, 2), (M['オオジシギ'] - 0.05, 0), (M['オオジシギ'] + 0.45, 2), (M['この鳥は'] - 0.2, 0), (T_KAG, 3)]   # 首を振る・鳴く・かがむ
ZC = 1.4; _AC = np.float32([[ZC, 0, W * 0.56 - TOP[0] * ZC], [0, ZC, H * 0.44 - TOP[1] * ZC]])
def denchu(t): return cv2.warpAffine(denchu0(t), _AC, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)   # 鳥がよく見えるように 1.4倍に切り出す
def denchu0(t):
    im = DC.copy()
    if t < T_TOBU:
        k = [p for tt, p in POSE if tt <= t][-1] if t >= POSE[0][0] else 0; tk = max([tt for tt, p in POSE if tt <= t], default=t)
        sq = 1 - 0.07 * math.exp(-(t - tk) * 14) * math.cos((t - tk) * 30)               # 姿を変えた瞬間に、体が少し沈んで戻る
        br = 1 + 0.012 * math.sin(t * 5.5); bob = 2.5 * math.sin(t * 2.3)                # 息・体のゆれ
        sp = TATSU[k]; put(im, sp, TOP[0] + 8, TOP[1] + 2 + bob * 0, SCB, anchor=TA_[k], sx=br, sy=sq * (2 - br), rot=1.2 * math.sin(t * 1.9))
        a = smooth(seg(t, M['物差し'] - 0.15, M['物差し'] + 0.2)) * (1 - seg(t, T_KAG - 0.3, T_KAG))
        if a > 0:                                                                        # 物差し（30センチ＝鳥の長さ）
            x0, y0 = TOP[0] - 112, TOP[1] - 215 - 40 * (1 - a); x1 = x0 + 200; lay = im.copy(); hh = 30
            cv2.rectangle(lay, (int(x0), int(y0)), (int(x1), int(y0) + hh), (206, 232, 246), -1, cv2.LINE_AA)
            for i in range(31):
                xx = int(x0 + 5 + (x1 - x0 - 10) * i / 30); cv2.line(lay, (xx, int(y0) + hh), (xx, int(y0) + hh - int(hh * (0.62 if i % 10 == 0 else 0.45 if i % 5 == 0 else 0.28))), (60, 70, 110), 2, cv2.LINE_AA)
            im = cv2.addWeighted(im, 1 - a, lay, a, 0)
    else:                                                                                # 飛び立つ：1拍沈んでから、強く羽ばたいて左上へ（だんだん速く）
        u = t - T_TOBU; p = (u * 9.0) % 1.0; k = HORD[int(p * 6)]
        x = TOP[0] - 60 - 260 * u - 900 * u * u; y = TOP[1] - 70 + 40 * math.sin(min(u * 6, math.pi)) * 0 - 420 * u - 700 * u * u + 14 * math.sin(2 * math.pi * p)
        put(im, HANE[k], x, y, SCB * 1.02, anchor=HA[k], rot=min(8 + 60 * u, 32))
    return im
# ---- 空（鳥を追って上がり、いっしょに落ちる）----
SKY = np.zeros((H, W, 3), np.uint8)
for y in range(H): g = y / (H - 1); SKY[y] = (250 - 12 * g, 208 + 26 * g, 156 + 80 * g)
KM = [((i * 577) % 2300 - 150, -2600 + i * 310 + (i * 131) % 170, 0.8 + (i * 37 % 10) / 9.0) for i in range(13)]
def sora(t):
    up = smooth(seg(t, T_SORA - 0.3, T_DV)); dn = seg(t, T_DV, T_MODORU) ** 1.5; alt = 1500 * up - 2300 * dn      # 画面が追う高さ（px）
    im = SKY.copy()
    for x, y, s in KM: im = kumo(im, x + 30 * t, y + alt + 1500, s)
    if t < T_DV:                                                                         # 上がる：羽ばたきながら左上へ。てっぺんで少し止まる
        p = ((t - T_SORA) * 8.0) % 1.0; k = HORD[int(p * 6)]; top = seg(t, T_DV - 0.3, T_DV)
        put(im, HANE[k], 1120 - 160 * up, 600 - 90 * up + 10 * math.sin(2 * math.pi * p), 0.62, anchor=HA[k], rot=30 * (1 - top))
    else:                                                                                # 落ちる：尾羽を扇に広げて
        u = t - T_DV; bx, by = 960 - 120 * dn + 5 * math.sin(u * 40), 450 + 160 * dn
        for i in range(9):                                                               # 流れる線（速さ）
            lx = (i * 263) % W; ly = (H + 300) - ((u * 2600 + i * 211) % (H + 600)); cv2.line(im, (lx, int(ly)), (lx + 60, int(ly - 150)), (255, 255, 255), 3, cv2.LINE_AA)
        for j in range(1, 5):                                                            # 尾羽の後ろに、音の弧
            ph = (u * 3.2 + j * 0.25) % 1.0; r = 190 + 170 * ph; lay = im.copy()
            cv2.ellipse(lay, (int(bx + 30), int(by - 40)), (int(r), int(r)), -55, -30, 30, (150, 96, 110), 8, cv2.LINE_AA); im = cv2.addWeighted(im, ph * 0.9 + 0.1, lay, (1 - ph) * 0.9, 0)
        put(im, OTIRU, bx, by, 0.95, rot=-12 + 3 * math.sin(u * 30))
    return im
def kusa(t):
    g = smooth(seg(t, T_FIND, T_FIND + 0.9)); z = S12.KZ0 + (1.3 - S12.KZ0) * g; cx = S12.KC0[0] + (1130 - S12.KC0[0]) * g; cy = S12.KC0[1] + (650 - S12.KC0[1]) * g
    c = seg(t, T_CAN, T_CAN + 0.3)
    if c <= 0: return S12.kusa_view(z, cx, cy)
    im = S12.KUSA.copy(); p = c + 0.2 * math.sin(c * math.pi); hh = int(285 * p); ww = 146; x0, yb = 560, 912; lay = im.copy()
    cv2.rectangle(lay, (x0, yb - hh), (x0 + ww, yb), (50, 74, 124), -1, cv2.LINE_AA); cv2.rectangle(lay, (x0 + int(ww * 0.62), yb - hh), (x0 + ww, yb), (40, 58, 100), -1)
    cv2.rectangle(lay, (x0, yb - int(hh * 0.62)), (x0 + ww, yb - int(hh * 0.36)), (190, 222, 240), -1); cv2.rectangle(lay, (x0 + int(ww * 0.62), yb - int(hh * 0.62)), (x0 + ww, yb - int(hh * 0.36)), (160, 196, 220), -1)
    cv2.rectangle(lay, (x0 - 3, yb - hh - 10), (x0 + ww + 3, yb - hh + 8), (200, 204, 210), -1, cv2.LINE_AA); cv2.rectangle(lay, (x0 - 3, yb - 12), (x0 + ww + 3, yb + 4), (170, 176, 184), -1, cv2.LINE_AA)
    return S12.kusa_view(z, cx, cy, cv2.addWeighted(im, 1 - min(c * 2, 1), lay, min(c * 2, 1), 0))
SIRO = np.full((H, W, 3), 255, np.uint8)
def frame(t):
    if t < T_CU:                                                                         # 広い風景 → 電柱の1本へ寄る
        fr, (qx, qy) = fukei(t, -70 + 140 * min(t, T_ZOOM) / T_ZOOM)
        if t < 0.35: k = seg(t, 0, 0.35); fr = cv2.addWeighted(SIRO, 1 - k, fr, k, 0)       # 飛びこんだ白い光が引くと、牧草地
        if t > T_ZOOM:
            v = seg(t, T_ZOOM, T_CU); z = 1 + 8 * v ** 2.2; fr = cv2.warpAffine(fr, np.float32([[z, 0, W / 2 - (W / 2 + (qx - W / 2) * min(v * 1.6, 1)) * z], [0, z, H / 2 - (H / 2 + (qy - H / 2) * min(v * 1.6, 1)) * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            k = smooth(seg(v, 0.45, 1.0))
            if k > 0:
                z2 = 1.35 - 0.35 * smooth(v); d = cv2.warpAffine(denchu(t), np.float32([[z2, 0, W * 0.56 * (1 - z2)], [0, z2, H * 0.44 * (1 - z2)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); fr = cv2.addWeighted(fr, 1 - k, d, k, 0)
        return fr
    if t < T_SORA: return denchu(t)
    if t < T_MODORU: return sora(t)
    if t < T_KUSA + 0.5:                                                                 # 同じ風景のまま、春の朝 → 夏の終わりの夕方
        u = t - T_MODORU; ks = smooth(seg(t, T_MODORU + 0.5, T_KUSA - 0.3)); fr, _ = fukei(t, 70 - 22 * u, ks)
        if t >= T_KUSA: k = smooth(seg(t, T_KUSA, T_KUSA + 0.5)); fr = cv2.addWeighted(fr, 1 - k, kusa(t), k, 0)
        return fr
    return kusa(t)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj13_v.mp4'
    encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
