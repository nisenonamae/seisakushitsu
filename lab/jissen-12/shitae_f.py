# ログ F：1-6・2-1・2-2 の作り直しの下絵（構図とつなぎ方だけ。絵は手持ちの物の仮置き）。python3 shitae_f.py /tmp/shitae_f.png
import sys, os, math, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import setsu2 as S2, setsu3 as S3x, modoru as MO, nen as NEN
from kumi import put, shadow
from PIL import Image, ImageDraw, ImageFont
W, H = 1920, 1080; BG = S3x.BG; KS = S3x.KS; KU = S2.S3.kuusou
def aff(im, z, cx, cy, blur=0):
    r = cv2.warpAffine(im, np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return cv2.GaussianBlur(r, (0, 0), blur) if blur else r
def ya(im, a, b, col=(90, 90, 240)):
    cv2.arrowedLine(im, a, b, (50, 30, 60), 22, cv2.LINE_AA, 0, 0.22); cv2.arrowedLine(im, a, b, col, 11, cv2.LINE_AA, 0, 0.22)
def yuki(im, n=70, seed=2, r=(3, 9)):
    g = np.random.RandomState(seed)
    for _ in range(n): cv2.circle(im, (g.randint(W), g.randint(H)), g.randint(*r), (255, 252, 250), -1, cv2.LINE_AA)
def chara(im, i, x, y, sc):
    shadow(im, x, y + 4 * sc, 75 * sc, 11 * sc, .3, col=(150, 105, 125)); put(im, S3x.CE[i][:2], x, y, sc, anchor=S3x.ANC[i])
def a1():
    im = aff(BG, 1.42, 995, 561); chara(im, 0, 860, 960, 1.15); yuki(im); return KU(im)
def a2():
    im = aff(BG, 1.9, 1180, 690, 7); chara(im, 1, 900, 850, 2.9)
    for x, y, a, b in ((790, 508, 150, 30), (1078, 400, 62, 20)): cv2.ellipse(im, (x, y), (a, b), -33 if x < 1000 else 0, 0, 360, (255, 250, 248), -1, cv2.LINE_AA)
    yuki(im, 60, 4, (6, 16)); return KU(im)
def a3():
    im = aff(BG, 1.9, 1180, 690, 7); chara(im, 4, 900, 850, 2.9)
    for s in (-1, 1):
        for k in (0, 1): cv2.ellipse(im, (930, 640), (470 + 60 * k, 330 + 30 * k), 0, 0 - 22 if s > 0 else 158, 22 if s > 0 else 202, (120, 70, 90), 9, cv2.LINE_AA)
    g = np.random.RandomState(1)
    for _ in range(26):
        t = g.uniform(math.pi, 2 * math.pi); d = g.uniform(390, 560); cv2.circle(im, (int(930 + d * math.cos(t)), int(640 + d * .75 * math.sin(t))), g.randint(9, 24), (255, 250, 248), -1, cv2.LINE_AA)
    return KU(im)
def a4(): return S3x.mouse_frame(S3x.T_R1 + .2)
def haru():                                                              # 雪がとけた切り株（仮：白い所を草の色に）
    f = BG.astype(np.float32); mn, mx = f.min(2), f.max(2); m = np.clip((mn - 196) / 14, 0, 1); m[:395] = 0; yy = np.arange(f.shape[0])[:, None]; m = m * (yy > 330); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)[..., None]
    return np.clip(f * (1 - m) + f / 236 * np.float32((140, 210, 200)) * m, 0, 255).astype(np.uint8)
def b1():
    im = aff(haru(), 1.88, 1160, 652); o, a, _ = S2.SIDE[2]; put(im, (o, a), 980, 600, 1.75, rot=-14, flip=True); ya(im, (1430, 800), (1210, 690)); return KU(im)
def b2(): return MO.room2(MO.T_OFF + .3)
def b3():
    k = MO.SOTO; y = np.linspace(0, 1, MO.HARU.shape[0], dtype=np.float32)[:, None, None]; MO.SOTO = np.clip(MO.HARU * np.float32((.62, .36, .30)) + y * np.float32((10, 10, 30)), 0, 255).astype(np.uint8); im = MO.room2(MO.T_L0 - .02); MO.SOTO = k; return im
