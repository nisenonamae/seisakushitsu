# sj14「南の海へ」（4-2。4版。3版＝地面を引きのばすつなぎ、は sj14_v3.py。2版。1版＝地図で点が進むだけ、は sj14_v1.py）
# 作り手（2026-12-21・22）：飛んでいる姿を見せて、その間にその鳥の意外な事実・豆知識を解説し、着くときに「そろそろ着いたようです」で臨場感を出す。
#   見た目と動作は、もっと自然で洗練させる（作り込む。ただしリアルにはしない）
# 言葉と画面
#   8月、この鳥は南の海へ飛び立ちます                → 4-1 の夕方の草むらから飛び立つ
#   その先はほとんどが海で、降りて休める場所はありません → 海の上。鳥を横から追う。カメラが引いて、広い海に鳥が小さく
#   追跡されたある1羽は、飲まず食わずのまま6日間…    → 右に小さな地図（道すじが伸びる）。空が 夕 → 夜 → 朝 → 昼 と6回めぐる
#   ところでこの鳥の目は、頭のずいぶん後ろ寄りに…     → 鳥の顔に切り替え。目に輪 →「まわりを見張る」で、目から後ろへ広い扇
#   おや、そろそろ着いたようです                      → 引きに戻る。朝の水平線に陸が現れる
#   オーストラリアの東の湿地                          → 湿地。鳥が降りてくる（羽ばたきをゆるめ、体を起こして、ふわっと着地）
#   日本では空で雷のような音を…ここでは静かで目立たない → あたりを見回して、身を低くする
# 出典：Canon 野鳥写真図鑑（6日後にパプアニューギニア・約5800キロ・目の位置）。要確認：6日間飛んだ1羽が降りたのはパプアニューギニア（オーストラリアの手前）
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sj13 as D, sj08 as S8, tori as TR, tsunagi as TS
from kumi import encode, put
from zenza3 import seg, smooth
from sj01_v6 import catmull
W, H, FPS = 1920, 1080, 30
N = json.load(open('/tmp/narr_vv/sj14_yukkuri.json'))['all']; LEAD = 0.3
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.5
T_TOBU, T_UMI = M['飛び立ち'] - 0.1, M['その先は'] - 0.2
T_HIKU, T_TSUI, T_ME, T_OYA, T_WET = M['降りて'] - 0.2, M['6日後'] - 0.2, 1e9, M['水平線'] - 0.5, M['オーストラリア'] - 0.3   # 目の話（顔の寄り）はやめた
HANE, HA, TATSU, TA_ = D.HANE, D.HA, D.TATSU, D.TA_; HZ = 720
# ---- 空の色：0＝昼・0.25＝夕・0.5＝夜・0.75＝朝（上の色・下の色・鳥に当たる光）----
KEY = [((245, 200, 140), (250, 236, 216), (1.0, 1.0, 1.0)), ((150, 108, 150), (120, 172, 250), (0.72, 0.84, 1.0)),
       ((58, 24, 18), (112, 62, 44), (0.62, 0.46, 0.42)), ((206, 156, 150), (176, 208, 252), (0.86, 0.92, 1.0))]
def iro(ph):
    ph %= 1.0; i = int(ph * 4) % 4; f = smooth(ph * 4 - int(ph * 4)); a, b = KEY[i], KEY[(i + 1) % 4]
    return [np.array(a[k], np.float32) * (1 - f) + np.array(b[k], np.float32) * f for k in range(3)]
def phase(t): return float(np.interp(t, [T_UMI + 3.0, 14.0, 15.4, 16.9, T_WET + 0.2], [0.25, 5.90, 6.08, 6.80, 6.90]))   # 夕方に出て、6日後の昼にニューギニア → 1晩こえて、朝にオーストラリア
_r = np.random.RandomState(4)
HOSHI = [(int(_r.uniform(0, W)), int(_r.uniform(0, HZ - 40)), _r.choice([1, 1, 2])) for _ in range(140)]
KUMO = [(_r.uniform(0, 2600), _r.uniform(90, 560), _r.uniform(0.5, 1.5)) for _ in range(11)]; KUMO = [(x, max(y, 330 * s * (0.75 if n % 6 == 4 else 0.45) + 12 - 40 * s), s) for n, (x, y, s) in enumerate(KUMO)]   # 上のふちで切れない高さ（つなぎで、この上に空を続けるため）
NAMI = [(_r.uniform(0, 2200), _r.uniform(0.02, 1.0), _r.uniform(40, 150)) for _ in range(70)]
def kumo(im, x, y, s, col):
    for dx, dy, r in ((0, 0, 40), (62, -16, 54), (130, -4, 44), (188, 8, 30), (-54, 8, 28)): cv2.circle(im, (int(x + dx * s), int(y + dy * s)), int(r * s), col, -1, cv2.LINE_AA)
    cv2.ellipse(im, (int(x + 66 * s), int(y + 22 * s)), (int(150 * s), int(24 * s)), 0, 0, 360, col, -1, cv2.LINE_AA)
# ---- 海の面（作り手・12月25日「海の表現がチープすぎる」→ 下絵 4-2-3〜5 の OK）：線だけの波をやめて、うねりの帯を奥から手前へ重ねる ----
#   奥ほど帯が細く・低く・ゆっくり、手前ほど広く・高く・速い。帯の背に明るい面、手前の大きいうねりに白波。低い太陽・月の下に光の道
_ru = np.random.RandomState(21); NOBI = 15
UNERI = [((i / (NOBI - 1.0)) ** 1.75, _ru.uniform(0, 6.28), _ru.uniform(0, 6.28), _ru.uniform(0.85, 1.2)) for i in range(NOBI)]
SHIRO = [(_ru.uniform(0, 2600), _ru.randint(5, NOBI - 1), _ru.uniform(0.6, 1.3), _ru.uniform(0, 5)) for _ in range(26)]
MICHI = [(_ru.uniform(0, 1) ** 1.35, _ru.normal(0, 1), _ru.uniform(0.35, 1), _ru.uniform(0, 6.28)) for _ in range(120)]
_ux = np.arange(-16, W + 41, 8, dtype=np.float32)
def uneri_y(i, x, t):
    u, p1, p2, q = UNERI[i]; L = (150 + 900 * u) * q; v = 30 + 420 * u; am = 2 + 30 * u; X = (x - v * t) * 2 * math.pi / L
    s1 = 0.5 + 0.5 * np.sin(X + p1); return HZ + 3 + (H - HZ + 10) * u + am * 0.6 - am * (s1 ** 1.7 + 0.28 * np.sin(X * 2.3 + p2 + t * 0.8)) + 3 * u * math.sin(t * 1.3 + p2)      # 山はとがり気味・谷は平ら
