# sj15「干潟へ・バトンを受け取る鳥」（4-3。駅1：オオソリハシシギの頭）
# 言葉と画面
#   そこから海のほうへ目をやると        → 4-2 の湿地のオオジシギ。頭を右（海のほう）へ向ける → 画面がそちらへ流れて
#   潮の引いた干潟にくちばしの長い鳥が群れています → 朝の干潟。オオソリハシシギの群れ（歩く・泥をつつく・立つ。奥ほど小さい）
#   バトンを受け取るのはオオソリハシシギです → 手前の1羽に寄る（切り替え）。歩いて、つついて、顔を上げる
#   南半球に秋が近づく3月、この鳥は北へ向かいます → 群れがいっせいに飛び立つ。手前の1羽も
# 要確認：オオソリハシシギの絵は繁殖羽（赤茶）。3月のオーストラリアでは赤茶に変わりはじめるころ
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sj13 as D, sj14 as E, tsunagi as TS
from kumi import encode, put
from zenza3 import seg, smooth
W, H, FPS = 1920, 1080, 30
N = json.load(open('/tmp/narr_vv/sj15_yukkuri.json'))['all']; LEAD = 0.3
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.45
SP = D._mag(D.AI + 'sj15_sori.png'); SP.sort(key=lambda s: 0)                            # _mag は左から並べるだけなので、下で段を分ける
def _dan(path):
    t_ = cv2.imread(path).astype(np.float32); al = np.clip(1 - (np.minimum(t_[..., 0], t_[..., 2]) - t_[..., 1]) / 110.0, 0, 1); m = (al > 0.5).astype(np.uint8)
    n, l, st, c = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((15, 15), np.uint8))); hh = t_.shape[0]
    bx = sorted([tuple(int(v) for v in st[i][:4]) for i in range(1, n) if st[i][4] > 6000], key=lambda r: (r[1] + r[3] / 2 > hh / 2, r[0]))
    col = np.clip((t_ - (1 - al[..., None]) * np.array((255, 0, 255), np.float32)) / np.maximum(al[..., None], 0.3), 0, 255).astype(np.uint8)
    return [(col[y:y + h, x:x + w].copy(), cv2.GaussianBlur(al[y:y + h, x:x + w], (0, 0), 0.7)) for x, y, w, h in bx]
SP = _dan(D.AI + 'sj15_sori.png'); assert len(SP) == 8, len(SP)
TATSU, ARUKU, TSUTSUKU, TOBU = SP[0], SP[1:3], SP[3], SP[4:8]; FT = [D.TR.ashi(x) for x in SP[:4]]; HB = [D.TR.hashi(x) for x in TOBU]; HORD = [0, 1, 2, 3, 2, 1]
HG = cv2.resize(cv2.imread(D.AI + 'sj15_higata.png'), (W, H), interpolation=cv2.INTER_CUBIC)
T_PAN, T_YORI, T_TATSU = 0.75, M['オオソリハシシギ'] - 0.15, M['3月'] + 0.25
# 作り手・12月22日（夜）「遠いところにいる鳥はただ小さくしただけ。手抜きしてる。もっと完成度を上げるためにできることあるでしょ」
#   ・奥ほど数が多く、かたまって見える（手前 6羽・中 12羽・奥 26羽）／・奥の鳥は朝のもやで色がうすく青っぽくなり、細かい模様は見えなくなる（少しぼかす）
#   ・向きは左右まちまち／・ぬれた泥に姿が映る（逆さの影）／・足もとに影／・奥では、別の小さな群れが低く飛んで移っていく
_r = np.random.RandomState(8); MURE = []
for y0, y1, n in ((640, 700, 26), (700, 820, 12), (830, 1010, 6)):
    for _ in range(n): MURE.append((_r.uniform(60, 1880), _r.uniform(y0, y1), _r.uniform(0, 6.28), _r.choice([0, 0, 1, 2]), _r.uniform(0, 0.9), _r.rand() < 0.45))
