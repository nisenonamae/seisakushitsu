# コオバシギの部品と、浜の群れ（sj20〜sj23 で使う）
from dougu import *
import karada as K
SP = dan('sj20_kooba.png'); assert len(SP) == 8, len(SP); YASE, TATSU, TSUIBAMU, FUTO, TOBU = SP[0], SP[1], SP[2], SP[3], SP[4:]
FT = [TR.ashi(x) for x in SP[:4]]; HB = [TR.hashi(x) for x in TOBU]; HORD = [0, 1, 2, 3, 2, 1]
_r = np.random.RandomState(21); MURE = sorted([(_r.uniform(1230 - (y - 640) * 1.7, 1840), y, _r.uniform(0, 6.28), _r.uniform(0, 1)) for y in np.linspace(640, 1030, 22)], key=lambda b: b[1])
C = Chizu(-172.0, -30.0, -12.0, 74.0, 17.0); BAY = (-75.2, 39.1)
def tobu(im, x, y, sc, t, ph=0.0, hz=7.5, rot=0.0):
    p = (t * hz + ph) % 1.0; k = HORD[int(p * 6)]; put(im, TOBU[k], x, y - 8 * sc * math.sin(2 * math.pi * p), sc, anchor=HB[k], rot=rot)
def mure(im, t, n=22, futo=0.0, tatsu=None, usui=1.0):
    """浜でついばむ群れ。futo 0〜1＝太りぐあい。tatsu＝飛び立つ時刻（None なら飛ばない）"""
    for i, (x, y, ph, dl) in enumerate(MURE[:n] if n >= 22 else MURE[::max(22 // max(n, 1), 1)][:n]):
        sc = 0.2 + 0.42 * ((y - 640) / 390.0) ** 1.3
        if tatsu is not None and t > tatsu + dl * 0.9:
            u = t - tatsu - dl * 0.9; d = (1.5 * u + 1.2 * u * u) * 500 * sc; tobu(im, x - 80 * sc - d * 0.9, y - 230 * sc - d * 0.45, sc, t, ph, rot=14); continue
        c = (t * 0.7 + ph) % 2.4
        if c < 1.5: put(im, TSUIBAMU, x, y, sc, anchor=FT[2], rot=3 * math.sin(t * 13 + ph), sx=1 + 0.25 * futo)
        else: sp = FUTO if futo > 0.6 else (TATSU if futo > 0.15 else YASE); put(im, sp, x, y, sc, anchor=FT[3 if futo > 0.6 else (1 if futo > 0.15 else 0)])