def b4():
    im = MO.room2(5.06); ya(im, (1050, 560), (1050, 250)); return im
import sj07 as S7
def kage(im, k, x, y, sc, rot=0, al=1.0, col=(120, 78, 84)):
    o, a = MO.FLP[k]; put(im, (np.zeros_like(o) + np.uint8(col), a), x, y, sc, anchor=MO.FA[k], rot=rot, alpha=al)
def hi(im, x, y, r):
    g = np.zeros((H, W), np.float32); cv2.circle(g, (x, y), int(r * 1.7), .45, -1, cv2.LINE_AA); g = cv2.GaussianBlur(g, (0, 0), r * .3)[..., None]; im[:] = (im * (1 - g) + np.float32((215, 245, 255)) * g).astype(np.uint8); cv2.circle(im, (x, y), r, (222, 248, 255), -1, cv2.LINE_AA)
def c1():
    im = aff(S7.HS, 1.2, 836, 900 - 40); hi(im, 1330, 330, 120); kage(im, 3, 1330, 330, .8, rot=8); ya(im, (420, 520), (420, 250)); return im
def c2():
    im = aff(S7.HS, 1.75, 980, 470); hi(im, 960, 560, 300); kage(im, 3, 960, 560, 3.1, rot=-10); NEN.draw(im, 1822, 960, 150, 1.0); return im
def c3():
    im = aff(MO.HARU, 1.75, 560, 520); kage(im, 3, 800, 560, 2.6, rot=-14, al=.42, col=(80, 45, 50)); ya(im, (1130, 690), (1400, 800)); return im
def c4(): return MO.field(MO.T_TD - .1)
G = [('1-6　ネズミ', [(a1, '「さらには」', '切り株も村もはじめから見せる（今は雪だけの広い画面）'), (a2, '「冬のあいだだけ」', 'ぐっと寄る。背中に雪がつもって、ふるえる'), (a3, '「ネズミに姿を変えて」', '体をぶるっとふって雪を飛ばすたび、耳・しっぽが出る'), (a4, '「と言う人までいました」', '巣穴へ走りこむ（今の動きのまま）')]),
     ('2-1　現実へ戻る', [(b1, '「笑ってしまいますが」', '雪がとけて春。穴からツバメが飛び出す'), (b2, '「ほかに説明のしようが」', '部屋に戻り、光とろうそくが消える（今のまま）'), (b3, '「なかったのでしょう」', '窓の外は同じ景色の夜。そのまま夜が明ける'), (b4, '「この論争を片づけたのは」', '窓を抜け、止まらずに空を見上げる')]),
     ('2-2　コウノトリ', [(c1, '「学者ではなく1羽の」', '同じ景色の空。太陽の前を、1羽の影が横切る'), (c2, '「1822年の春」', '輪をかいて近づく。逆光の影なので、槍はまだ目立たない'), (c3, '「ドイツのある地主の土地に」', '大きな鳥の影が、屋敷の屋根から野原へすべる'), (c4, '「降りてきます」', '影の先に、本物が降りる（2-3 へのつながりは今のまま）')])]
if __name__ == '__main__':
    F = lambda s: ImageFont.truetype(os.popen("fc-match -f '%{file}' 'Noto Sans CJK JP:bold'").read(), s)
    cw, ch, tx, hd = 640, 360, 88, 56; S = Image.new('RGB', (cw * 4 + 50, (ch + tx + hd) * 3 + 10), (250, 246, 238)); D = ImageDraw.Draw(S)
    for r, (na, L) in enumerate(G):
        y = r * (ch + tx + hd) + 8; D.text((12, y + 6), na, font=F(32), fill=(70, 34, 80)); ban = na.split('　')[0]
        for c, (f, a, b) in enumerate(L):
            x = 10 + c * (cw + 10); im = cv2.resize(f(), (cw, ch), interpolation=cv2.INTER_AREA); S.paste(Image.fromarray(im[..., ::-1]), (x, y + hd)); D.text((x + 4, y + hd + ch + 6), '%s-%d %s' % (ban, c + 1, a), font=F(25), fill=(190, 70, 50)); D.text((x + 4, y + hd + ch + 42), b, font=F(22), fill=(60, 50, 70))
    S.save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/shitae_f.png')
