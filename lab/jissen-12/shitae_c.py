# ログ C：1-4・1-5・2-3・2-4 の作り直しの下絵（構図とつなぎ方だけ。絵は手持ちの物の仮置き）。python3 shitae_c.py /tmp/shitae_c.png
import sys, os, math, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import setsu2 as S2
_LK = S2.S3.kuusou(S2.S3.YORI.copy()); _A1 = (S2.room_shot(0, .55, 0, _LK, 0), S2.room_shot(0, .55, 0, _LK, 1))   # sj07 を読むと影絵が月に替わるので、先に描く
import sj07 as S7, sj08 as S8, sj09 as S9
from PIL import Image, ImageDraw, ImageFont
S3, Z3, MO = S2.S3, S2.Z3, S7.MO; put, load = S7.put, S7.load
W, H = 1920, 1080; AI = Z3.AI
def aff(im, z, cx, cy): return cv2.warpAffine(im, np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
def ya(im, a, b, col=(255, 255, 255)):                                  # 動きの向きの矢印（下絵だけ）
    cv2.arrowedLine(im, a, b, (50, 30, 60), 22, cv2.LINE_AA, 0, 0.22); cv2.arrowedLine(im, a, b, col, 11, cv2.LINE_AA, 0, 0.22)
def tsu(im, k, x, y, sc, rot=0, flip=False):                             # 横向きのツバメ
    o, a, _ = S2.SIDE[k]; put(im, (o, a), x, y, sc, rot=rot, flip=flip)
def ushiro(im, k, x, y, sc):                                            # 後ろ姿のツバメ
    o, a, off = Z3.FL[k]; put(im, (o, a), x, y, sc)
# ---- 1-4 ----
LAKE = S3.kuusou(S3.YORI.copy())
def a1():
    A, B = _A1; d = np.abs(A.astype(int) - B).sum(2) > 40; ys, xs = np.where(d); c = (int((xs.min() + xs.max()) / 2), int((ys.min() + ys.max()) / 2))
    r = int((xs.max() - xs.min()) * .31); m = np.zeros((H, W), np.float32); cv2.circle(m, c, r, 1, -1, cv2.LINE_AA); m = m[..., None]; return (A * (1 - m) + B * m).astype(np.uint8)
def lake(me, fx, fy, k, rot, flip=False):
    im = S3.YORI.copy()
    if me:                                                             # 片目だけ薄く開ける
        cv2.ellipse(im, (495, 722), (52, 34), 0, 0, 360, tuple(int(v) for v in im[665, 495]), -1, cv2.LINE_AA); cv2.circle(im, (495, 718), 23, (40, 22, 30), -1, cv2.LINE_AA); cv2.circle(im, (487, 711), 7, (255, 255, 255), -1, cv2.LINE_AA)
    for i in range(5): cv2.circle(im, (330 + 9 * (i % 2), 560 - 95 * i), 8 + 2 * i, (240, 232, 210), 3, cv2.LINE_AA)
    S3.fish(im, k, fx, fy, 330, flip=flip, rot=rot); return S3.kuusou(im)
def a2(): im = lake(0, 1450, 330, 2, -6); ya(im, (1240, 370), (1010, 430)); return im
def a3(): return lake(1, 760, 505, 6, -24)
def a4(): im = lake(0, 1500, 300, 3, 8, True); ya(im, (1040, 400), (1270, 345)); return im
# ---- 1-5 ----
def b1():
    im = aff(S2.YORU, 1.35, 960, 420); ushiro(im, 2, 800, 640, 2.0); ya(im, (960, 560), (1190, 460)); return S3.kuusou(im)
TSUKI = tuple(int(v) for v in S2.CHI[560, 160])
def b2():
    im = aff(S2.YORU, 1.35, 700, 160); im = cv2.GaussianBlur(im, (0, 0), 3); im[:] = im[60, 60]
    for x, y in ((180, 150), (420, 640), (250, 900), (640, 90), (90, 430)): cv2.circle(im, (x, y), 4, (220, 220, 220), -1, cv2.LINE_AA)
    cv2.circle(im, (1290, 760), 760, TSUKI, -1, cv2.LINE_AA); dk = tuple(int(v * .87) for v in TSUKI)
    for x, y, r in ((1100, 330, 90), (1500, 500, 130), (900, 760, 110), (1330, 820, 70), (1720, 800, 60)): cv2.ellipse(im, (x, y), (r, int(r * .72)), 0, 0, 360, dk, -1, cv2.LINE_AA)
    ushiro(im, 4, 930, 560, 1.15); ya(im, (1010, 640), (1180, 760), (90, 90, 240)); return S3.kuusou(im)
def b3():
    im = aff(S2.CHI, 1.75, 1100, 560); tsu(im, 9, 700, 330, 1.5, rot=16); ya(im, (860, 400), (1040, 520), (90, 90, 240)); return S3.kuusou(im)
def b4():
    im = aff(S2.CHI, 1.3, 740, 420); c = (int((218 - 740) * 1.3 + 960), int((150 - 420) * 1.3 + 540)); im2 = im.copy()
    r = 150; cx, cy = 620, 300; bg = im[60, 1500].copy(); cv2.rectangle(im, (0, 0), (560, 330), tuple(int(v) for v in bg), -1)
    e = S2.CHI[82:222, 148:288]; e = cv2.resize(e, (int(140 * r / 60), int(140 * r / 60)), interpolation=cv2.INTER_CUBIC); s = e.shape[0]; m = np.zeros((s, s), np.float32); cv2.circle(m, (s // 2, s // 2), r - 6, 1, -1, cv2.LINE_AA)
    sh = np.zeros((s, s), np.float32); cv2.circle(sh, (s // 2 + 115, s // 2), int(r * 1.12), 1, -1, cv2.LINE_AA); e = (e * (1 - .8 * sh[..., None])).astype(np.uint8); S7.put(im, (e, m), cx, cy, 1.0)
    for x, y, q, k in ((1050, 230, .55, 3), (1190, 180, .5, 6), (1240, 300, .6, 1), (1400, 240, .5, 9)): tsu(im, k, x, y, q, rot=8)
    ya(im, (1500, 300), (1660, 350)); return S3.kuusou(im)
# ---- 2-3 ----
def noh(z, cx, cy, blur=0):
    im = aff(MO.HARU, z, cx, cy); return cv2.GaussianBlur(im, (0, 0), blur) if blur else im
def c1():
    z = 3.4; cx, cy = S7.NK[0] + 30, S7.NK[1] + 30; im = noh(z, cx, cy, 5); MO.bird(im, MO.LND[6], MO.LA_[6], (MO.LP[0] - cx) * z + 960, (MO.LP[1] - cy) * z + 540, MO.SC1 * z, MO.LNECK[6]); return im
def c2(): return S7.oo(S7.M['突き出して'])
def c3():
    im = noh(1.7, 960, 600); MO.bird(im, MO.LND[2], MO.LA_[2], 1000, 640, 1.7, MO.LNECK[2]); cv2.ellipse(im, (1040, 900), (150, 18), 0, 0, 360, (100, 150, 140), -1, cv2.LINE_AA); ya(im, (700, 640), (590, 430), (90, 90, 240)); return im
def c4():
    im = noh(1.25, 800, 380); MO.bird(im, MO.FLP[3], MO.FA[3], 930, 330, 2.1, MO.FNECK[3], rot=6); ya(im, (700, 330), (520, 260), (90, 90, 240)); return im
# ---- 2-4 ----
def d1():
    im = cv2.GaussianBlur(aff(S7.SORA, 2.0, 800, 300), (0, 0), 7); MO.bird(im, MO.FLP[3], MO.FA[3], 1150, 830, 7.2, MO.FNECK[3], rot=0); return im
def d2(): return S8.frame(S8.T_MK + .5)
EUR = np.zeros((S9.MH, S9.MW), np.uint8); import json
for f in json.load(open(S9.NE + 'ne_110m_admin_0_countries.geojson'))['features']:
    if f['properties']['CONTINENT'] == 'Europe' and f['properties'].get('ADM0_A3') != 'RUS': S9._fill(EUR, f['geometry'])
EUR = cv2.min(cv2.dilate(EUR, np.ones((7, 7), np.uint8)), S9.LAND)
def chizu(lon, lat, s, mask):
    k = s / S9.PD; cx, cy = S9.XY(lon, lat); A = np.float32([[k, 0, W / 2 - cx * k], [0, k, H / 2 - cy * k]])
    im = cv2.warpAffine(S9.ART, A, (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=S8.CE_.SEA).astype(np.float32); m = cv2.warpAffine(mask, A, (W, H)).astype(np.float32)[..., None] / 255
    return np.clip(S8.CE_.hikari(im, m, 1.0), 0, 255).astype(np.uint8), lambda lo, la: (S9.XY(lo, la)[0] * k + A[0, 2], S9.XY(lo, la)[1] * k + A[1, 2])
def tori_ue(im, x, y, sc):
    o, a = MO.FLP[3]; put(im, (np.zeros_like(o) + np.uint8((40, 30, 30)), a), x + 40, y + 120, sc * .9, alpha=.35); MO.bird(im, MO.FLP[3], MO.FA[3], x, y, sc, MO.FNECK[3])
def d3():
    im, P = chizu(12, 50.2, 31, EUR); S8.SH.ten(im, *P(*S8.DE), 16); tori_ue(im, *[v + d for v, d in zip(P(*S8.DE), (40, -190))], 1.25); ya(im, (1500, 560), (1500, 860)); return im
def d4():
    im, P = chizu(24, 14, 25, S9.AFR)
    for l in S8.NILE:
        p = [P(*q) for q in l if q[1] > 3]
        if len(p) > 1: cv2.polylines(im, [np.float32(p).round().astype(np.int32)], False, S8.CN.tolist(), 11, cv2.LINE_AA)
    S8.SH.wa(im, *P(*S8.UP), 120, 1); ya(im, (1330, 330), (1330, 560)); return im
G = [('1-4　湖の底', [(a1, '「まず」', '影絵の上に、色が真ん中から広がる（透かして重ねない）'), (a2, '「湖の底に潜って春まで」', 'カメラは止めたまま。寝息で体がふくらみ、魚が来る'), (a3, '「眠っているのだ」', '魚につつかれて、ツバメが片目だけ開ける'), (a4, '「と考える人がいました」', '魚があわてて逃げ、ツバメはまた眠る')]),
     ('1-5　月', [(b1, '「次に月まで飛んでいって」', '主役は1羽。カメラが後ろからついて行く'), (b2, '（続き）', '月がそのまま大きくなり、月の丸みが地面になる'), (b3, '「そこで冬を越すのだ」', '同じ1羽が降りて、クレーターの巣に入る'), (b4, '「片道60日かかると…」', '空の地球が2回満ち欠け（約60日）。仲間がやっと着く')]),
     ('2-3　首の槍', [(c1, '「様子がおかしい」', '1羽のまま寄りつづける。奥だけだんだんぼける'), (c2, '「棒の正体は…槍で」', '大写しは今のまま。首をかしげる動きを足す'), (c3, '「首を縦に貫いたまま」', '引くと、槍をつけたまま飛び立つ'), (c4, '「生きて飛んでいました」', '同じ野原の空へ、カメラが一緒に上がる')]),
     ('2-4　穂先とナイル', [(d1, '「しかもこの槍、鉄の穂先を」', '飛んでいる鳥の槍へ寄る（暗い台をやめる）'), (d2, '「動物の腱で」', '図鑑のページは今のまま'), (d3, '「ヨーロッパの物では…」', '巻きから引くと真下が地図。窓でなく画面いっぱい'), (d4, '「ナイル川の上流あたり」', 'カメラが南へ。川がのび、そのまま 2-5 へ')])]
if __name__ == '__main__':
    F = lambda s: ImageFont.truetype(os.popen("fc-match -f '%{file}' 'Noto Sans CJK JP:bold'").read(), s)
    cw, ch, tx, hd = 640, 360, 92, 56; S = Image.new('RGB', (cw * 4 + 50, (ch + tx + hd) * 4 + 10), (250, 246, 238)); D = ImageDraw.Draw(S)
    for r, (na, L) in enumerate(G):
        y = r * (ch + tx + hd) + 8; D.text((12, y + 6), na, font=F(32), fill=(70, 34, 80))
        for c, (f, a, b) in enumerate(L):
            x = 10 + c * (cw + 10); im = cv2.resize(f(), (cw, ch), interpolation=cv2.INTER_AREA); S.paste(Image.fromarray(im[..., ::-1]), (x, y + hd)); D.text((x + 4, y + hd + ch + 6), a, font=F(25), fill=(190, 70, 50)); D.text((x + 4, y + hd + ch + 44), b, font=F(22), fill=(50, 40, 60))
    S.save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/shitae_c.png')