def umi_men(im, t, top, bot, stop, sbot, dw, nw, ph, lv):
    lo = max(0.0, 1 - abs(((ph + 0.5) % 1.0) - 0.5) / 0.26) if dw > 0.5 else 0
    for i in range(NOBI):
        umi_mono(im, t, i, lv, dw); u = UNERI[i][0]; g = u ** 0.6; c = stop * (1 - g) + sbot * g; c = c * (1.0 + 0.055 * (-1) ** i) ; ys = uneri_y(i, _ux, t); P = np.stack([_ux, ys], 1)
        cv2.fillPoly(im, [np.int32(16 * np.vstack([P, [(W + 40, H + 60), (-20, H + 60)]]))], tuple(float(v) for v in np.clip(c, 0, 255)), cv2.LINE_AA, 4)
        th = 3 + 15 * u; sl = np.gradient(ys); k = np.clip(-sl * (1.4 - 0.9 * u) + 0.25, 0, 1); hc = np.clip(c * 0.80 + (bot * 0.5 + 255 * 0.5 * (0.35 + 0.65 * dw)) * 0.20 + 4, 0, 255)      # 光の当たる側の背だけ明るい
        cv2.fillPoly(im, [np.int32(16 * np.vstack([P, np.stack([_ux, ys + 1 + th * k], 1)[::-1]]))], tuple(float(v) for v in hc), cv2.LINE_AA, 4)
        wc = np.clip(c * 0.25 + 255 * 0.75 * (0.34 + 0.66 * dw) * np.array((1.0, 0.98, 0.95)), 0, 255)
        for x, li, s_, pp in SHIRO:                                                          # 白波：手前の帯の山の上で、立っては消える
            if li != i: continue
            a = math.sin(math.pi * (((t + pp) * 0.45) % 1.0)); xx = (x + (30 + 420 * u) * t) % (W + 500) - 250; ln = (26 + 92 * u) * s_ * a
            if ln < 8: continue
            xs = np.linspace(-1, 1, 13); yb = np.interp(xx + xs * ln, _ux, ys); h_ = (3 + 9 * u) * s_ * a * np.sqrt(np.clip(1 - xs * xs, 0, 1)); q_ = np.stack([xx + xs * ln, yb - h_ * 0.5], 1); r_ = np.stack([xx + xs * ln, yb + h_ * (0.5 + 0.45 * np.sin(xs * 9 + pp))], 1)[::-1]
            cv2.fillPoly(im, [np.int32(16 * np.vstack([q_, r_]))], tuple(float(v) for v in wc), cv2.LINE_AA, 4)
    for k0, c0 in ((0.0, (214, 242, 255)), (0.5, (226, 226, 220))):                          # 光の道
        w_ = ((ph - k0 + 0.5) % 1.0) - 0.5; lim = 0.27 if k0 == 0 else 0.225
        if abs(w_) >= lim: continue
        x0 = W * (0.5 - 1.75 * w_); st = 0.30 + 0.62 * min(abs(w_) / 0.22, 1) if k0 == 0 else 0.62
        lay = im.copy()
        for v, dx, wd, p in MICHI:
            y = HZ + 4 + v * (H - HZ - 14); br = (0.5 + 0.5 * math.sin(t * 5 + p)) ** 0.7; wd_ = (8 + 95 * v) * wd * br
            if wd_ > 3: cv2.ellipse(lay, (int((x0 + dx * (9 + 74 * v)) * 8), int(y * 8)), (int(wd_ * 8), int((1.3 + 4.6 * v) * 8)), 0, 0, 360, c0, -1, cv2.LINE_AA, 3)
        cv2.addWeighted(lay, st, im, 1 - st, 0, im)
KUMO_DX = 0.0
AI = '/home/claude/notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/ai/'
def nuki(fn, midori=False):
    """1色の地（マゼンタ／緑）を抜く。ふちに残る地の色も消す"""
    t_ = cv2.imread(AI + fn).astype(np.float32); b, g, r = t_[..., 0], t_[..., 1], t_[..., 2]
    if midori: k = g - np.maximum(r, b); a = np.clip(1 - k / 110.0, 0, 1)
    else: k = np.minimum(r, b) - g; a = np.clip(1 - (k - 14) / 150.0, 0, 1)
    ji = np.median(t_[4:40, 4:400].reshape(-1, 3), axis=0); o = np.clip((t_ - (1 - a[..., None]) * ji) / np.maximum(a[..., None], 0.25), 0, 255); o = np.where(a[..., None] < 0.97, np.maximum(o, 232), o) if midori else o; return o.astype(np.uint8), np.where(a < 0.04, 0, a).astype(np.float32)
