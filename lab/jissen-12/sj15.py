# sj15「干潟へ・バトンを受け取る鳥」（4-3。駅1：オオソリハシシギの頭）
# 言葉と画面
#   そこから海のほうへ目をやると        → 4-2 の湿地のオオジシギ。頭を右（海のほう）へ向ける → 画面がそちらへ流れて
#   潮の引いた干潟にくちばしの長い鳥が群れています → 朝の干潟。オオソリハシシギの群れ（歩く・泥をつつく・立つ。奥ほど小さい）
#   バトンを受け取るのはオオソリハシシギです → 手前の1羽に寄る（切り替え）。歩いて、つついて、顔を上げる
#   南半球に秋が近づく3月、この鳥は北へ向かいます → 群れがいっせいに飛び立つ。手前の1羽も
# 要確認：オオソリハシシギの絵は繁殖羽（赤茶）。3月のオーストラリアでは赤茶に変わりはじめるころ
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sj13 as D, sj14 as E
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
T_PAN, T_YORI, T_TATSU = M['目をやると'] - 0.2, M['バトン'] - 0.15, M['3月'] + 0.25
_r = np.random.RandomState(8)
MURE = sorted([(_r.uniform(120, 1850), y, _r.uniform(0, 6.28), _r.choice([0, 0, 1, 2]), _r.uniform(0, 0.9)) for y in np.linspace(640, 1010, 17)], key=lambda b: b[1])
HERO = (1010.0, 930.0)
def tori(im, x, y, sc, t, ph, kind, tk):
    """kind 0＝歩いてはつつく・1＝立って見回す・2＝つつきつづける。tk＝飛び立つまでの秒（負なら地上）"""
    if tk >= 0:                                                                          # 飛び立つ：1拍おいて、左上へ（だんだん速く）。脚は後ろへ
        p = (tk * 7.0 + ph) % 1.0; k = HORD[int(p * 6)]; d = (1.2 * tk + 1.0 * tk * tk) * 450 * sc
        put(im, TOBU[k], x - 120 * sc - d * 0.92, y - 330 * sc - d * 0.42 - 12 * sc * math.sin(2 * math.pi * p), sc, anchor=HB[k], rot=16); return
    c = (t * 0.55 + ph) % 3.0
    if kind == 1: put(im, TATSU, x, y, sc, anchor=FT[0], sy=1 + 0.012 * math.sin(t * 4 + ph)); return
    if kind == 2 or c > 1.9:                                                             # つつく：頭を下げて、小きざみに上下
        put(im, TSUTSUKU, x, y, sc, anchor=FT[3], rot=2.5 * math.sin(t * 11 + ph)); return
    k = int(t * 4.5 + ph) % 2; put(im, ARUKU[k], x - 42 * sc * (c if c < 1.9 else 1.9), y - 3 * sc * abs(math.sin(t * 14 + ph)), sc, anchor=FT[1 + k])
def higata(t, yori=False):
    im = HG.copy()
    if yori: z = 1.9; im = cv2.warpAffine(im, np.float32([[z, 0, W / 2 - (HERO[0] - 120) * z], [0, z, H * 0.62 - (HERO[1] - 150) * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    for x, y, ph, kind, dl in MURE:
        sc = 0.16 + 0.42 * ((y - 640) / 370.0) ** 1.3; tk = t - T_TATSU - dl * 0.7
        if yori: z = 1.9; x, y, sc = (x - (HERO[0] - 120)) * z + W / 2, (y - (HERO[1] - 150)) * z + H * 0.62, sc * z
        if -300 < x < W + 300: tori(im, x, y, sc, t, ph, kind, tk)
    hx, hy, hs = (W / 2 + 120 * 1.9, H * 0.62 + 150 * 1.9, 0.62 * 1.9) if yori else (HERO[0], HERO[1], 0.62)
    tori(im, hx, hy, hs, t, 0.4, 0 if t < T_TATSU - 0.6 else 1, t - T_TATSU - 1.0)      # 主役：歩いて、つついて、顔を上げて、飛び立つ
    return im
def frame(t):
    if t < T_PAN + 0.6:                                                                  # 湿地のオオジシギが海のほうを見る → 画面が右へ流れて干潟へ
        fr = E.WET.copy(); k = 0 if t < T_PAN - 0.5 else 1
        sp = E.TATSU[k]; sp = (sp[0][:, ::-1], sp[1][:, ::-1]) if k == 0 else sp; ax = sp[0].shape[1] - E.TA_[k][0] if k == 0 else E.TA_[k][0]
        sp2 = E.TATSU[0]; put(fr, (sp2[0][:, ::-1], sp2[1][:, ::-1]) if k else sp2, E.LAND[0] - 150, E.LAND[1], E.SW, anchor=((sp2[0].shape[1] - E.TA_[0][0]) if k else E.TA_[0][0], E.TA_[0][1]))
        if t >= T_PAN:
            v = smooth(seg(t, T_PAN, T_PAN + 0.6)); dx = int(W * v); out = np.empty_like(fr); h2 = higata(t)
            if dx < W: out[:, :W - dx] = fr[:, dx:]
            out[:, W - dx:] = h2[:, :dx]; fr = out
        return fr
    return higata(t, yori=(T_YORI <= t < T_TATSU - 0.2))
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj15_v.mp4'
    encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
