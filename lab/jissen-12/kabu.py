# カブトガニ（斜め上から見た絵。ChatGPT・12月25日・ログ F）。作り手のメモ「カブトガニもっと自然にしてよ。なんでこんな向きもおかしいままたくさん出てくるの」
#   前（hama.kabuto）：斜めから見た浜に、真上から見た絵2種類を並べていた → 浜と同じ角度（横から少し見下ろす・頭は浜の方＝右）の絵8種類
#   動き：海の中では甲羅の上だけが水から出ている → 波打ちぎわで全身が出る → 砂の上に尾を引きずった線。這うあいだは体が左右にゆれる。帰るときは向きを変えて海へ
#   使い方：K = Mure(Hama のような世界, n, seed)；K.kaku(im, P, s, t, ryo, hikeru, iro=…)。世界は nagisa(y)・oku(y)・y の範囲を持つ物
from dougu import *
import hama as HA
from kumi import shadow
_K = dan('sj21_kabuto2.png'); assert len(_K) == 8, len(_K); TSUGAI, MURE4, MESU, OSU, FUJI, MURE3, HAU_A, HAU_B = _K
DMESU, DTSUGAI = dan('sj21_kabuto_dai.png')                         # 近くで見せる大きい絵（メス・メスにオスがつかまった組）
def _ashi(sp): return (sp[0].shape[1] * 0.62, sp[0].shape[0] * 0.93)   # 足もと（甲羅の下のまん中あたり）
SHU = [MESU, OSU, TSUGAI, MURE3, MURE4, FUJI]; _P = [0.2, 0.22, 0.24, 0.12, 0.1, 0.12]
def yoru_iro(sp, m=(0.5, 0.55, 0.66), o=(30, 18, 12)):               # 夜の色（月あかり）
    return (np.clip(sp[0].astype(np.float32) * np.float32(m) + np.float32(o), 0, 255).astype(np.uint8), sp[1])
class Sekai:                                                        # 浜の形：波打ちぎわの x・奥行き・カブトガニが並ぶ y の範囲
    def __init__(self, nagisa, oku, y0, y1, sb=1.0): self.nagisa, self.oku, self.y0, self.y1, self.sb = nagisa, oku, y0, y1, sb
HIRU = Sekai(HA.nagisa, HA.oku, 400.0, 860.0)                       # 4-8〜4-11 の昼の浜（sj20_hama.png）
_NY = np.float32([300, 340, 380, 420, 460, 500, 540, 580, 620, 660, 700, 740, 780, 820, 941]); _NX = np.float32([1400, 1290, 1160, 1010, 900, 840, 770, 660, 590, 400, 270, 180, 50, -80, -420])
YORU = Sekai(lambda y: float(np.interp(y, _NY, _NX)), lambda y: max((y - 288.0) / (941.0 - 288.0), 0.02), 318.0, 900.0)   # 夜の浜（sj21_nagisa_yoru.png）
class Mure:
    def __init__(self, sekai, n=40, seed=5, aki=None, yoko=0.66):   # aki=(y, 幅)：その奥行きの帯には置かない（主役の通り道をあける）
        r = np.random.RandomState(seed); self.se = sekai; self.L = []
        for i in range(n):
            y = sekai.y0 + (sekai.y1 - sekai.y0) * r.uniform(0, 1) ** yoko; k = int(r.choice(len(SHU), p=_P)); nashi = aki is not None and abs(y - aki[0]) < aki[1]
            self.L.append(dict(y=y, off=float(-25 + 520 * r.uniform() ** 1.35), jun=float(r.uniform(0, 1)), k=k, sz=float(r.uniform(0.84, 1.12)), ph=float(r.uniform(0, 6.28)), fuka=float(r.uniform(230, 400)))) if not nashi else r.uniform(0, 1, 5)
        self.L.sort(key=lambda q: q['y']); self._c = {}
    def _sp(self, k, hau, yoru, kaeru):
        key = (k, hau, yoru, kaeru)
        if key not in self._c:
            sp = (HAU_A, HAU_B)[hau - 1] if hau else SHU[k]; sp = yoru_iro(sp) if yoru else sp; self._c[key] = (flip(sp) if kaeru else sp)
        return self._c[key]
    def ichi(self, q, t, ryo, hikeru):                              # 1つのかたまりの今の場所 (x, y, 動いているか, 帰りか, 水の深さ 0〜1)
        se = self.se; a = min(max((ryo * 1.4 - q['jun'] * 0.55) / 0.85, 0.0), 1.0); b = min(max((hikeru * 1.4 - (1 - q['jun']) * 0.55) / 0.85, 0.0), 1.0); k = se.oku(q['y'])
        ea = 1 - (1 - a) ** 1.6; eb = b * b; e = ea * (1 - eb); xs = se.nagisa(q['y']) + q['off'] * k; x0 = se.nagisa(q['y']) - q['fuka'] * k; x = x0 + (xs - x0) * e
        return x, q['y'], (0 < a < 1) or (0 < b < 1), b > 0, min(max((se.nagisa(q['y']) - x) / (150.0 * k), 0.0), 1.0), a, b
    def kaku(self, im, P, s, t, ryo, hikeru=0.0, yoru=False, nozoku=(), n_max=None, ato=True):
        se = self.se; D = []
        for i, q in enumerate(self.L[:n_max]):
            if i in nozoku: continue
            x, y, ugoku, kaeru, fuka, a, b = self.ichi(q, t, ryo, hikeru)
            if a <= 0 or b >= 1: continue
            k = se.oku(y); sc = 0.8 * q['sz'] * k * s / HA.SB; X, Y = P(x, y)
            if -300 < X < W + 300 and -150 < Y < H + 150: D.append((q, x, y, ugoku, kaeru, fuka, k, sc, X, Y))
        if ato:                                                     # 砂の上：尾を引きずった線（波打ちぎわから今の所まで）。生き物より先に描く
            lay = im.copy()
            for (q, x, y, ugoku, kaeru, fuka, k, sc, X, Y) in D:
                if fuka <= 0: X0, Y0 = P(se.nagisa(y) + 14 * k, y + 5 * k); cv2.line(lay, (int(X0), int(Y0)), (int(X - 40 * sc), int(Y + 3 * sc)), (40, 30, 40), max(int(4 * sc), 1), cv2.LINE_AA)
            cv2.addWeighted(lay, 0.16, im, 0.84, 0, im)
        for (q, x, y, ugoku, kaeru, fuka, k, sc, X, Y) in D:
            ugoku = ugoku or math.sin(t * 0.9 + q['ph'] * 3) > 0.6                                   # 着いたあとも、ときどき身じろぎする
            hau = (1 + int(t * 3.3 + q['ph']) % 2) if (ugoku and q['k'] == 0) else 0; kaku1(im, self._sp(q['k'], hau, yoru, kaeru), X, Y, sc, t, q['ph'], ugoku, fuka, yoru, kaeru)
