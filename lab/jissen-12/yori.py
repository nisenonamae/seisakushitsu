# 「近くで見る」部品（作り手・12月24日の直接の指示「アマツバメの、虫を食べるときにちょっと近づいてリアル感があるのを、全種類の鳥でやりたい」）
# 使い方：Y = Yori('oosori')；Y.kaku(im, x, y, 大きさ, u, t)。u＝しぐさが始まってからの秒。x,y＝胴の基準の点（どのコマでも動かない所）
#   場面では、遠くの姿を寄せていき、同じ大きさになった所でこの近くの絵に入れかえる（手本は sj27.py の tabi。遠くの絵と近くの絵の体の長さと角度をそろえ、カメラが動いている間に入れかえる）。白もや・透かしは使わない
#   絵は ai/yori_<名前>.png（ChatGPT。2×2 の4コマ）。食べ方は調べて確かめた（記録.md「12月24日（夜・その5）」）
# 見本の動画：python3 yori.py /tmp/yori_mihon.mp4
from ryo_b import *
# 名前: (コマの順 [(コマ, 秒)…], 胴の基準の点（マスの中・0〜1）, 小さなゆれの種類)
SHIGUSA = {
    'oojishigi': ([(0, .55), (1, .10), (2, .07), (3, .07), (2, .07), (3, .07), (2, .07), (3, .07), (2, .07), (3, .07), (2, .07), (3, .07), (2, .07), (3, .07), (2, .07), (3, .07), (1, .12), (0, .4)], (.50, .50), 'tobu'),
    'oosori': ([(0, .55), (1, .22), (0, .16), (1, .75), (2, .75), (3, .85), (0, .4)], (.72, .46), 'tatsu'),
    'zuguro': ([(0, .6), (1, .28), (2, .42), (3, 1.1)], (.58, .50), 'tatsu'),
    'koobashigi': ([(0, .30), (1, .12), (2, .16), (0, .10), (1, .10), (2, .16), (3, .45), (0, .22), (1, .12), (2, .16), (0, .12), (1, .1), (2, .16), (3, .6)], (.62, .46), 'tatsu'),
    'hitaki': ([(0, .9), (1, .22), (2, .40), (3, 1.2)], (.55, .60), 'tatsu'),
    'kou': ([(0, .5), (1, .4), (2, .55), (1, .35), (0, .45), (1, .4), (3, .9), (1, .35)], (.50, .50), 'tobu'),
    'chougen': ([(0, .55), (1, .30), (2, .30), (3, .28), (2, .20), (3, .28), (2, .20), (3, .28), (2, .25)], (.50, .45), 'tobu'),
    'mana': ([(0, .5), (1, .30), (0, .14), (1, .60), (2, .60), (3, 1.0)], (.72, .75), 'tatsu'),
    'ajisashi': ([(0, 1.0), (1, .45), (2, .8), (3, .7), (2, .6)], (.50, .45), 'tobu')}
def kesu_mg(o):                                                         # 透けた羽などに残ったマゼンタや緑のにじみを、灰色へ寄せる
    b, g, r_ = [o[..., i].astype(np.int16) for i in range(3)]; m = ((g > np.maximum(b, r_) + 22) | (np.minimum(b, r_) > g + 40)).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), 0.8)[..., None]; y = o.max(-1, keepdims=True).astype(np.float32); return np.clip(o * (1 - m) + (y * 0.92 + 10) * m, 0, 255).astype(np.uint8)