def kiridashi(o, a, bx, pad=6): x, y, x1, y1 = bx; ys, xs = np.where(a[y:y1, x:x1] > 0.3); y0_, y1_, x0_, x1_ = max(y + ys.min() - pad, 0), y + ys.max() + pad, max(x + xs.min() - pad, 0), x + xs.max() + pad; return o[y0_:y1_, x0_:x1_], a[y0_:y1_, x0_:x1_]
_ko, _ka = nuki('sj14_kumo6.png', midori=True); KUMO6 = []
for _bx in ((0, 0, 570, 470), (572, 0, 1110, 470), (1130, 0, 1660, 470), (0, 480, 570, 930), (580, 480, 1090, 930), (1110, 480, 1660, 930)): _o, _a = kiridashi(_ko, _ka, _bx); KUMO6.append((_o, _a, _o.shape[1]))
_kc = {}
def KUMO_IRO(n, c):                                                 # 雲に、時刻の色を掛ける
    k = (n,) + tuple(int(v) // 3 for v in c)
    if k not in _kc:
        if len(_kc) > 60: _kc.clear()
        _kc[k] = np.clip(KUMO6[n][0].astype(np.float32) * (np.array(c, np.float32) / 255 * 1.04), 0, 255).astype(np.uint8)
    return _kc[k]
# ---- 海の上の物：サンゴの島2つ・漁船2せき（帯と帯のあいだに置くので、手前のうねりに足もとがかくれる）----
_so, _sa = nuki('sj14_shima_fune.png'); SHIMA = [kiridashi(_so, _sa, b_) for b_ in ((0, 150, 836, 420), (850, 150, 1660, 420))]; FUNE = [kiridashi(_so, _sa, b_, 1) for b_ in ((40, 520, 760, 900), (850, 500, 1660, 900))]
AKARI = [np.clip((o_[..., 1].astype(np.float32) - 150) / 60, 0, 1) * np.clip((o_[..., 2].astype(np.float32) - o_[..., 0] - 18) / 40, 0, 1) for o_, a_ in FUNE]
def umi_mono(im, t, i, lv, dw):
    if i == 10:
        for k, (o_, a_) in enumerate(SHIMA):                                                     # 南の海：島が左から来て、右へ過ぎていく
            u = t - (8.3, 10.6)[k]; x = -520 + 760 * u; sc = (0.92, 0.80)[k]
            if 0 < u < 4 and x < W + 500: put(im, (np.clip(o_.astype(np.float32) * np.clip(lv * 1.02, 0, 1.1), 0, 255).astype(np.uint8), a_), x, HZ + (196, 150)[k], sc, anchor=(o_.shape[1] / 2, o_.shape[0] * 0.55))
    if i in (3, 5):
        k = (3, 5).index(i); u = t - (6.0, 6.3)[k]; x = (430, 1500)[k] + (70, 110)[k] * u - 1400 * smooth(seg(t, 6.6, 6.0)) * 0; al = smooth(seg(u, 0, 0.35)) * (1 - smooth(seg(u, 2.6, 3.2)))
        if al <= 0: return
        o_, a_ = FUNE[k]; sc = (0.20, 0.34)[k]; q = AKARI[k][..., None]; yb = float(uneri_y(i, np.array([x], np.float32), t)[0]) + 14 * (0.6 + sc); c_ = o_.astype(np.float32); c_ = c_ * lv * 0.8 * (1 - q) + np.minimum(c_ * 1.12, 255) * q
        put(im, (np.clip(c_, 0, 255).astype(np.uint8), a_ * al), x, yb, sc, anchor=(o_.shape[1] / 2, o_.shape[0]), rot=1.2 * math.sin(t * 2 + k))
        if dw < 0.45:                                                                          # 夜：水に映る明かり
            for j in range(5): cv2.ellipse(im, (int(x + (-40 + 14 * math.sin(t * 6 + j * 2)) * sc * 4), int(yb + 7 + j * 7 * (0.6 + sc))), (int(max(26 - 4 * j, 6) * sc * 5), 2), 0, 0, 360, (150, 214, 238), -1, cv2.LINE_AA)
def umi(t, ph=None):
    ph = phase(t) if ph is None else ph; top, bot, lv = iro(ph); dw = 0.5 + 0.5 * math.cos(2 * math.pi * ph); nw = max(0.0, math.cos(2 * math.pi * (ph - 0.5)))
    stop, sbot = bot * 0.62 + np.array((176, 118, 30), np.float32) * 0.38 * (0.30 + 0.70 * dw), top * 0.34 + np.array((150, 78, 8), np.float32) * 0.66 * (0.26 + 0.74 * dw)     # 海の色：遠くは空の下のふちの色を映し、手前は深い青
    g1 = np.linspace(0, 1, HZ, dtype=np.float32)[:, None]; g2 = np.linspace(0, 1, H - HZ, dtype=np.float32)[:, None]
    col = np.vstack([top * (1 - g1) + bot * g1, stop * (1 - g2) + sbot * g2]).astype(np.uint8); im = np.repeat(col[:, None, :], W, axis=1)
    if nw > 0.05:                                                   # 星と月
        for x, y, r in HOSHI: cv2.circle(im, (x, y), int(r), tuple(int(v) for v in np.clip(col[y].astype(np.float32) + 150 * nw, 0, 255)), -1, cv2.LINE_AA)
    for k0, c0 in ((0.0, (210, 244, 255)), (0.5, (236, 240, 244))):  # 太陽（昼）と月（夜）：右から上って左へ沈む
        u = ((ph - k0 + 0.5) % 1.0) - 0.5
        if abs(u) < (0.27 if k0 == 0 else 0.225):                      # 日が沈むのと月がのぼるのを、同じ画面に並べない（空の反対側なので）
            x = W * (0.5 - 1.75 * u); y = HZ + 60 - 560 * math.cos(math.pi * u / 0.54); gl = im.copy(); cv2.circle(gl, (int(x), int(y)), 130, c0, -1, cv2.LINE_AA); im = cv2.addWeighted(im, 0.86, gl, 0.14, 0)
            cv2.circle(im, (int(x), int(y)), 58 if k0 == 0 else 50, c0, -1, cv2.LINE_AA)
            if k0:                                                  # 月はまるく。うすい模様を3つ
                for dx, dy, r in ((-16, -12, 13), (14, 6, 9), (-6, 20, 7)): cv2.circle(im, (int(x + dx), int(y + dy)), r, (212, 218, 226), -1, cv2.LINE_AA)
    im[HZ:] = np.repeat(col[HZ:, None, :], W, axis=1)               # 太陽・月は水平線の下にかくれる
    ccol = tuple(int(v) for v in np.clip(bot * 0.34 + 255 * 0.66 * (0.42 + 0.58 * dw), 0, 255))
    for n_, (x, y, s) in enumerate(KUMO):                              # 雲：大きい（近い）ほど速く流れる
        o_, a_, w0 = KUMO6[n_ % 6]; sc_ = 340 * s / w0; X_ = (x + (26 + 60 * s) * t + KUMO_DX * (0.5 + 0.5 * s)) % 2900 - 450; put(im, (KUMO_IRO(n_ % 6, ccol), a_), X_, y + 40 * s, sc_, anchor=(w0 / 2, o_.shape[0]))
    umi_men(im, t, top, bot, stop, sbot, dw, nw, ph, lv)
    return im, lv, col
def hikari(sp, lv): return (np.clip(sp[0].astype(np.float32) * lv, 0, 255).astype(np.uint8), sp[1])
def tobu(im, t, bx, by, sc, lv, hz=5.5, rot=0.0):                   # 羽ばたいて飛ぶ鳥（くちばしの先が bx,by）。打ちおろしで体が少し上がる
    p = (t * hz) % 1.0; k = int(p * 8) % 8
    put(im, hikari(HANE[k], lv), bx, by - 9 * sc * math.sin(2 * math.pi * (p - 0.3)) + 10 * sc * math.sin(t * 0.9), sc, anchor=HA[k], rot=rot)
# ---- 小さな地図（道すじ）----
L0, L1, B0, B1, PD = 100.0, 180.0, -50.0, 56.0, 27.0; KX = S8.KX
def XY(lon, lat): return ((lon - L0) * PD * KX, (B1 - lat) * PD)
ART = S8.CE_.make(L0, L1, B0, B1, PD); (mx0, my0), (mx1, my1) = XY(118, 52), XY(168, -44); MS = 200.0 / (mx1 - mx0)
MINI = cv2.resize(ART[int(my0):int(my1), int(mx0):int(mx1)], None, fx=MS, fy=MS, interpolation=cv2.INTER_AREA)
RP = [((x - mx0) * MS, (y - my0) * MS) for x, y in catmull([XY(*p) for p in ((141.7, 42.7), (144, 30), (147, 12), (150, -4), (152, -20), (151.2, -32.5))], n=200)[0]]
def chizu(im, t):
    a = smooth(seg(t, T_TSUI, T_TSUI + 0.35)) * (1 - smooth(seg(t, T_WET - 1.1, T_WET - 0.8)))   # その場でふくらんで出て、着く前にその場で閉じる（横からすべらせない・景色と一緒に落とさない）
    if a <= 0: return im
    mh, mw = MINI.shape[:2]; x0, y0 = int(W - mw - 70), 90; lay = im.copy(); m = MINI.copy()
    i = max(int(seg(t, T_UMI, T_WET) * (len(RP) - 1)), 1); pts = np.array(RP[:i + 1], np.int32)
    cv2.polylines(m, [pts], False, (255, 255, 255), 7, cv2.LINE_AA); cv2.polylines(m, [pts], False, (80, 92, 226), 4, cv2.LINE_AA)
    cv2.circle(m, tuple(pts[-1]), 8, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(m, tuple(pts[-1]), 5, (95, 80, 210), -1, cv2.LINE_AA)
    cv2.rectangle(lay, (x0 - 7, y0 - 7), (x0 + mw + 7, y0 + mh + 7), (250, 246, 240), -1, cv2.LINE_AA); lay[y0:y0 + mh, x0:x0 + mw] = m
    return TS.pon(im, lay, (x0 - 7, y0 - 7, x0 + mw + 7, y0 + mh + 7), a)
RIKU = [(i * 60, 20 + 26 * math.sin(i * 0.7) + 14 * math.sin(i * 1.9)) for i in range(40)]
# ---- 牧草地 → 海岸 → 海（作り手・12月22日（夜）「飛び立ったあといきなり海だけど、今までの景色から海岸、そして海に至るみたいな感じにして」）----
#   飛び立った鳥を追ってカメラが上がると、下は夕方の牧草地（畑の区切り・林・遠くの丘）。鳥は左へ飛ぶので、陸は右へ流れていき、砂浜と波打ちぎわが左から入ってきて、海だけになる
T_RIKU = 3.0                                                        # 陸が見えている長さ（T_UMI から）
_rr = np.random.RandomState(9); HATAKE = [(_rr.uniform(0, 4200), _rr.uniform(0.05, 1.0), _rr.uniform(120, 420), _rr.randint(0, 3)) for _ in range(46)]; HAYASHI = [(_rr.uniform(0, 4200), _rr.uniform(0.0, 0.5), _rr.uniform(0.7, 1.5)) for _ in range(30)]
class Riku:
    """陸だけの層（ChatGPT）。h0＝絵の中の水平線の行。空と動く海の上に重ねる。海ぎわに、寄せては返す白い波を足す"""
    def __init__(s, fn, h0, nami=True):
        s.o, s.a = nuki(fn); s.h0 = h0; s.nami = nami; h, w = s.a.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); s.p = np.clip((yy - h0) / (h - h0), 0, 1)
        if nami: d = cv2.distanceTransform((s.a < 0.5).astype(np.uint8), cv2.DIST_L2, 5); s.u = d / (3 + 34 * s.p); s.fz = xx * 0.011 + yy * 0.006; s.zi = 0.10 * np.sin(xx * 0.09) + 0.07 * np.sin(xx * 0.23 + yy * 0.1); s.ok = (yy > h0 + 3) & (s.a < 0.5) & (s.u < 2.4)
    def oku(s, im, z, x0, t, lv, usu=0.0, sora=None):
        """z＝大きさ、x0＝絵の左のはしの画面 x。usu＝空気の色に染める量（遠いとき）"""
        M_ = np.float32([[z, 0, x0], [0, z, HZ - z * s.h0]]); a = cv2.warpAffine(s.a, M_, (W, H), flags=cv2.INTER_LINEAR); o = cv2.warpAffine(s.o, M_, (W, H), flags=cv2.INTER_LINEAR if z < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32) * lv
        if usu > 0: o = o * (1 - usu) + sora * usu
        f = im.astype(np.float32)
        if s.nami:
            k = 0.5 + 0.5 * np.sin(t * 1.5 + s.fz); v1 = np.abs(s.u - 0.15 - 0.75 * k - s.zi); v2 = np.abs(s.u - 1.55 - 0.4 * np.sin(t * 1.1 + s.fz * 1.7) - s.zi * 1.6); fo = (np.clip(1.5 - v1 / 0.13, 0, 1) * (0.62 + 0.30 * np.sin(s.fz * 5.1 + t * 0.7)) + np.clip(1.4 - v2 / 0.09, 0, 1) * np.clip(0.50 * np.sin(s.fz * 7.3 - t * 0.5) - 0.05, 0, 1)) * s.ok      # 波の線はとぎれとぎれに
            asa = np.where(s.ok & (s.u < 0.15 + 0.75 * k + s.zi), 0.34, 0).astype(np.float32)                                     # 波の内側：浅い水の明るい色
            fo, asa = (cv2.warpAffine(q_.astype(np.float32), M_, (W, H))[..., None] for q_ in (fo, asa)); f = f * (1 - asa) + np.array((196, 206, 190), np.float32) * lv * asa; f = f * (1 - fo) + np.array((250, 250, 248), np.float32) * np.clip(lv * 1.05, 0, 1.0) * fo
        a = a[..., None]; return np.clip(f * (1 - a) + o * a, 0, 255).astype(np.uint8)
YUU, GOU, NYU = Riku('sj14_yuufutsu.png', 316), Riku('sj14_goushuu.png', 326, nami=False), Riku('sj14_newguinea.png', 350)
def riku(im, t, lv):
    """下絵 4-2-1・2・6・7（作り手 OK・12月25日）。鳥は左へ飛ぶので、陸は左から来て右へ抜ける"""
    if t < T_UMI + 3.05:                                                                       # 勇払の湿原 → 川の口・砂浜 → 海。1枚の続いた絵
        u = t - T_UMI; z = 1.28; v = seg(u, 0.35, 3.0); x = -165 * z + 2240 * (0.35 * v + 0.65 * v * v)
        return YUU.oku(im, z, x, t, np.clip(lv * 0.25 + 0.75, 0, 1)) if x < W - 540 * z + 60 else im      # 絵がもう夕方の光なので、色はあまり重ねない
    if 12.4 < t < 16.4:                                                                        # ニューギニアの森と山
        z = 1.40; x = -1600 * z + (W + 1500 * z) * seg(t, 12.5, 16.2); return NYU.oku(im, z, x, t, lv)
    if t >= 16.1:                                                                              # オーストラリア：岬の先が左から見え、近づくにつれて大きく
        e = 1 - (1 - seg(t, 16.15, T_WET - 0.2)) ** 1.7; z = 0.74 + 0.50 * e; x = -1420 * z * (1 - e); return GOU.oku(im, z, x, t, np.clip(lv * 0.7 + 0.3, 0, 1.02), 0.42 * (1 - e), iro(phase(t))[1])
    return im
def umi_frame(t, tori=True):
    im, lv, col = umi(t); im = riku(im, t, lv)
    if T_ME <= t < T_OYA:                                           # 顔に切り替え：目は頭の後ろ寄り
        sc = 2.7; bx, by = 470, 600; ex, ey = bx + 118 * sc, by - 24 * sc - 6
        a = smooth(seg(t, M['まわりを'] - 0.5, M['まわりを'] + 0.3))
        if a > 0:                                                   # 目から後ろへ広がる、見張りの扇（上と下に2枚＝左右の目）
            lay = im.copy()
            for a0, a1 in ((-158, -8), (8, 158)): cv2.ellipse(lay, (int(ex), int(ey)), (int(900 * a), int(900 * a)), 0, a0, a1, (190, 240, 255), -1, cv2.LINE_AA)
            im = cv2.addWeighted(im, 1 - 0.22 * a, lay, 0.22 * a, 0)
        tobu(im, t, bx, by, sc, lv, hz=5.5)
        r = seg(t, M['頭の'] - 0.2, M['頭の'] + 0.5)
        if 0 < r < 1: cv2.circle(im, (int(ex), int(ey)), int(30 + 70 * r), (255, 255, 255), max(int(7 * (1 - r)), 1), cv2.LINE_AA)
        return im
    far = smooth(seg(t, T_HIKU, T_HIKU + 1.2)) * (1 - smooth(seg(t, T_TSUI + 2.6, T_TSUI + 3.8)))     # 引くと、広い海に鳥が小さく
    sc = 0.78 - 0.48 * far; dn = smooth(seg(t, T_OYA + 0.6, T_WET + 0.3))
    ta = smooth(seg(t, M['体の大きさ'] - 0.4, M['体の大きさ'])) * (1 - smooth(seg(t, M['そこから'] - 0.5, M['そこから'])))    # たとえの板が出ているあいだ、鳥は左へ寄る
    if tori: tobu(im, t, 900 - 180 * far - 330 * ta, 420 + 60 * far + 110 * dn, sc, lv, rot=-8 * dn)
    return chizu(im, t)
# ---- 湿地に降りる ----
# 海辺は1枚の続いた絵（ai/sj14_umibe.png：右が湿地、左へ行くほど草が減って干潟。作り手・12月22日（夜）「この間を全く自然につくることはできないんかな」→ 湿地と干潟を別々の2枚にしていたのをやめた）。
#   4-2 の着陸も 4-3 の干潟も、この絵の中でカメラ（まん中 cx,cy と寄り z。絵の全体を画面いっぱいにしたときの座標）を動かして見せる
PANO = cv2.imread(D.AI + 'sj14_umibe.png'); PS = W / PANO.shape[1]
def umibe(cx, cy, z):
    z = max(z, 1.0); cx = min(max(cx, W / 2 / z), W - W / 2 / z); cy = min(max(cy, H / 2 / z), PANO.shape[0] * PS - H / 2 / z); k = PS * z
    return cv2.warpAffine(PANO, np.float32([[k, 0, W / 2 - cx * z], [0, k, H / 2 - cy * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), (lambda x, y: ((x - cx) * z + W / 2, (y - cy) * z + H / 2))
WCAM = (1420.0, 640.0, 1.88); WET, _wp = umibe(*WCAM); LANDW = (1372.0, 772.0); LAND = _wp(*LANDW); SW = 0.9; YA_WET = 300   # 湿地の寄り・降りる所（泥の岸）・手前が始まる行
T_ORI, T_CHAKU = T_WET + 0.45, T_WET + 1.5   # 作り手・12月22日（夜）「着陸する時、速度が遅いかも」→ 降りてくる時間を 2.7秒 → 1.05秒に（この寄りだと体 30センチ＝約300px。入りは秒速4メートルほど、着く直前は1メートルほど）
def shicchi(t):
    """着陸（作り手 2026-12-22「着陸のアニメーションがない」）：①つばさを広げたまま、すべるように降りてくる ②体を起こして、強く羽ばたいてブレーキ
       ③足から着いて、体が沈む ④2歩、小走りして止まる ⑤つばさをたたみ直して（体をふるわせて）立つ → 見回す"""
    im = WET.copy(); lv = np.array((0.95, 0.97, 1.0), np.float32)
    if t < T_ORI: return im
    if t < T_CHAKU:
        u = seg(t, T_ORI, T_CHAKU); e = 1 - (1 - u) ** 2.0
        x = 2150 + (LAND[0] + 40 - 2150) * e; y = 150 + (LAND[1] - 215 - 150) * e ** 1.15 - 46 * math.sin(math.pi * min(u / 0.9, 1)) * u   # 終わりにふわっと浮く
        br = smooth(seg(u, 0.5, 0.72)); rot = 26 * br                                       # 体を起こす
        if u < 0.5: k = 3 if int(t * 3) % 5 else 2; put(im, hikari(HANE[k], lv), x, y + 5 * math.sin(t * 3), SW, anchor=HA[k], rot=-6)   # すべる：つばさは水平のまま
        else: tobu(im, t, x, y, SW, lv, hz=9.0 - 3.0 * seg(u, 0.5, 1.0), rot=rot)                                              # ブレーキの羽ばたき
        return im
    w = t - T_CHAKU; run = smooth(seg(w, 0.12, 0.62)); step = abs(math.sin(2 * math.pi * 4 * w)) if 0.12 < w < 0.62 else 0
    k = 3 if w < 0.14 else (0 if w < 1.5 else (1 if w < 2.6 else (0 if w < 3.6 else (2 if w < 4.3 else 0))))
    sq = 1 - 0.22 * math.exp(-w * 8) * math.cos(w * 20); fur = 0.05 * math.exp(-(w - 0.9) ** 2 / 0.02) * math.sin(w * 60)   # 沈んで戻る／つばさをたたみ直すふるえ
    if 0.14 <= w < 0.62: D.aruku_tori(im, LAND[0] - 150 * run, LAND[1], SW, 150 * run / (D.ARU_C * SW)); return im      # 着いた勢いで2歩（足を動かす）
    put(im, hikari(TATSU[k], lv), LAND[0] - 150 * run, LAND[1], SW, anchor=TA_[k], sx=(2 - sq) * (1 + fur) * (1 + 0.006 * math.sin(t * 6.5)), sy=sq)
    return im
# ---- たとえ：人が地球をほとんど一周（作り手・12月22日（夜）「いい例えだからアニメーションにしてほしい。右半分が例のアニメーションになる感じ」）----
#   右半分に暗い板。丸い地球のふちを、小さな人（顔なし）が歩いて回る。歩いた所に線が残り、一周の少し手前（82%）で止まる。計算：5800km ÷ 体 0.3m ≒ 1930万体ぶん → 身長 1.7m の人なら約3万3000km。地球一周は約4万km（要確認：体の長さで比べた、たとえの計算）
T_A0, T_A1 = M['体の大きさ'] - 0.2, M['そこから'] - 0.25; GC, GR = (1440, 560), 215
def _hito(im, cx, cy, ang, h, ph, col=(236, 240, 244)):
    c, s_ = math.cos(ang), math.sin(ang); P = lambda lx, ly: (int(cx + lx * c - ly * s_), int(cy + lx * s_ + ly * c))     # ly＝足もとから上が負
    sw = math.sin(2 * math.pi * ph); th = max(int(h * 0.13), 3)
    for sg in (1, -1): cv2.line(im, P(0, -h * 0.45), P(sg * sw * h * 0.2, 0), col, th, cv2.LINE_AA)                          # 足
    cv2.line(im, P(0, -h * 0.45), P(0, -h * 0.78), col, int(th * 1.5), cv2.LINE_AA)                                          # 体
    for sg in (1, -1): cv2.line(im, P(0, -h * 0.72), P(-sg * sw * h * 0.17, -h * 0.42), col, max(th - 2, 2), cv2.LINE_AA)    # 腕
    cv2.circle(im, P(0, -h * 0.9), int(h * 0.11), col, -1, cv2.LINE_AA)
# 地球の絵（作り手・12月22日（夜）「たとえの地球が雑。多分claudeがつくってるでしょ」→ 丸にだ円をのせただけの絵をやめ、地図と同じ Natural Earth の陸の形を球にはりつける。まん中は 東経140度・北緯5度：日本からオーストラリアまでが見える向き）
def _chikyu():
    PDg = 6.0; A_ = S8.CE_.make(-180.0, 180.0, -84.0, 84.0, PDg); n = 2 * GR + 4; yy, xx = np.mgrid[0:n, 0:n].astype(np.float32); X = (xx - GR - 2) / GR; Y = -(yy - GR - 2) / GR; r2 = X * X + Y * Y; ins = r2 <= 1.0
    Z = np.sqrt(np.clip(1 - r2, 0, 1)); la0, lo0 = math.radians(5.0), math.radians(140.0)
    lat = np.arcsin(np.clip(Y * math.cos(la0) + Z * math.sin(la0), -1, 1)); lon = lo0 + np.arctan2(X, Z * math.cos(la0) - Y * math.sin(la0)); lon = (np.degrees(lon) + 180) % 360 - 180; lat = np.degrees(lat)
    mx = ((lon + 180) * PDg * S8.KX).astype(np.float32); my = ((84 - np.clip(lat, -83.9, 83.9)) * PDg).astype(np.float32); g = cv2.remap(A_, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    sh = (0.62 + 0.38 * Z) * (1 + 0.16 * np.clip(-X * 0.5 + Y * 0.6, -1, 1)); g = np.clip(g * sh[..., None] + 10, 0, 255).astype(np.uint8)        # 丸み：ふちが暗く、左上が明るい
    al = cv2.GaussianBlur((ins * 255).astype(np.uint8), (0, 0), 1.0)
    def pr(lo, la):
        la_, lo_ = math.radians(la), math.radians(lo) - lo0; x = math.cos(la_) * math.sin(lo_); y = math.cos(la0) * math.sin(la_) - math.sin(la0) * math.cos(la_) * math.cos(lo_); return (GR + 2 + x * GR, GR + 2 - y * GR)
    return g, al, pr
_GL, _GA, _GP = _chikyu(); _MICHI = [_GP(lo, la) for lo, la in ((141.7, 42.7), (143.5, 32), (145.5, 20), (147, 8), (147.2, -6))]
from PIL import Image, ImageDraw, ImageFont
import subprocess as _sp
_fn = ImageFont.truetype(_sp.run(['fc-match', '-f', '%{file}', 'Poppins:bold'], capture_output=True, text=True).stdout.strip(), 84); _ti = Image.new('L', (520, 120), 0); ImageDraw.Draw(_ti).text((260, 60), '5800 km', font=_fn, fill=255, anchor='mm'); KM5800 = np.asarray(_ti, np.float32) / 255
def tatoe(im, t):
    a = smooth(seg(t, T_A0, T_A0 + 0.4)) * (1 - smooth(seg(t, T_A1 - 0.35, T_A1)))
    if a <= 0: return im
    ox = 0; lay = im.copy(); x0, y0, x1, y1 = 1000, 50, 1880, 950
    cv2.rectangle(lay, (x0 + 30, y0), (x1 - 30, y1), (44, 30, 34), -1); cv2.rectangle(lay, (x0, y0 + 30), (x1, y1 - 30), (44, 30, 34), -1)
    for px, py in ((x0 + 30, y0 + 30), (x1 - 30, y0 + 30), (x0 + 30, y1 - 30), (x1 - 30, y1 - 30)): cv2.circle(lay, (px, py), 30, (44, 30, 34), -1, cv2.LINE_AA)
    cx, cy = GC[0] + ox, GC[1] + 70; g = smooth(seg(t, M['地球を'] - 1.3, T_A1 - 0.6)) * 0.82; gm = smooth(seg(t, T_A0 + 0.45, T_A0 + 1.3))    # 先に鳥の道すじ（5800 km）→ 次に人が歩く
    if 0 <= cx - GR - 2 and cx + GR + 2 <= W:
        roi = lay[cy - GR - 2:cy + GR + 2, cx - GR - 2:cx + GR + 2]; m = _GA[..., None].astype(np.float32) / 255; roi[:] = (roi * (1 - m) + _GL * m).astype(np.uint8)
        if gm > 0:                                                                      # 鳥が飛んだ道すじ（日本 → パプアニューギニア）と「5800 km」
            n = max(int(gm * 40), 1); pts = np.array([(cx - GR - 2 + x, cy - GR - 2 + y) for x, y in [(_MICHI[0][0] + (_MICHI[-1][0] - _MICHI[0][0]) * i / 40, np.interp(i / 40, np.linspace(0, 1, len(_MICHI)), [p[1] for p in _MICHI])) for i in range(n + 1)]], np.int32)
            cv2.polylines(lay, [pts], False, (255, 255, 255), 11, cv2.LINE_AA); cv2.polylines(lay, [pts], False, (80, 92, 226), 6, cv2.LINE_AA); cv2.circle(lay, tuple(pts[-1]), 10, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(lay, tuple(pts[-1]), 6, (95, 80, 210), -1, cv2.LINE_AA)
            ka = smooth(seg(gm, 0.5, 1.0)); ty, tx = 78, cx - 260
            if ka > 0 and 0 <= tx and tx + 520 <= W: roi = lay[ty:ty + 120, tx:tx + 520]; m = (KM5800 * ka)[..., None]; roi[:] = (roi * (1 - m) + np.array((214, 240, 250), np.float32) * m).astype(np.uint8)
        if g > 0: cv2.ellipse(lay, (cx, cy), (GR + 16, GR + 16), -90, 0, 360 * g, (80, 170, 255), 9, cv2.LINE_AA)                # 歩いた所（上から時計回り）
        cv2.ellipse(lay, (cx, cy), (GR + 16, GR + 16), -90, 360 * g, 360, (110, 96, 104), 3, cv2.LINE_AA)                        # 残り
        th = -math.pi / 2 + 2 * math.pi * g; _hito(lay, cx + (GR + 22) * math.cos(th), cy + (GR + 22) * math.sin(th), th + math.pi / 2, 112, g * 30)
    return TS.pon(im, lay, (1000, 50, 1880, 950), a)                                   # 横からすべらせず、その場でふくらんで出る
# ---- つなぎ（作り手・12月25日「前の場面が上下に引き伸ばされて切り替わるのは辞めて。カメラを動かすって感じだけで」「到着するときも引っ張られてたのが戻る表現いらない」）----
#   絵はのばさない・透かさない。鳥を画面に入れたまま、カメラの向きだけが動く：地面が下へ出ていく → 空だけ → 次の地面が下から見えてくる
#   空は1つながり：地面の絵のいちばん上の色から、次の空のいちばん上の色へ、なだらかに続ける
def sageru(im, d):
    """景色 im が d だけ下にある（カメラが上を向いている）。上には同じ空が続く"""
    d = int(round(d))
    if d <= 0: return im
    out = np.empty_like(im); out[:min(d, H)] = im[0].mean(0).astype(np.uint8)
    if d < H: out[d:] = im[:H - d]
    return out
def tsunagu(oku, jimen, d, boke=520):
    """oku＝奥に見えている次の空。jimen＝地面の絵（空つき）が d だけ下にある所"""
    d = int(round(d))
    if d >= H + boke: return oku
    c0 = jimen[0].astype(np.float32).mean(0); a = np.clip((np.arange(H, dtype=np.float32) - (d - boke)) / boke, 0, 1) if d > 0 else np.ones(H, np.float32); a = (a * a * (3 - 2 * a))[:, None, None]
    out = (oku * (1 - a) + c0 * a).astype(np.uint8)
    if d < H:
        n = max(d, 0); out[n:] = jimen[:H - n]; g = min(n, 160, H - n)
        if g > 1: u = np.linspace(0, 1, g, dtype=np.float32)[:, None, None]; out[n:n + g] = (jimen[:g] * u + c0 * (1 - u)).astype(np.uint8)      # 絵の上のふちと空の、つぎ目をなじませる
    return out
T_P0, T_P1, T_P2 = T_TOBU, T_TOBU + 1.0, T_TOBU + 1.75                                     # 飛び出す → 空だけ → 前を向く
# 飛び立ち（作り手・12月25日「飛び立ちが変すぎる。なぜなら真上に飛んでいるから」）：前の版は鳥を画面の同じ所に置いて景色を真下へ流したので、真上に上がって見えた。
#   直し：鳥は斜め前（左上・約33度）へ、1秒で体7.5こぶん飛び出す。カメラは少し遅れて追う＝はじめは鳥が画面の左へ走り、そのあと追いつく。草は鳥と逆の右下へ、手前ほど速く流れる
FX, FY_ = 0.84, 0.54
def susunda(w): return 410 * (4.5 * w + 3.0 * w * w)                                       # 飛び出してからの道のり（体の長さ 410px）
def tori_xy(w):
    """画面の中の鳥：左上へ走る → カメラが追いつくと、ゆっくり右へ下がって、いつもの場所（900, 420）へ"""
    a = 1 - (1 - min(w / 0.42, 1)) ** 2; b = smooth(min(max((w - 0.25) / 1.5, 0), 1)); x0, y0 = D.BIRDX - 200, 968 - 230
    return x0 - 400 * a + (900 - x0 + 400) * b, y0 - 260 * a + (420 - y0 + 260) * b
def kusa_pan(t, pan):
    """草むら（鳥なし）を、カメラが左へ pan だけ動いて見た絵。層ごとに動く速さが違う"""
    c = D.CAM1 - pan; ix = int(np.clip(200 + c * 0.04, 0, D._bg.shape[1] - W)); im = D._bg[:, ix:ix + W].copy(); D.kusa_layer(im, 0, c, t); D.kusa_layer(im, 1, c, t); D.kusa_layer(im, 1, c, t, fuchi=True); kx = D.BIRDX + 228 + pan * 0.62
    if kx < W + 80: cv2.ellipse(im, (int(kx), 1012), (46, 7), 0, 0, 360, (60, 80, 70), -1, cv2.LINE_AA); put(im, D.KAN, kx, 1010, 1.0, anchor=(38, 148))
    D.kusa_layer(im, 2, c, t); D.kusa_layer(im, 3, c, t); return im
def tobitatsu(t):
    global KUMO_DX
    w = t - T_TOBU; bx, by = tori_xy(w); s = susunda(min(w, 1.2)); pan = max(s * FX - (D.BIRDX - 200 - bx), 0); d = max(s * FY_ - (968 - 230 - by), 0)      # カメラの動き＝鳥が進んだ分 − 画面の中で動いた分
    dy = 620 * (1 - smooth(seg(t, T_P1 - 0.3, T_P2))); tm = max(t, T_UMI); KUMO_DX = -1000 * (1 - seg(t, T_P0, T_P2 + 0.4)) ** 2; im, lv, _ = umi(t); KUMO_DX = 0.0; oku = sageru(riku(im, tm, lv), dy)
    im = tsunagu(oku, kusa_pan(D.T_END + t, pan), d, boke=300) if d < H + 300 else oku
    sc = 1.25 + (0.78 - 1.25) * smooth(seg(t, T_P0 + 0.2, T_P2)); rot = 26 * (1 - smooth(seg(w, 0.5, 1.6)))
    p = 5.5 * w + 1.3 * (1 - math.exp(-w * 2.6)) + (5.5 * T_P2) % 1.0 - (5.5 * 1.75 + 1.3) % 1.0; k = int((p % 1.0) * 8) % 8                    # 飛び立ちは速く打ち、だんだん落ち着く
    put(im, hikari(HANE[k], lv), bx, by - 9 * sc * math.sin(2 * math.pi * (p - 0.3)) + 10 * sc * math.sin(t * 0.9), sc, anchor=HA[k], rot=rot); return im
T_Q0, T_Q1, T_Q2 = T_WET - 0.75, T_WET + 0.1, T_WET + 1.15                                  # 海が下へ → 空だけ → 湿地が下から
T_CHAKU = T_WET + 1.55
_ph = PANO.shape[0] * PS; _top = (WCAM[1] - H / 2 / WCAM[2]) * WCAM[2]                       # 着く画面の上に、まだ絵が続いている長さ（px）
def shicchi_d(d):
    """着く画面から d だけ上を向いた湿地（同じ1枚の絵の中。絵の上のはしより上は空が続く）"""
    k = PS * WCAM[2]; return cv2.warpAffine(PANO, np.float32([[k, 0, W / 2 - _wcx * WCAM[2]], [0, k, H / 2 - WCAM[1] * WCAM[2] + d]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
_wcx = min(max(WCAM[0], W / 2 / WCAM[2]), W - W / 2 / WCAM[2])
def oriru(t):
    dy = 700 * smooth(seg(t, T_Q0, T_Q1)); d = (H + _top + 420) * (1 - smooth(seg(t, T_Q0 + 0.25, T_Q2))); de = d - _top; lv = iro(phase(t))[2]; oku = sageru(umi_frame(t, False), dy)
    im = oku if de >= H + 520 else shicchi_d(d) if de <= -1 else tsunagu(oku, shicchi_d(_top), de)
    u = seg(t, T_Q0, T_CHAKU); e = smooth(u); yb = 530; x = 900 + 230 * math.sin(math.pi * min(e, 1)) * (1 - e) + (LAND[0] + 40 - 900) * e; y = yb - 60 * math.sin(math.pi * e) + (LAND[1] - 215 - yb) * e
    lv = lv * (1 - e) + np.array((0.95, 0.97, 1.0), np.float32) * e; sc = 0.78 + (SW - 0.78) * e; br = smooth(seg(u, 0.72, 0.88))
    if u < 0.25 or u > 0.72: p = t * (5.5 if u < 0.25 else 8.0); k = int((p % 1.0) * 8) % 8; bob = -9 * sc * math.sin(2 * math.pi * (p - 0.3))      # 羽ばたき → すべる → ブレーキ
    else: k = 3; bob = 5 * math.sin(t * 3)
    put(im, hikari(HANE[k], lv), x, y + bob, sc, anchor=HA[k], rot=-8 + 34 * br); return im
def frame(t):
    if T_A0 <= t < T_A1: return tatoe(umi_frame(t), t)
    if t < T_TOBU: return D.kusa(D.T_END + t, tobu=t - T_TOBU if t > T_TOBU - 0.12 else None)
    if t < T_P2: return tobitatsu(t)
    if t < T_Q0: return umi_frame(t)
    if t < T_CHAKU: return oriru(t)
    return shicchi(t)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj14_v.mp4'
    encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
