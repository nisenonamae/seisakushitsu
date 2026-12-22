# sj25「コウノトリ（帰らない鳥）」（4-13。駅3）
# コウノトリです → 草原のコウノトリに寄った画／春…ジブラルタル海峡に集まって → 地図：西アフリカ → 海峡。海峡の上で群れが輪をかいて上がる → スペインへ
# ところが近ごろ…冬を越すコウノトリが増えて → 地図のスペイン・ポルトガルに点が増える（1つ＝約500羽：2つ → 28こ）／理由はごみの埋立地 → ごみの山に立つ群れ
# 巣から50キロ近く → ごみの山から飛び立つ1羽／ずっと続いてきた旅を → ごみの山の群れ
# 要確認：点の数と場所は絵としての形
from dougu import *
M, T_END = narr('sj25')
KOU = Tori('sj25_kou.png'); SOU, GOMI = bg('sj24_sougen.png'), bg('sj25_gomi.png')
C = Chizu(-25.0, 25.0, 8.0, 52.0, 44.0); R = C.michi([(-10, 14), (-9, 24), (-6.5, 32), (-5.6, 35.9), (-5, 38.5), (-4, 40)]); GIB = C.XY(-5.6, 35.9)
_r = np.random.RandomState(5); TEN = [C.XY(_r.uniform(-9, -2), _r.uniform(37.2, 41.5)) for _ in range(28)]
T_MAP, T_TOKORO, T_GOMI = M['春、'] - 0.2, M['ところが'] - 0.2, M['理由は'] - 0.25
def sougen(t): im = SOU.copy(); KOU.aruku(im, 1150 - 30 * t, 960, 1.0, t); return im
def chizu(t):
    g = smooth(seg(t, T_MAP + 0.3, M['スペインへ'] + 0.8)); cx, cy = ou(R, min(g, 0.8)); im, P = C.view(cx, cy, 1.0)
    sen(im, P, R, g, dot=False); x0, y0 = P(GIB); a = seg(t, M['だから'], M['スペインへ'] + 0.3)
    if 0 < a < 1:                                                   # 海峡の上で輪をかいて上がる群れ
        for j in range(9): th = t * 1.6 + j * 0.7; r = 90 + 12 * j; KOU.tobu(im, x0 + r * math.cos(th), y0 - 40 - 6 * j + r * 0.45 * math.sin(th), 0.16 + 0.006 * j, t, ph=j * 0.3, hz=1.2, muki=1 if math.sin(th) > 0 else -1)
    n = 2 + int(26 * smooth(seg(t, M['1995年'], M['2014年'] + 1.2))) if t > T_TOKORO + 0.3 else 0
    for i, p in enumerate(TEN[:n]): x, y = P(p); SH.ten(im, x, y, 10)
    return im
_r2 = np.random.RandomState(9); MURE = sorted([(_r2.uniform(150, 1750), y, _r2.uniform(0, 6), _r2.choice([1, -1])) for y in np.linspace(640, 900, 12)], key=lambda b: b[1])
def gomi(t):
    im = GOMI.copy()
    for i, (x, y, ph, mk) in enumerate(MURE):
        sc = 0.3 + 0.5 * ((y - 640) / 260.0)
        if i == 7 and t > M['巣から'] - 0.3: KOU.tatsu_tobu(im, t, M['巣から'] - 0.3, (x, y), sc, muki=1, v=0.9); continue
        c = (t * 0.4 + ph) % 3; KOU.tatsu(im, x, y, sc, 3 if c > 2 else 0, mk, rot=2 * math.sin(t * 8 + ph) if c > 2 else 0)
    return im
def frame(t):
    if t < T_MAP + 0.35: return toke(sougen(t), chizu(t), smooth(seg(t, T_MAP, T_MAP + 0.35)))
    return toke(chizu(t), gomi(t), smooth(seg(t, T_GOMI, T_GOMI + 0.4)))
if __name__ == '__main__': run(frame, T_END, 'sj25')