class Yori:
    def __init__(s, na): s.na = na; s.sp = masu('yori_%s.png' % na, 2, 2); s.sp = [(kesu_mg(o), a) for o, a in s.sp]; s.jun, (kx, ky), s.yure = SHIGUSA[na]; h, w = s.sp[0][0].shape[:2]; s.k = (kx * w, ky * h); s.T = sum(d for _, d in s.jun)
    def koma(s, u, kurikaesu=True):                                        # → コマの番号と、そのコマに入ってからの秒
        u = u % s.T if kurikaesu else min(max(u, 0), s.T - 1e-3)
        for k, d in s.jun:
            if u < d: return k, u
            u -= d
        return s.jun[-1][0], 0.0
    def kaku(s, im, x, y, sc, u, t, rot=0.0, kurikaesu=True, muki=1, mul=None):
        k, v = s.koma(u, kurikaesu); sp = s.sp[k]; an = s.k; sy = 1 + 0.008 * math.sin(t * 5.2)      # 息
        if s.na == 'ajisashi': d = {0: -150, 1: lerp(-150, 900, min(v / .45, 1) ** 1.8), 2: lerp(700, -40, 1 - (1 - min(v / .6, 1)) ** 2), 3: -40}[k]; y += d * sc / 1.55 if (u % s.T) < 2.95 else (-40 - 110 * min(v / .6, 1)) * sc / 1.55      # ねらう → 真下へ飛びこむ → 水の下から魚をくわえて上がる
        if s.yure == 'tobu': y += 9 * sc * math.sin(t * 1.9); rot += 1.3 * math.sin(t * 1.3); sy = 1
        rot += 1.2 * math.exp(-v * 14) * (1 if k % 2 else -1) if s.yure == 'tatsu' else 0                 # 動いた瞬間、体が少しだけゆれて止まる
        if mul: sp = (iro(sp[0], mul), sp[1])
        if muki < 0: sp = flip(sp); an = (sp[0].shape[1] - an[0], an[1]); rot = -rot
        put(im, sp, x, y, sc, anchor=an, rot=rot, sy=sy)
# ---- 見本の動画：それぞれの鳥の場所で、カメラが寄る → しぐさ（本番では、寄る前の遠くの姿からつなぐ）----
MI = [('oojishigi', 'sj13_fukei.png', '4-1', 760, 300), ('oosori', 'sj15_higata.png', '4-3', 960, 640), ('zuguro', 'sj19_yabu.png', '4-7', 500, 380), ('koobashigi', 'sj21_hama_asa.png', '4-9', 1230, 760), ('hitaki', 'sj23_hokkyoku.png', '4-11', 700, 560),
      ('kou', 'sj25_kaikyou.png', '4-13', 960, 330), ('chougen', 'sj31_dam.png', '4-19', 960, 330), ('mana', 'sj32_izumi.png', '4-20', 960, 620), ('ajisashi', 'sj34_nankyoku.png', '4-22', 900, 760)]
def mihon():
    L = []
    for na, bg, ban, cx, cy in MI:
        if not os.path.exists(AI + 'yori_%s.png' % na): print('まだ無い', na); continue
        Y = Yori(na); a = art(bg); D = 1.0 + min(Y.T, 5.2)
        def f(t, Y=Y, a=a, cx=cx, cy=cy, ban=ban):
            e = smooth(seg(t, 0, 1.0)); tobu = Y.yure == 'tobu'; c = cx - (60 * t if tobu else 0); im, P, z = cam(a, c, cy, lerp(1.15, 1.9, e))
            sc = lerp(0.42, 1.55, e); hh = Y.sp[0][0].shape[0]; y = lerp(560, 540, e) if tobu else lerp(700, 1080 - (0.96 * hh - Y.k[1]) * sc, e)
            X = 1000
            if Y.na == 'mana': sc = lerp(1.75, 2.05, e); hh, ww = Y.sp[0][0].shape[:2]; X = 1926 - (0.999 * ww - Y.k[0]) * sc + 0; y = 1086 - (hh - Y.k[1]) * sc      # 体が切れている絵なので、切り口を画面の右と下のふちの外に置く（遠くの全身の姿から寄って、体がはみ出してから入れかえる）
            if Y.na == 'ajisashi': y -= 60 * e
            Y.kaku(im, X, y, sc, t - 1.0 if t > 1.0 else 0.0, t); cv2.putText(im, ban, (40, 80), cv2.FONT_HERSHEY_DUPLEX, 2.0, (255, 255, 255), 9, cv2.LINE_AA); cv2.putText(im, ban, (40, 80), cv2.FONT_HERSHEY_DUPLEX, 2.0, (60, 40, 40), 3, cv2.LINE_AA); return im
        L.append((f, D))
    return L
if __name__ == '__main__':
    L = mihon(); TT = sum(d for _, d in L)
    def frame(t):
        for f, d in L:
            if t < d: return f(t)
            t -= d
        return L[-1][0](L[-1][1] - 0.01)
    run(frame, TT, 'yori')