MURE.sort(key=lambda b: b[1]); HERO = (1010.0, 930.0); MOYA = np.array((226, 206, 196), np.float32)
def _oku(sp, d):                                                                         # d：0＝手前 〜 1＝いちばん奥。もやの色に寄せて、少しぼかす
    if d <= 0.05: return sp
    o = np.clip(sp[0].astype(np.float32) * (1 - 0.55 * d) + MOYA * 0.55 * d, 0, 255).astype(np.uint8)
    if d > 0.5: o = cv2.GaussianBlur(o, (0, 0), 1.2 + 1.5 * d)
    return (o, sp[1])
_OKU = {}
def oku(sp, d, key):
    k = (key, int(d * 4)); 
    if k not in _OKU: _OKU[k] = _oku(sp, int(d * 4) / 4.0)
    return _OKU[k]
def tori(im, x, y, sc, t, ph, kind, tk, d=0.0, gyaku=False, utsuri=True):
    """kind 0＝歩いてはつつく・1＝立って見回す・2＝つつきつづける。tk＝飛び立つまでの秒（負なら地上）。d＝奥行き・gyaku＝右向き"""
    def oku_put(sp, key, xx, yy, an, **kw):
        s2 = oku(sp, d, key); a2 = an
        if gyaku: s2 = (s2[0][:, ::-1], s2[1][:, ::-1]); a2 = (s2[0].shape[1] - an[0], an[1])
        if utsuri and tk < 0:                                                            # 泥に映る姿（逆さ・うすく）と、足もとの影
            cv2.ellipse(im, (int(xx), int(yy + 2 * sc)), (int(60 * sc), max(int(7 * sc), 1)), 0, 0, 360, (96, 104, 138), -1, cv2.LINE_AA)
            put(im, (s2[0][::-1], s2[1][::-1] * 0.22), xx, yy + 2 * sc, sc, anchor=(a2[0], s2[0].shape[0] - a2[1]), sy=0.7)
        put(im, s2, xx, yy, sc, anchor=a2, **kw)
    if tk >= 0:
        # 飛び立ち（作り手・12月22日（夜）「ここの離陸の飛行もひどい」→ 一定の角度ですべるように上がっていたのをやめた）：
        #   ①0.12秒 身をかがめる ②足でけって、深い打ちおろしを速く（1秒9回）、急な角度（約40度）で上がる ③1秒ほどで角度がゆるみ（約12度）、羽ばたきも1秒6回へ。だんだん速くなる
        if tk < 0.12: oku_put(TATSU, 'ta', x, y + 6 * sc, FT[0], sy=0.9); return
        u = tk - 0.12; hz = 9.0 - 3.0 * smooth(min(u / 1.0, 1)); p = (u * hz + ph * 0.3) % 1.0; k = HORD[int(p * 6)]; ang = math.radians(40 - 28 * smooth(min(u / 1.1, 1)))
        dist = (2.2 * u + 2.6 * u * u) * 520 * sc; dx = dist * math.cos(ang) * (1 if gyaku else -1); dy = (2.2 * u * math.sin(math.radians(40)) + 1.0 * u * u * math.sin(math.radians(16))) * 520 * sc
        s2 = oku(TOBU[k], d, 'to%d' % k); an = HB[k]
        if gyaku: s2 = (s2[0][:, ::-1], s2[1][:, ::-1]); an = (s2[0].shape[1] - an[0], an[1])
        put(im, s2, x + (-120 if not gyaku else 120) * sc + dx, y - 250 * sc - dy - 14 * sc * math.sin(2 * math.pi * p), sc, anchor=an, rot=(1 if not gyaku else -1) * math.degrees(ang) * 0.55); return
    c = (t * 0.55 + ph) % 3.0
    if kind == 1: oku_put(TATSU, 'ta', x, y, FT[0], sy=1 + 0.012 * math.sin(t * 4 + ph)); return
    if kind == 2 or c > 1.9: oku_put(TSUTSUKU, 'ts', x, y, FT[3], rot=2.5 * math.sin(t * 11 + ph)); return
    k = int(t * 4.5 + ph) % 2; oku_put(ARUKU[k], 'ar%d' % k, x + (42 if gyaku else -42) * sc * (c if c < 1.9 else 1.9), y - 3 * sc * abs(math.sin(t * 14 + ph)), FT[1 + k])