def kaku1(im, sp, X, Y, sc, t, ph, ugoku, fuka, yoru=False, kaeru=False, ax=0.62):   # 1つ描く。ax＝足もとの横の場所（絵の幅に対して）
    o, al = sp; hh = o.shape[0]; rot = (2.6 * math.sin(t * 5.2 + ph) if ugoku else 0.0); bob = (1.6 * math.sin(t * 10.4 + ph) * sc if ugoku else 0.0); ax = (1 - ax) if kaeru else ax
    if fuka > 0.02:                                                 # 水の中：甲羅の上だけが出ている。切れ目に水のふち
        cut = max(int(hh * (1 - 0.8 * fuka)), 6); wy = Y - (hh * 0.93 - cut) * sc * 0.35; put(im, (o[:cut], al[:cut]), X, wy + bob, sc, anchor=(o.shape[1] * ax, cut), rot=rot * 0.5)
        cv2.ellipse(im, (int(X - (0 if kaeru else 0.06) * o.shape[1] * sc), int(wy)), (max(int(o.shape[1] * sc * (0.4 if fuka > 0.5 else 0.5)), 2), max(int(3.2 * sc + 1), 1)), 0, 0, 360, (226, 206, 180) if yoru else (246, 244, 238), max(int(2.2 * sc), 1), cv2.LINE_AA)
    else: shadow(im, X, Y + 2 * sc, o.shape[1] * 0.36 * sc, 9 * sc, 0.25, col=(60, 40, 50)); put(im, sp, X, Y + bob, sc, anchor=(o.shape[1] * ax, hh * 0.93), rot=rot)
def nami(im, P, s, t, se, mizu=(176, 132, 70), awa=(232, 224, 206), a=0.5):   # 寄せる波：波打ちぎわに沿って、うすい水と白いふちが砂の上へ上がって引く
    n = HA.nami(t); d = 18 + 60 * n; ys = np.arange(se.y0 - 20, se.y1 + 80, 16.0); L = [P(se.nagisa(y) - 40 * se.oku(y), y) for y in ys]; R_ = [P(se.nagisa(y) + d * se.oku(y) * (1 + 0.2 * math.sin(y * 0.023 + t * 0.6)), y) for y in ys]
    lay = im.copy(); cv2.fillPoly(lay, [np.array(L + R_[::-1], np.int32)], mizu, cv2.LINE_AA); cv2.addWeighted(lay, a, im, 1 - a, 0, im); cv2.polylines(im, [np.array(R_, np.int32)], False, awa, max(int(4 * s), 2), cv2.LINE_AA)
