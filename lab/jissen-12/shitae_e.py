# ログ E：2-5・2-6・3-1・3-2・3-3 の作り直しの下絵（構図とつなぎ方だけ。絵は手持ちの物の仮置き）。python3 shitae_e.py /tmp/shitae_e.png
import sys, os, math, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sj07 as S7, sj08 as S8, sj09 as S9, sj09b as S9b, sj10 as S10, sj11 as S11, sj12 as S12
import setsu2 as S2, tori as TR
from PIL import Image, ImageDraw, ImageFont
MO, Z3, SH = S7.MO, S2.Z3, S9.SH; put, load = S7.put, S7.load; W, H = 1920, 1080; AI = Z3.AI
AKA, SHIRO = (90, 90, 240), (255, 255, 255)
def aff(im, z, cx, cy): return cv2.warpAffine(im, np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def e(n): return cv2.resize(cv2.imread(AI + n + '.png'), (W, H), interpolation=cv2.INTER_CUBIC)
def ya(im, a, b, col=AKA): cv2.arrowedLine(im, a, b, (50, 30, 60), 22, cv2.LINE_AA, 0, 0.22); cv2.arrowedLine(im, a, b, col, 11, cv2.LINE_AA, 0, 0.22)
def kou(im, k, x, y, sc, rot=0): MO.bird(im, MO.FLP[k], MO.FA[k], x, y, sc, MO.FNECK[k], rot=rot)
def tatsu(im, x, y, sc): MO.bird(im, MO.LND[6], MO.LA_[6], x, y, sc, MO.LNECK[6])
def tsu(im, k, x, y, sc, rot=0, flip=False): o, a, _ = S2.SIDE[k]; put(im, (o, a), x, y, sc, rot=rot, flip=flip)
def mado(im, src, x, y, w, h):                                           # 小さな地図の差し込み（その場でぽんと出る）
    cv2.rectangle(im, (x - 8, y - 8), (x + w + 8, y + h + 8), SHIRO, -1); im[y:y + h, x:x + w] = cv2.resize(src, (w, h), interpolation=cv2.INTER_AREA)
# ---- 2-5 ----
def a1(): return S9.frame(1.2)
def a2():
    im = aff(e('sj28_tabi'), 1.25, 760, 640); tatsu(im, 1130, 860, 1.9); ya(im, (300, 470), (780, 520)); return im
def a3():
    im = aff(e('sj28_tabi'), 1.1, 1040, 520); kou(im, 3, 960, 520, 2.3); ya(im, (640, 470), (400, 440)); mado(im, S9.frame(S9.T_GO + 1.0), 1330, 90, 480, 270); return im
def a4():
    im = aff(noh(), 1.1, 960, 560); kou(im, 5, 1120, 430, 2.0, rot=-8); ya(im, (960, 560), (800, 760)); return im
# ---- 2-6 ----
def noh(aki=0):
    im = cv2.resize(MO.HARU, (W, H), interpolation=cv2.INTER_CUBIC)
    if aki: im = np.clip(im.astype(np.float32) * np.array((.80, .93, 1.06), np.float32), 0, 255).astype(np.uint8)
    return im
def b1(): im = noh(); tatsu(im, 1130, 905, 1.7); return im
def b2():
    im = noh(1); tatsu(im, 1130, 905, 1.7)
    for i, (x, y, s) in enumerate(((760, 330, .62), (900, 250, .55), (1040, 300, .5), (1180, 210, .46), (1310, 260, .42), (1430, 170, .36), (1540, 220, .32), (1640, 150, .28))): tsu(im, (i * 3) % 12, x, y, s, rot=-8)
    ya(im, (1300, 400), (1620, 310)); return im
def b3():
    im = b2(); mado(im, S9b.chizu(S9b.T_F1), 90, 560, 620, 349); return im
def b4():
    im = noh(1); im = (im * .22 + np.array((70, 66, 66)) * .5).astype(np.uint8); g = np.zeros((H, W), np.float32); cv2.ellipse(g, (980, 560), (520, 620), 0, 0, 360, 1, -1); g = cv2.GaussianBlur(cv2.resize(g, (480, 270)), (0, 0), 40); g = cv2.resize(g, (W, H))[..., None]
    im = np.clip(im + g * 46, 0, 255).astype(np.uint8); im = im[:, ::-1].copy(); tatsu(im, 960, 960, 2.6); return im[:, ::-1].copy()
def b5(): return S9b.HKF.copy()
# ---- 3-1 ----
IMA = cv2.resize(S10.IMA[..., :3], (W, H), interpolation=cv2.INTER_CUBIC)
def c1():
    im = IMA.astype(np.float32); g = np.linspace(.45, 1, H, dtype=np.float32)[:, None, None]; m = np.linspace(1, .55, W, dtype=np.float32)[None, :, None]
    im = im * g * m * .75 + np.array((70, 34, 40), np.float32) * (1 - g * m); return np.clip(im, 0, 255).astype(np.uint8)
def c2(): im = S10.frame(S10.M['今は'] - .15); return im
def c3(): return S10.frame(S10.M['重さ'])
def c4():
    im = aff(IMA, 1.5, 1250, 330); tsu(im, 4, 1010, 420, 1.9, rot=-14); ya(im, (1200, 370), (1420, 280)); return im
def c5():
    im = S10.frame(S10.T_END - .1); tsu(im, 2, 1010, 700, .7, rot=60); return im
# ---- 3-2 ----
def d1():
    im = S11.frame(2.4)
    for i, (x, y, r) in enumerate(((720, 330, 70), (1240, 500, 160), (1640, 760, 80), (330, 420, 75), (880, 640, 80), (1350, 330, -10))): tsu(im, (i * 5) % 12, x, y, .55, rot=r)
    return im
def d2():
    im = d1().astype(np.float32); x = np.arange(W, dtype=np.float32); y = np.arange(H, dtype=np.float32)[:, None]; n = np.clip((x[None] - 960 + (y - 540) * .3) / 420 + .3, 0, 1)[..., None]
    im = im * (1 - n) + (im * .3 + np.array((88, 32, 28)) * .7) * n; im = im.astype(np.uint8); ya(im, (1560, 170), (1180, 170), SHIRO); return im
def d3(): im = S12.yoru(S12.M['そのうちの'] + .2); ya(im, (960, 330), (960, 700), SHIRO); return im
# ---- 3-3 ----
def f1(): return S12.mura(1.6)
def f2():
    im = S12.mura(2.3); im = cv2.warpAffine(im, np.float32([[1.25, 0, -240], [0, 1.25, 330]]), (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(int(v) for v in im[4, 300])); TR.kage(im, 980, 430, 210, .15, (214, 196, 178), rot=-3); ya(im, (800, 430), (600, 420), SHIRO); return im
def f3():
    im = cv2.resize(cv2.imread(AI + 'sj13_bokujou.png')[:380, :1000], (W, H), interpolation=cv2.INTER_CUBIC); im = (im * np.array((.86, .78, .86))).astype(np.uint8); im[:] = cv2.GaussianBlur(im, (0, 0), 60); TR.kage(im, 980, 430, 210, .5, (120, 90, 96), rot=-3); ya(im, (980, 560), (900, 860), SHIRO); return im
G = [('2-5　帰ってきたコウノトリ', [(a1, '「湖の底にも月にも行っておらず」', '頭は直した形のまま。ナイルの輪へ寄っていく'), (a2, '「アフリカにいて、槍を受け」', '輪の中が水辺の草原に。ここで槍が刺さる'), (a3, '「海と砂漠を越えて」', '飛ぶ鳥にカメラがついて行く。地図は小さく'), (a4, '「ドイツまで帰ってきた」', '2-3 と同じ野原へ降りてくる')]),
     ('2-6　分かったこと', [(b1, '「長いあいだの謎に」', '降りた鳥がそのまま立つ。切り替えなし'), (b3, '「消えた鳥たちは南の土地まで」', '秋。ツバメが頭上を南へ。道すじは小さな地図'), (b4, '「このコウノトリは」', '写真と同じ向きになり、まわりが暗い展示室に'), (b5, '「はく製になって」', '同じ場所・同じ大きさで、本物の写真に')]),
     ('3-1　200年後', [(c1, '「それから200年」', '展示室の明かりが落ち、夜が明けると今の野原（年の札は残す）'), (c2, '「今は鳥の背中に」', '杭のツバメへ寄り続ける。透かさず、奥だけぼける'), (c3, '「1円玉1枚ぶんの重さ」', '完全に止める・硬貨・光り方は今のまま'), (c4, '「どこをどう飛んだのかが」', 'そのツバメが飛び立ち、カメラが上から追う')]),
     ('3-2　記録が集まる', [(c5, '（3-1 の終わり）', '真下が地図になり、飛んだあとに点が残る'), (d1, '「並べてみると」', '引くと、世界じゅうの鳥が動いて線を残していく'), (d2, '「今までの空想に負けないくらい」', '東から夜が来る（止まった画面をなくす）'), (d3, '「変わっていました」', '夜になった日本へ降りていく')]),
     ('3-3　頭の上', [(f1, '「今夜もあなたの頭の上を」', '夜の空から下を向くと町。町と人は今のまま'), (f2, '「そのうちの1羽に」', '1羽へ寄る。町は下へ出ていく'), (f3, '「ついて行ってみましょう」', '追ううちに空が明るくなり、4-1 の牧草地へ降りる')])]
if __name__ == '__main__':
    F = lambda s: ImageFont.truetype(os.popen("fc-match -f '%{file}' 'Noto Sans CJK JP:bold'").read(), s)
    cw, ch, tx, hd = 640, 360, 92, 56; S = Image.new('RGB', (cw * 4 + 50, (ch + tx + hd) * len(G) + 10), (250, 246, 238)); D = ImageDraw.Draw(S)
    for r, (na, L) in enumerate(G):
        y = r * (ch + tx + hd) + 8; D.text((12, y + 6), na, font=F(32), fill=(70, 34, 80))
        for c, (f, a, b) in enumerate(L):
            x = 10 + c * (cw + 10); im = cv2.resize(f(), (cw, ch), interpolation=cv2.INTER_AREA); S.paste(Image.fromarray(im[..., ::-1]), (x, y + hd)); D.text((x + 4, y + hd + ch + 6), a, font=F(25), fill=(190, 70, 50)); D.text((x + 4, y + hd + ch + 44), b, font=F(22), fill=(50, 40, 60))
    S.save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/shitae_e.png')