def higata(t, yori=False):
    im = HG.copy(); z = 1.9
    if yori: im = cv2.warpAffine(im, np.float32([[z, 0, W / 2 - (HERO[0] - 120) * z], [0, z, H * 0.62 - (HERO[1] - 150) * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    for j in range(7):                                                                   # 奥を低く飛んで移っていく小さな群れ
        fx = 2100 - 260 * t - 34 * j - 12 * (j % 2); fy = 600 - 8 * (j % 3) + 5 * math.sin(t * 2 + j); k = HORD[int(((t * 6.5 + j * 0.23) % 1.0) * 6)]; s2 = oku(TOBU[k], 1.0, 'to%d' % k); sc = 0.085
        if yori: fx, fy, sc = (fx - (HERO[0] - 120)) * z + W / 2, (fy - (HERO[1] - 150)) * z + H * 0.62, sc * z
        if -100 < fx < W + 100: put(im, s2, fx, fy, sc, anchor=HB[k])
    for x, y, ph, kind, dl, gy in MURE:
        f = (y - 640) / 370.0; sc = 0.13 + 0.45 * f ** 1.3; tk = t - T_TATSU - dl * 0.7 - 0.5 * (1 - f); d = 1 - f                    # 手前から順に飛び立つ
        if yori: x, y, sc = (x - (HERO[0] - 120)) * z + W / 2, (y - (HERO[1] - 150)) * z + H * 0.62, sc * z
        if -300 < x < W + 300: tori(im, x, y, sc, t, ph, kind, tk, d=d, gyaku=gy and tk < 0, utsuri=not yori or f > 0.4)
    hx, hy, hs = (W / 2 + 120 * 1.9, H * 0.62 + 150 * 1.9, 0.62 * 1.9) if yori else (HERO[0], HERO[1], 0.62)
    tori(im, hx, hy, hs, t, 0.4, 0 if t < T_TATSU - 0.6 else 1, t - T_TATSU - 1.0)      # 主役：歩いて、つついて、顔を上げて、飛び立つ
    return im
def frame(t):
    # 作り手・12月22日（夜）「海の方に目を向けると…じゃない。この鳥がさらに動いた先に次の鳥がいるかんじに」→ 湿地のオオジシギが飛び立ち、左へ低く飛ぶ。画面がそれを追うと、干潟と群れが見えてくる。オオジシギはそのまま奥へ
    #   （歩かせる案は、1画面ぶん進むのに足が1秒18回まわる計算になるのでやめた）。語り「この鳥が飛んでいく先、潮の引いた干潟には…」（こちらの案）
    PAN = 1.7
    if t < T_PAN + PAN + 0.7:
        fr = E.WET.copy(); x0, y0 = E.LAND[0] - 150, E.LAND[1]; T0 = 0.25; lv = np.array((0.95, 0.97, 1.0), np.float32)
        if t >= T_PAN:
            v = smooth(seg(t, T_PAN, T_PAN + PAN)); fr = TS.yoko(fr, higata(t), v, hidari=True, haba=760)   # 湿地と干潟のつぎ目は 760px かけてなじませる（前は2枚の絵がまっすぐな線でつながっていた）
            if v >= 1 and t >= T_PAN + PAN + 0.55: return higata(t, yori=False)
        if t < T0: put(fr, E.TATSU[0], x0, y0, E.SW, anchor=E.TA_[0])
        elif t < T0 + 0.22: put(fr, E.TATSU[3], x0, y0, E.SW, anchor=E.TA_[3])                 # かがむ
        else:
            u = t - T0 - 0.22; far = smooth(seg(t, T_PAN + 0.5, T_PAN + PAN + 0.5))               # 画面の中では左上へ。干潟に入ったら、奥へ小さくなっていく
            bx = x0 - 150 - 260 * (1 - math.exp(-u * 2.2)) - 500 * far; by = y0 - 215 - 250 * (1 - math.exp(-u * 3.0)) + 60 * far
            E.tobu(fr, t, bx, by, E.SW * (1 - 0.62 * far), lv, hz=8.0 - 2.0 * seg(u, 0, 0.8), rot=18 - 14 * seg(u, 0, 0.8))
        return fr
    return higata(t, yori=(T_YORI <= t < T_TATSU - 0.2))
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj15_v.mp4'
    encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
