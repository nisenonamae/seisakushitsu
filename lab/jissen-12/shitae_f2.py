# ログ F：4-9（カブトガニの浜）の作り直しの下絵（構図とつなぎ方だけ。絵は手持ちの物の仮置き）。python3 shitae_f2.py /tmp/shitae_f2.png
#   作り手のメモ（12月25日）「カブトガニもっと自然にしてよ。なんでこんな向きもおかしいままたくさん出てくるの。場面をふやしてもいいからカブトガニをもっと自然に、そしていい感じに描写してほしい」
#   今の版：浜は斜めから見ているのに、カブトガニは真上から見た絵を並べている（向きが合わない）。同じ絵2種類を30かたまり
import sys, os, math, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from dougu import *
import hama as HA
from PIL import Image, ImageDraw, ImageFont
YO = cv2.imread(AI + 'sj21_hama_yoru.png')[:, :-10]; SU = cv2.imread(AI + 'sj21_suna.png')[:, :-10]; AS = cv2.imread(AI + 'sj21_hama_asa.png')[:, :-10] if os.path.exists(AI + 'sj21_hama_asa.png') else None
def kiri(im, x0, y0, w, blur=0):
    h = int(w * 9 / 16); r = cv2.resize(im[y0:y0 + h, x0:x0 + w], (W, H), interpolation=cv2.INTER_CUBIC); return cv2.GaussianBlur(r, (0, 0), blur) if blur else r
def ya(im, a, b, col=(90, 90, 240)):
    cv2.arrowedLine(im, a, b, (50, 30, 60), 22, cv2.LINE_AA, 0, 0.22); cv2.arrowedLine(im, a, b, col, 11, cv2.LINE_AA, 0, 0.22)
def p1():                                                           # 夕方の浜が夜になる（今のまま）
    im, P, s = HA.view(760, 660, 1.3); HA.nami_e(im, P, s, 1.0, 1.6); im = HA.nuru(im, 1.7); HA.tsuki(im, P, s, 0.7); return im
def p2():                                                           # 波の中から甲羅が出てくる
    im = kiri(YO, 0, 330, 900); ya(im, (420, 560), (760, 640)); ya(im, (300, 860), (640, 930)); return im
def p3():                                                           # 1匹が目の前の砂へ上がる
    return kiri(YO, 150, 600, 900)
def p4():                                                           # 後ろにオスがつかまる
    im = kiri(YO, 420, 470, 620); return im
def p5():                                                           # 引くと、浜いっぱい
    im = cv2.resize(YO, (W, int(YO.shape[0] * W / YO.shape[1])))[60:60 + H]; ya(im, (1500, 900), (1250, 620)); return im
def p6():                                                           # 砂の中
    im = cv2.resize(SU, (W, int(SU.shape[0] * W / SU.shape[1])))[100:100 + H]; ya(im, (960, 330), (960, 600)); return im
def p7():                                                           # 夜明け：海へ帰る
    src = AS if AS is not None else YO; im = cv2.resize(src, (W, int(src.shape[0] * W / src.shape[1])))[60:60 + H]; ya(im, (900, 700), (560, 640)); return im
import sj21 as S21
def p8(): return S21.frame(S21.M['2万個'] + 0.3)
G = [('4-9　カブトガニの浜（前半）', [(p1, '「5月、満月と新月の夜」', '夕方の浜が夜になる（今のまま）'), (p2, '「満ち潮に乗って…無数の甲羅が」', '波のすぐそばまで下りる。水から丸い甲羅が次々に出てくる'), (p3, '「カブトガニです」', '1匹が目の前の砂へ上がる。尾を引きずって線がつく'), (p4, '「カニではなく、クモやサソリに」', 'そのメスの後ろに、小さいオスがつかまる')]),
     ('4-9　カブトガニの浜（後半）', [(p5, '「4億年以上前…恐竜より古い」', 'カメラが上がると、月の下の浜いっぱいに甲羅'), (p6, '「メスは砂を掘って緑色の卵を」', '板をやめる。カメラが砂の中へ沈み、卵のかたまり'), (p7, '「内臓を作り直したコオバシギは」', '夜明け。カブトガニは海へ帰り、砂に跡と卵が残る'), (p8, '「これを食べる…2万個以上」', '鳥が降りてついばむ（ここから先は今のまま）')])]
if __name__ == '__main__':
    F = lambda s: ImageFont.truetype(os.popen("fc-match -f '%{file}' 'Noto Sans CJK JP:bold'").read(), s)
    cw, ch, tx, hd = 640, 360, 88, 56; S = Image.new('RGB', (cw * 4 + 50, (ch + tx + hd) * 2 + 10), (250, 246, 238)); D = ImageDraw.Draw(S)
    for r, (na, L) in enumerate(G):
        y = r * (ch + tx + hd) + 8; D.text((12, y + 6), na, font=F(32), fill=(70, 34, 80))
        for c, (f, a, b) in enumerate(L):
            x = 10 + c * (cw + 10); im = cv2.resize(f(), (cw, ch), interpolation=cv2.INTER_AREA); S.paste(Image.fromarray(np.ascontiguousarray(im[..., ::-1])), (x, y + hd)); D.text((x + 4, y + hd + ch + 6), '4-9-%d %s' % (r * 4 + c + 1, a), font=F(25), fill=(190, 70, 50)); D.text((x + 4, y + hd + ch + 42), b, font=F(22), fill=(60, 50, 70))
    S.save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/shitae_f2.png')
