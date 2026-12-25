# sj13「オオジシギ・牧草地の鳥」（本編の1つめ。3版。2版は sj13_v2.py）
# 作り手（2026-12-21）：電柱を線でつなぐ／そのうちの1本にアップしていくと鳥が現れる／鳥は静止させない／電柱は現実に即して／飛び立ちはリアルに・飛んだら場面が変わる／春から夏へ自然な導入
# 言葉と画面
#   出発は北海道の牧草地                       → 春の牧草地の広い風景（3層。電線がつながっている）
#   春、電柱のてっぺんに物差しくらいの長さの鳥が → 道ぞいの電柱の1本へぐっと寄る → 電柱のてっぺん（現実どおりの木の電柱）に鳥。首を振る・鳴く。物差し
#   この鳥は空高く舞い上がると                 → かがんで、羽ばたいて飛び立つ（画面の外へ）→ 場面が変わる：空。鳥を追って上がる（雲が下へ流れる）
#   おばねを広げて一気に急降下し、風を切る大きな音 → 尾羽を扇に広げて落ちる（雲が上へ飛ぶ・音の弧）
#   夏のあいだは草原で子育てをし、その夏が終わるころになると → 同じ広い風景に戻る。同じ構図のまま、春の朝 → 夏の終わりの夕方へ移り変わる
#   草の中にもぐって、すっかり姿を見せなくなります → 夕方の草むら（鳥は見えない）
#   重さは200グラムほど。缶コーヒー1本と        → 右へ動くと草の中に鳥。横に缶
# 要確認：全長 約30センチ・缶の高さ 約10センチ。急降下の向き・高さは絵としての形。子育ては草原の巣で卵4つ（環境省 RDB 2026）
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sj12 as S12, sj11 as S11, tori as TR, tsunagi as TS
from kumi import encode, put
from zenza3 import seg, smooth
W, H, FPS = 1920, 1080, 30
N = json.load(open('/tmp/narr_vv/sj13_yukkuri.json'))['all']; LEAD = 0.3
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.4
AI = S11.AI; K0 = W / 1672.0; KF = 1.14
_b = TR.kiru(AI + 'sj13_tori2.png'); TATSU = _b[4:]; HANE = TR.kiru(AI + 'sj14_hane8.png'); assert len(HANE) == 8, len(HANE); HORD = [0, 1, 2, 3, 2, 1]; HA = [TR.hashi(x) for x in HANE]; TA_ = [TR.ashi(x) for x in TATSU]   # 羽ばたき4コマ／立つ：前を見る・振り向く・鳴く・かがむ
OTIRU = TR.kiru(AI + 'sj13_tori.png')[3]                                                # 尾羽を広げて急降下する姿
SCB = 200.0 / TATSU[0][0].shape[1]; PXM = 200 / 0.30                    # 電柱の寄りの絵の縮尺：鳥 30cm＝200px
# ---- 広い風景（春・夏の終わり。同じ構図）----
def _wide(fn):
    im = cv2.resize(cv2.imread(AI + fn), (int(W * KF), int(H * KF)), interpolation=cv2.INTER_CUBIC); return im
FK, FN = _wide('sj13_fukei.png'), _wide('sj13_fukei_natsu.png')
PL = [(912.5, 553), (1091.7, 576), (1187.5, 579), (1260, 569), (1326.7, 527), (1283.8, 519.6), (1250.8, 514)]   # 道ぞいの電柱の腕木の位置（もとの絵の座標）
def densen(im, col):                                                                     # 電柱どうしを電線でつなぐ（たるませる）
    P = [(x * K0 * KF, y * K0 * KF) for x, y in PL]; P = [(P[0][0] - 520, P[0][1] - 40)] + P
    for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
        d = math.hypot(x1 - x0, y1 - y0); sag = min(d * 0.05, 14); th = 1
        for dy in ((0, 4) if d > 90 else (0,)):
            pts = np.array([[x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + dy + sag * 4 * u * (1 - u)] for u in np.linspace(0, 1, 24)], np.int32); cv2.polylines(im, [pts], False, col, th, cv2.LINE_AA)
densen(FK, (96, 92, 104)); densen(FN, (84, 66, 92))
_t = cv2.imread(AI + 'sj13_temae.png').astype(np.float32); _al = np.clip(1 - (np.minimum(_t[..., 0], _t[..., 2]) - _t[..., 1]) / 120.0, 0, 1)
_col = np.clip((_t - (1 - _al[..., None]) * np.array((255, 0, 255), np.float32)) / np.maximum(_al[..., None], 0.25), 0, 255)
_sc = W * 1.3 / _t.shape[1]; TE = cv2.resize(_col, None, fx=_sc, fy=_sc, interpolation=cv2.INTER_CUBIC); TA = cv2.GaussianBlur(cv2.resize(_al, None, fx=_sc, fy=_sc, interpolation=cv2.INTER_CUBIC), (0, 0), 0.8)
TEN = np.clip(TE * np.array((0.45, 0.78, 0.86), np.float32) + np.array((10, 20, 40), np.float32), 0, 255)   # 夏の終わりの夕方の色の草
def kumo(im, x, y, s, a=0.92):
    if a <= 0.02 or x < -260 * s or x > W + 120 * s or y < -80 * s or y > H + 80 * s: return im
    lay = im.copy(); base = tuple(int(v) for v in im[int(min(max(y + 75 * s, 0), H - 1)), int(min(max(x, 0), W - 1))])
    for dx, dy, r in ((0, 0, 46), (58, -18, 60), (126, -6, 50), (182, 8, 36), (-52, 10, 32)): cv2.circle(lay, (int(x + dx * s), int(y + dy * s)), int(r * s), (246, 250, 255), -1, cv2.LINE_AA)
    cv2.rectangle(lay, (int(x - 90 * s), int(y + 16 * s)), (int(x + 224 * s), int(y + 62 * s)), base, -1)
    return cv2.addWeighted(im, 1 - a, lay, a, 0)
def fukei(t, px, kisetsu=0.0):
    x0 = int((FK.shape[1] - W) / 2 + px * 0.5); y0 = int((FK.shape[0] - H) * 0.55); im = FK[y0:y0 + H, x0:x0 + W]
    im = im.copy() if kisetsu <= 0 else cv2.addWeighted(im, 1 - kisetsu, FN[y0:y0 + H, x0:x0 + W], kisetsu, 0)
    for cx, cy, s, v in ((300, 150, 1.0, 16), (1050, 95, 0.7, 11), (1650, 210, 1.25, 20)): im = kumo(im, cx - v * t - px * 0.25, cy, s, 0.92 * (1 - kisetsu))
    th, tw = TE.shape[:2]; sx = int((tw - W) / 2 + px * 1.5); yy = H - th + 70; sh = 9 * math.sin(t * 1.7)
    Msh = np.float32([[1, -sh / th, sh - sx], [0, 1, 0]]); src = TE if kisetsu <= 0 else TE * (1 - kisetsu) + TEN * kisetsu
    col = cv2.warpAffine(src, Msh, (W, th), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); al = cv2.warpAffine(TA, Msh, (W, th), flags=cv2.INTER_LINEAR, borderValue=0)[..., None]
    y1 = min(yy + th, H); reg = im[yy:y1].astype(np.float32); im[yy:y1] = (reg * (1 - al[:y1 - yy]) + col[:y1 - yy] * al[:y1 - yy]).astype(np.uint8)
    return im, (PL[1][0] * K0 * KF - x0, PL[1][1] * K0 * KF - y0 - 14)                   # 絵と、寄っていく電柱のてっぺんの画面上の位置
# ---- 電柱のてっぺん（現実どおりの木の電柱：丸太・腕木・がいし・電線3本・支えの金具）----
DC = cv2.resize(cv2.imread(AI + 'sj13_denchu.png'), (W, H), interpolation=cv2.INTER_CUBIC); TOP = (1016 * K0 + 2, 313 * K0)
T_ZOOM, T_CU = M['春'] - 0.2, M['春'] + 0.5
T_TOBU = M['舞い上がる'] - 0.1; T_KAG = T_TOBU - 0.35; T_SORA = T_TOBU + 0.4     # かがむ → けり出す → 0.4秒で画面の外へ（現実の速さ）→ 空の場面
T_DV, T_PULL, T_MODORU = M['急降下'] - 0.2, M['鳴らします'] - 0.1, M['夏のあいだ'] - 0.1; T_HINA, T_NATSU = M['ひなは'] - 0.25, M['その夏'] - 0.15; T_MESU = M['その音を'] - 0.2
T_KUSA = M['草の中に'] - 0.25; T_FIND, T_CAN = M['重さは'] - 0.3, M['缶コーヒー'] - 0.1
POSE = [(T_CU, 0), (M['電柱の'] + 0.5, 1), (M['物差し'] + 0.55, 0), (M['止まって'] + 0.2, 2), (M['オオジシギ'] - 0.05, 0), (M['オオジシギ'] + 0.45, 2), (M['この鳥は'] - 0.2, 0), (M['この鳥は'] + 0.7, 2), (M['なわばり'] + 0.1, 0), (M['なわばり'] + 0.9, 1), (M['なわばり'] + 1.7, 2), (T_KAG - 0.4, 0), (T_KAG, 3)]   # なわばりの話のあいだ、鳴いて、見回す   # 首を振る・鳴く・かがむ
# 作り手・12月22日（夜）「ちょっとした細かい動きがちょっと粗い。鳥の普段の身体の動かし方を調べて、自然な動きに」
#   鳥は頭をゆっくり動かさない：ぴたっと止まっている → 一瞬（0.07秒ほど）で向きを変える → また止まる、のくり返し。体はほとんど動かない。ときどき羽をふくらませて、ぶるっとふるわせる。
#   前は体ごとゆっくりゆれていた（＝浮いて見える）。立つ姿の絵から頭（とくちばし）を切り分け、首の付け根を中心に頭だけを回す。体のゆれはやめた
def _atama_bunri():
    o, a_ = TATSU[0][:2]; hh, ww = a_.shape; hm = np.zeros((hh, ww), np.float32); cv2.ellipse(hm, (128, 34), (52, 38), 0, 0, 360, 1.0, -1, cv2.LINE_AA); hm[26:70, :112] = 1.0; hm = cv2.GaussianBlur(hm, (0, 0), 1.5)
    core = np.zeros((hh, ww), np.float32); cv2.circle(core, (152, 54), 30, 1.0, -1, cv2.LINE_AA); core = cv2.GaussianBlur(core, (0, 0), 4)
    base_a = a_ * (1 - hm * (1 - core)); out = {}
    for ang in range(-10, 11, 2):
        Rm = cv2.getRotationMatrix2D((150, 54), ang, 1.0); ho = cv2.warpAffine(o, Rm, (ww, hh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); ha = cv2.warpAffine(a_ * hm, Rm, (ww, hh), flags=cv2.INTER_LINEAR)
        al = np.maximum(base_a, ha); col = (o * (1 - ha[..., None]) + ho * ha[..., None]).astype(np.uint8); out[ang] = (col, al)
    return out
ATAMA = _atama_bunri()
_rk0 = np.random.RandomState(11); KUBI = [(0.0, 0)]
while KUBI[-1][0] < 40: KUBI.append((KUBI[-1][0] + _rk0.uniform(0.45, 1.5), int(_rk0.choice([-8, -4, 0, 0, 4, 6, 8]))))
def kubi(t):                                                                             # その時の頭の角度（度。偶数に丸める）：止まる → 0.07秒で変わる → 止まる
    i = max(j for j, (tt, _) in enumerate(KUBI) if tt <= t); a0 = KUBI[i - 1][1] if i else 0; a1 = KUBI[i][1]; k = smooth(seg(t, KUBI[i][0], KUBI[i][0] + 0.07)); return int(round((a0 + (a1 - a0) * k) / 2.0)) * 2
T_BURU = M['オオジシギ'] + 1.0                                                           # 羽をふくらませて、ぶるっとふるわせる（0.45秒）
ZC = 1.4; _AC = np.float32([[ZC, 0, W * 0.56 - TOP[0] * ZC], [0, ZC, H * 0.44 - TOP[1] * ZC]])
def denchu(t): return cv2.warpAffine(denchu0(t), _AC, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)   # 鳥がよく見えるように 1.4倍に切り出す
def denchu0(t):
    im = DC.copy()
    if t < T_TOBU:
        k = [p for tt, p in POSE if tt <= t][-1] if t >= POSE[0][0] else 0; tk = max([tt for tt, p in POSE if tt <= t], default=t)
        sq = 1 - 0.07 * math.exp(-(t - tk) * 14) * math.cos((t - tk) * 30)               # 姿を変えた瞬間に、体が少し沈んで戻る
        br = 1 + 0.006 * math.sin(t * 6.5)                                               # 息（ごく小さく）
        bu = seg(t, T_BURU, T_BURU + 0.45); fuku = math.sin(math.pi * bu) if 0 < bu < 1 else 0; rr_ = 1.8 * fuku * math.sin(t * 2 * math.pi * 13)   # ふくらんで、細かくふるえる
        sp = ATAMA[kubi(t)] if k == 0 else TATSU[k]; put(im, sp, TOP[0] + 8, TOP[1] + 2, SCB, anchor=TA_[k], sx=br * (1 + 0.07 * fuku), sy=sq * (2 - br) * (1 + 0.03 * fuku), rot=rr_)
        a = smooth(seg(t, M['物差し'] - 0.15, M['物差し'] + 0.2)) * (1 - seg(t, T_KAG - 0.3, T_KAG))
        if a > 0:                                                                        # 物差し（30センチ＝鳥の長さ）
            x0, y0 = TOP[0] - 112, TOP[1] - 215 - 40 * (1 - a); x1 = x0 + 200; lay = im.copy(); hh = 30
            cv2.rectangle(lay, (int(x0), int(y0)), (int(x1), int(y0) + hh), (206, 232, 246), -1, cv2.LINE_AA)
            for i in range(31):
                xx = int(x0 + 5 + (x1 - x0 - 10) * i / 30); cv2.line(lay, (xx, int(y0) + hh), (xx, int(y0) + hh - int(hh * (0.62 if i % 10 == 0 else 0.45 if i % 5 == 0 else 0.28))), (60, 70, 110), 2, cv2.LINE_AA)
            im = cv2.addWeighted(im, 1 - a, lay, a, 0)
    else:                                                                                # 飛び立つ（現実の速さ：けり出し 4 m/秒 → 9 m/秒² で加速。上向き約25度。羽ばたき1秒8回。体は 30cm＝200px）
        u = t - T_TOBU; d = (4 * u + 4.5 * u * u) * PXM; p = (u * 8.0 + 0.05) % 1.0; k = int(p * 8) % 8
        x = TOP[0] - 40 - d * math.cos(math.radians(25)); y = TOP[1] - 70 - d * math.sin(math.radians(25)) - 10 * math.sin(2 * math.pi * p)
        put(im, HANE[k], x, y, SCB * 1.02, anchor=HA[k], rot=20)
    return im
# ---- 空（鳥を追って上がり、いっしょに落ちる）----
SKY = np.zeros((H, W, 3), np.uint8)
for y in range(H): g = y / (H - 1); SKY[y] = (250 - 12 * g, 208 + 26 * g, 156 + 80 * g)
KM = [((i * 577) % 2300 - 150, -2600 + i * 310 + (i * 131) % 170, 0.8 + (i * 37 % 10) / 9.0) for i in range(13)]
# 調べたこと：高く上がりながら、しわがれ声で「ツビャーク、ツビャーク」と鳴く（1声 1〜1.5秒）→ 急降下。外側の尾羽を広げて震わせ、「ゴワゴワゴワ」と脈を打つ音 → また上へ向かって鳴きながら上がる
#   （Canon 野鳥写真図鑑・xeno-canto XC488222 の解説・BESG 2019）。速さの実測は見つからなかったので、同じ大きさのシギの目安で：上がるとき 約12 m/秒・1秒8回の羽ばたき、落ちるとき 約20 m/秒・45度（要確認）
NAKU = [T_SORA + 0.25, T_SORA + 0.85]                                                  # 鳴く時刻（短くした2声）
import yori as YR, yoria as YA
YO = YR.Yori('oojishigi'); T_Y0, T_Y1 = T_DV + 0.15, T_MESU + 0.1                     # 近づいて見せる（12月24日・作り手の指示）：急降下の途中でカメラが寄り、尾羽が扇に開いて外側の羽がふるえるのを大きく見せる
HERO = [940.0, 540.0, 0.95, -14.0]; NOBIRD = [False]
def sora(t):
    # 作り手・12月22日（夜）「ここ止まらずにずっと急降下しといて」→ 上へ戻るのをやめ、次の場面（草むらのメス）に替わるまで落ちつづける
    up = seg(t, T_SORA - 0.4, T_DV); dn = seg(t, T_DV, T_MESU + 0.6); pu = 0.0
    alt = 620 * up - 1900 * dn ** 1.15 + 500 * smooth(pu)                                # 画面が追う高さ（雲が逆へ流れる）
    drift = 420 * up + 900 * dn + 300 * pu                                               # 左へ進むぶん、雲は右へ
    im = SKY.copy()
    for x, y, s_ in KM: im = kumo(im, (x + drift) % 2500 - 300, y + alt + 1500, s_)
    if t < T_DV - 0.22:                                                                  # 上がる：羽ばたきつづけて左上へ。鳴くときは口を開けるかわりに、くちばしの先に声のしるし
        p = ((t - T_SORA) * 8.0) % 1.0; k = int(p * 8) % 8; bx, by = 1080 - 150 * up, 610 - 80 * up - 9 * math.sin(2 * math.pi * p)
        put(im, HANE[k], bx, by, 0.60, anchor=HA[k], rot=24)
        for tn in NAKU:
            a = seg(t, tn, tn + 0.45)
            if 0 < a < 1:
                for j in range(3):
                    r = 26 + 30 * j + 50 * a; lay = im.copy(); cv2.ellipse(lay, (int(bx - 6), int(by + 4)), (int(r), int(r)), 205, -24, 24, (120, 90, 80), 5, cv2.LINE_AA); im = cv2.addWeighted(im, a, lay, 1 - a, 0)
    elif t < T_DV:                                                                       # てっぺん：つばさをすぼめて、頭を下へ向ける
        v = seg(t, T_DV - 0.22, T_DV); put(im, HANE[3], 930, 530 - 20 * math.sin(v * math.pi), 0.60, anchor=HA[3], rot=24 - 60 * v)
    else:                                                                                # 落ちる：45度・尾羽を扇に広げて震わせる。音の脈に合わせて輪が出る
        u = t - T_DV; bx, by = 980 - 90 * dn, 470 + 120 * dn; n = oto_n(u)
        for i in range(11):                                                              # 流れる線（45度。速さ）
            q = (u * 2.4 + i * 0.37) % 1.0; lx = (i * 331) % (W + 600) - 300 + 700 * q; ly = H + 80 - 1300 * q; cv2.line(im, (int(lx), int(ly)), (int(lx + 95), int(ly - 95)), (255, 255, 255), 3, cv2.LINE_AA)
        for j in range(4):                                                               # 尾羽の後ろへ、音の脈が1つずつ飛んでいく
            ph = (n - j * 0.5) % 2.0 / 2.0; r = 150 + 240 * ph; lay = im.copy()
            cv2.ellipse(lay, (int(bx + 60), int(by - 75)), (int(r), int(r)), -52, -26, 26, (140, 90, 104), 9, cv2.LINE_AA); im = cv2.addWeighted(im, ph, lay, 1 - ph, 0)
        sh = 5 * math.sin(2 * math.pi * n)                                               # 体が音の脈で震える
        # 作り手・12月22日（夜）「降下中の姿がこれであってるのか確認し直して。もっとアニメーションを細かく」→ 確かめた：急降下のとき尾羽を広げていて、その尾羽が音を出す（Canon 野鳥写真図鑑の写真と説明・環境省レッドデータブック）。
        #   つばさの形までは資料に無い（要確認）。動きを細かく：落ちはじめは浅く、だんだん急に／尾羽は脈ごとに細かくふるえて、ぶれて見える／体も脈で押される
        kaku = -4 - 14 * smooth(dn); vib = math.sin(2 * math.pi * n)
        cY = YA.chika(t, T_Y0, T_Y1, 0.7, 0.5); zf = 1 + 0.85 * cY; bx, by = bx + (940 - bx) * cY, by + (540 - by) * cY
        HERO[:] = [bx, by, 0.95 * zf, kaku]
        if not NOBIRD[0]:
            if cY > 0.5: YO.kaku(im, bx + sh, by - sh, 0.95 * zf * OTIRU[0].shape[1] / 800.0, t - T_Y0 - 0.3, t, rot=kaku * 0.4 + 1.5 * vib)          # 近くの絵（寄っている途中で入れかえる）
            else:
                for dv, al_ in ((5.0, 0.28), (-5.0, 0.28)): put(im, OTIRU, bx + sh, by - sh, 0.95 * zf, rot=kaku + dv * (0.5 + 0.5 * abs(vib)), alpha=al_)   # 尾羽とつばさのぶれ
                put(im, OTIRU, bx + sh, by - sh, 0.95 * zf, rot=kaku + 2.5 * vib)
    return im
# ---- 尾羽の音（作った音。本物の録音ではない）：脈を打つうなり。脈は1秒 9回 → 14回へ速くなり、だんだん大きくなる ----
def oto_n(u): return 9 * u + 1.1 * u * u                                                 # u 秒までに打った脈の数
def oto_wav(path, sr=24000):
    import soundfile as sf
    nar, sr0 = sf.read('/tmp/narr_vv/sj13_yukkuri.wav'); nar = nar if nar.ndim == 1 else nar.mean(1); D = T_PULL - T_DV
    u = np.arange(int(D * sr0)) / sr0; n = oto_n(u); rng = np.random.RandomState(1)
    pulse = (0.5 - 0.5 * np.cos(2 * np.pi * n)) ** 1.6                                   # 脈の形
    f0 = 300 + 90 * u / D; tone = np.sin(2 * np.pi * np.cumsum(f0) / sr0) + 0.5 * np.sin(2 * np.pi * np.cumsum(f0 * 2.02) / sr0) + 0.25 * np.sin(2 * np.pi * np.cumsum(f0 * 3.1) / sr0)
    nz = rng.randn(len(u)); k = np.exp(-np.arange(-200, 201) ** 2 / (2 * 14.0 ** 2)); nz = np.convolve(nz, k / k.sum(), 'same') * 6     # 低い風の音
    env = np.clip(u / 0.25, 0, 1) * (0.35 + 0.65 * u / D) * np.clip((D - u) / 0.18, 0, 1)
    sfx = (tone * 0.55 + nz * 0.45) * pulse * env * 0.20
    out = np.zeros(max(len(nar), int((T_PULL - LEAD + 0.5) * sr0))); out[:len(nar)] += nar; i0 = int((T_DV - LEAD) * sr0); out[i0:i0 + len(sfx)] += sfx
    sf.write(path, np.clip(out, -1, 1), sr0); return path
# 作り手（2026-12-21）「草原の草むらをカメラが移動して行って、その先に草むらで動きがあって、それで鳥が出てくる」
YU = np.array((0.80, 0.86, 0.98), np.float32)
HANEY = None
TY = [(np.clip(x[0].astype(np.float32) * YU + np.array((8, 6, 14), np.float32), 0, 255).astype(np.uint8), x[1]) for x in TATSU]   # 夕方の色の鳥
HANEY = [(np.clip(x[0].astype(np.float32) * YU + np.array((8, 6, 14), np.float32), 0, 255).astype(np.uint8), x[1]) for x in HANE]
_bg = cv2.GaussianBlur(cv2.resize(FN[int(FN.shape[0] * 0.18):int(FN.shape[0] * 0.66), int(FN.shape[1] * 0.2):int(FN.shape[1] * 0.8)], (W + 400, H), interpolation=cv2.INTER_CUBIC), (0, 0), 7)
_rk = np.random.RandomState(11)
def _layer(n, y0, y1, h0, h1, w0, w1): return [(_rk.uniform(-300, 5200), _rk.uniform(y0, y1), _rk.uniform(h0, h1), _rk.uniform(w0, w1), _rk.uniform(-0.35, 0.35), _rk.uniform(0, 6.28), _rk.randint(0, 3)) for _ in range(n)]
KL = [(_layer(520, 700, 790, 150, 300, 14, 26), 0.30, [(86, 158, 150), (74, 146, 142), (96, 168, 164)]),       # 奥
      (_layer(330, 960, 1010, 130, 300, 22, 38), 0.55, [(58, 126, 118), (50, 114, 110), (66, 136, 126)]),       # 中（この後ろから鳥が出る）
      (_layer(120, 1080, 1140, 300, 560, 36, 60), 1.0, [(40, 92, 84), (34, 82, 78), (46, 102, 92)]),           # 手前
      (_layer(34, 1200, 1300, 700, 1050, 80, 130), 1.9, [(26, 56, 54), (22, 48, 48), (30, 64, 58)])]           # いちばん手前（暗く大きい。画面を横切る）
BIRDX = 1010.0; CAM1 = 2300.0
for _li in (2, 3): KL[_li] = ([b for b in KL[_li][0] if abs(b[0] - KL[_li][1] * CAM1 - BIRDX) > 330], KL[_li][1], KL[_li][2])   # 止まった所で、鳥の前に大きい草が来ないように
HIRU_ON = False
def kusa_layer(im, li, cam, t, zure=None, fuchi=False):
    bl, par, cols = KL[li]; off = cam * par
    if HIRU_ON: cols = [tuple(int(v) for v in np.clip(np.array(c, np.float32) * (0.72, 1.16, 0.86) + (10, 26, 0), 0, 255)) for c in cols]   # 夏の昼の色
    if fuchi: bl = [b for b in bl if b[2] < 200]                                         # 鳥の足もとをかくす、短い草だけ
    for x, yb, h, w, lean, ph, ci in bl:
        sx = x - off
        if sx < -200 or sx > W + 200: continue
        sway = (0.035 * math.sin(t * 1.6 + ph) + 0.015 * math.sin(t * 3.7 + ph * 2)) * h
        if zure is not None: sway += zure(sx) * h                                        # 鳥が動かす草
        tx, ty = sx + lean * h + sway, yb - h; mx, my = sx + lean * h * 0.35 + sway * 0.4, yb - h * 0.55
        cv2.fillPoly(im, [np.array([(sx - w / 2, yb), (mx - w * 0.36, my), (tx, ty), (mx + w * 0.36, my), (sx + w / 2, yb)], np.int32)], cols[ci], cv2.LINE_AA)
    if li < 3 and not fuchi: y0 = int(min(b[1] for b in bl)); cv2.rectangle(im, (0, y0), (W, H), cols[1], -1)
T_ARUKI0, T_TOMARU = T_KUSA, M['重さは'] - 0.75                                         # カメラが進む時間
T_GASA, T_DERU = M['重さは'] - 0.7, M['重さは'] - 0.2                                    # 草がゆれる → 鳥が出る
def _kan():
    """缶コーヒー（作り手・12月22日（夜）「缶コーヒーがしょぼい。もっと缶コーヒーってかんじに」）：細い缶。上と下に銀のふち・上の面にふたと口・胴は茶色に金の帯とクリーム色の札（豆のしるし）・縦の光。文字は入れない"""
    K = 4; w, h = 76 * K, 150 * K; im = np.zeros((h, w, 3), np.float32); al = np.zeros((h, w), np.float32); e = 9 * K
    cv2.rectangle(al, (0, e), (w - 1, h - e), 1.0, -1); cv2.ellipse(al, (w // 2, e), (w // 2 - 1, e), 0, 0, 360, 1.0, -1, cv2.LINE_AA); cv2.ellipse(al, (w // 2, h - e), (w // 2 - 1, e), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    im[:] = (38, 54, 92); im[int(h * 0.20):int(h * 0.27)] = (96, 170, 214); im[int(h * 0.80):int(h * 0.84)] = (96, 170, 214)                # 茶色の胴・金の帯
    cv2.ellipse(im, (w // 2, int(h * 0.54)), (int(w * 0.34), int(h * 0.19)), 0, 0, 360, (206, 230, 244), -1, cv2.LINE_AA)                      # クリーム色の札
    cv2.ellipse(im, (w // 2, int(h * 0.54)), (int(w * 0.15), int(h * 0.105)), 25, 0, 360, (44, 66, 110), -1, cv2.LINE_AA)                      # コーヒー豆
    cv2.ellipse(im, (w // 2, int(h * 0.54)), (int(w * 0.05), int(h * 0.10)), 25, 100, 260, (206, 230, 244), 3 * K, cv2.LINE_AA)
    xs = np.linspace(-1, 1, w, dtype=np.float32); sh = 0.62 + 0.38 * np.sqrt(np.clip(1 - xs * xs, 0, 1)); hl = np.exp(-((xs + 0.42) / 0.16) ** 2) * 0.30   # 丸み：はしが暗く、左寄りに縦の光
    im = im * sh[None, :, None] + 255 * hl[None, :, None]
    im[:int(e * 1.9)] = (200, 204, 210); im[h - int(e * 1.3):] = (186, 190, 198)                                                             # 上と下の銀のふち
    cv2.ellipse(im, (w // 2, e), (w // 2 - 2, e - 1), 0, 0, 360, (226, 228, 232), -1, cv2.LINE_AA); cv2.ellipse(im, (w // 2, e), (w // 2 - 5 * K, e - 3 * K // 2), 0, 0, 360, (170, 174, 182), K, cv2.LINE_AA)   # 上の面
    cv2.ellipse(im, (w // 2 + 6 * K, e + K), (9 * K, 3 * K), 0, 0, 360, (120, 124, 134), -1, cv2.LINE_AA); cv2.ellipse(im, (w // 2 - 8 * K, e), (6 * K, 2 * K), 0, 0, 360, (150, 154, 162), K, cv2.LINE_AA)       # 飲み口とつまみ
    im = np.clip(im, 0, 255).astype(np.uint8); return (cv2.resize(im, (76, 150), interpolation=cv2.INTER_AREA), cv2.resize(al, (76, 150), interpolation=cv2.INTER_AREA))
KAN = _kan()
def kusa(t, tobu=None):
    g = seg(t, T_ARUKI0, T_TOMARU); cam = CAM1 * (g - 0.5 * g * g) * 2            # 草の中を右へ進む。だんだん遅くなって止まる
    im = _bg[:, int(200 + cam * 0.04):int(200 + cam * 0.04) + W].copy()
    kusa_layer(im, 0, cam, t)
    d = seg(t, T_DERU, T_DERU + 0.5); w = t - T_DERU                                    # 鳥：草の後ろから頭を上げ、2歩あるいて、あたりを見る
    ga = max(t - T_GASA, 0); amp = 0.16 * math.exp(-ga * 1.6) * math.sin(ga * 17) if t > T_GASA else 0   # がさがさ：鳥のいる所の草だけ大きくゆれて、おさまる
    zu = (lambda sx: amp * math.exp(-((sx - BIRDX) / 190.0) ** 2)) if amp else None
    kusa_layer(im, 1, cam, t, zu)
    FY = 968
    if tobu is not None:                                                                 # 次の場面（sj14）：かがんで、飛び立つ（体 30cm＝410px の縮尺で、現実の速さ）
        if tobu < 0: put(im, TY[3], BIRDX - 110, FY, 1.25, anchor=TA_[3])
        else:
            dd = (4 * tobu + 4.5 * tobu * tobu) * 410 / 0.30; p = (tobu * 8.0 + 0.05) % 1.0; k = int(p * 8) % 8
            put(im, HANEY[k], BIRDX - 200 - dd * 0.9, FY - 230 - dd * 0.44 - 14 * math.sin(2 * math.pi * p), 1.25, anchor=HA[k], rot=20)
    elif t > T_GASA and d > 0:
        walk = seg(t, T_DERU + 0.3, T_DERU + 1.3); DIST = 1.5 * ARU_C * 1.25; wk = walk - 0.12 * math.sin(2 * math.pi * walk) / math.pi   # 歩きだしと止まりぎわを少しゆるく
        k = 0 if w < 1.5 else (1 if w < 2.3 else (0 if w < 2.9 else 2)); bob = 1.5 * math.sin(t * 2.4)
        if d < 0.6: put(im, TY[3], BIRDX, FY + 60 * (1 - d / 0.6), 1.25, anchor=TA_[3], sy=0.6 + 0.4 * d / 0.6)      # かがんだ姿で、草の中から体を起こす
        elif w < 1.5: KARADA_SAVE = globals()['KARADA']; globals()['KARADA'] = (TY[0][0], KARADA_SAVE[1]); aruku_tori(im, BIRDX - DIST * wk, FY, 1.25, 1.5 * wk, tatsu=smooth(seg(walk, 0.86, 1.0))); globals()['KARADA'] = KARADA_SAVE
        else: put(im, TY[k], BIRDX - DIST, FY - bob, 1.25, anchor=TA_[k])
    kusa_layer(im, 1, cam, t, zu, fuchi=True)
    c = seg(t, T_CAN, T_CAN + 0.3) if tobu is None else 1
    if c > 0:                                                                            # 缶（同じ縮尺：高さ約10センチ＝150px）。上から落ちてきて、1回はずんで止まる
        b = 1 - c; hop = 260 * b * b - 14 * math.sin(math.pi * min(c * 1.6, 1)) * (c > 0.62)
        shadow_y = 1012; cv2.ellipse(im, (int(BIRDX + 228), shadow_y), (int(46 * (0.5 + 0.5 * c)), 7), 0, 0, 360, (60, 80, 70), -1, cv2.LINE_AA)
        put(im, KAN, BIRDX + 228, 1010 - hop, 1.0, anchor=(38, 148))
    kusa_layer(im, 2, cam, t, zu); kusa_layer(im, 3, cam, t)
    return im
# ---- 歩く（作り手 2026-12-22「動いてるように見えて足とか動いてないから、ちゃんと現実通りに動くアニメーションを」）----
#   立つ姿の絵から足を消し、足だけを計算で描く：腰 → かかと（後ろへ曲がる関節）→ 足先の2本の骨。地面についている足は体に対して後ろへ送られ（その間、足は地面の同じ所から動かない）、
#   上げた足は弧をえがいて前へ。左右は半歩ずれる。体の進みは足の送りと同じ長さ（1回りで ARU_C）にして、足がすべらないようにする。体は1歩ごとに少し沈む
_o, _a = TATSU[0][:2]; _ar = _a.copy(); _ar[147:] = 0; KARADA = (_o, _ar); ASHI_C = tuple(int(v) for v in np.median(_o[150:185][_a[150:185] > 0.8], axis=0))
ARU_S, ARU_D = 46.0, 0.6; ARU_C = ARU_S / ARU_D                       # 1歩の送り（絵の中の px）・地面についている割合 → 1回りで進む長さ
def _ashi1(ph, tatsu):
    """足先の位置（腰から見て。x＝前が負、y＝下が正）と、足先の向き"""
    ph %= 1.0
    if ph < ARU_D: fx = -ARU_S / 2 + ARU_S * ph / ARU_D; fy = 0.0; tw = 0.0                      # 地面：前から後ろへ
    else: q = (ph - ARU_D) / (1 - ARU_D); fx = ARU_S / 2 - ARU_S * (q * q * (3 - 2 * q)); fy = -15 * math.sin(math.pi * q); tw = 0.9 * math.sin(math.pi * q)   # 上げて前へ。足先はたれる
    return fx * (1 - tatsu), fy * (1 - tatsu), tw * (1 - tatsu)
def aruku_tori(im, x, y, sc, ph, tatsu=0.0, rot=0.0):
    ax, ay = TA_[0]; L1, L2 = 31.0, 30.0; bob = 2.2 * (1 - tatsu) * math.cos(4 * math.pi * ph)
    P = lambda px, py: (x + (px - ax) * sc, y + (py - ay) * sc)
    for j, (hx, dark) in enumerate(((208.0, 0.8), (196.0, 1.0))):                               # 奥の足（少し暗く）→ 手前の足
        fx, fy, tw = _ashi1(ph + 0.5 * j, tatsu); hip = (hx, 141.0 + bob); foot = (hx + fx - 4, 190.0 + fy)
        dx, dy = foot[0] - hip[0], foot[1] - hip[1]; d = min(math.hypot(dx, dy), L1 + L2 - 0.5); a0 = math.atan2(dy, dx); a1 = math.acos((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))
        knee = (hip[0] + L1 * math.cos(a0 - a1), hip[1] + L1 * math.sin(a0 - a1))                # かかとは後ろ（尾のほう）へ曲がる
        col = tuple(int(c * dark) for c in ASHI_C); th = max(2, int(round(5.2 * sc)))
        cv2.line(im, tuple(int(v) for v in P(*hip)), tuple(int(v) for v in P(*knee)), col, th + 1, cv2.LINE_AA); cv2.line(im, tuple(int(v) for v in P(*knee)), tuple(int(v) for v in P(*foot)), col, th, cv2.LINE_AA)
        for ang, ln in ((math.pi + 0.12, 15), (math.pi + 0.5, 13), (math.pi - 0.28, 13), (0.25, 7)):   # 指：前へ3本・後ろへ1本
            aa = ang - tw if abs(ang) > 1 else ang + tw; cv2.line(im, tuple(int(v) for v in P(*foot)), tuple(int(v) for v in P(foot[0] + ln * math.cos(aa), foot[1] + 4 - ln * math.sin(aa) * 0.5 + 4 * tw)), col, max(2, th - 2), cv2.LINE_AA)
    put(im, KARADA, x, y + bob * sc, sc, anchor=TA_[0], rot=rot + 1.2 * (1 - tatsu) * math.sin(4 * math.pi * ph))
# ---- 子育て（作り手 2026-12-22「子育ての場面もほしい」）：昼の草むらを、母鳥のあとから ひなが3羽ついて歩く。1羽はつつくのに夢中で遅れて、小走りで追いつく ----
#   出典：ヒナはかえるとすぐ巣を離れ、メス親とともに草原を歩いて食べる（環境省レッドデータブック 2026）
def _mag(path):
    t_ = cv2.imread(path).astype(np.float32); al = np.clip(1 - (np.minimum(t_[..., 0], t_[..., 2]) - t_[..., 1]) / 110.0, 0, 1); m = (al > 0.5).astype(np.uint8)
    n, l, st, c = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((15, 15), np.uint8))); bx = sorted([tuple(int(v) for v in st[i][:4]) for i in range(1, n) if st[i][4] > 3000], key=lambda r: r[0])
    col = np.clip((t_ - (1 - al[..., None]) * np.array((255, 0, 255), np.float32)) / np.maximum(al[..., None], 0.3), 0, 255).astype(np.uint8)
    return [(col[y:y + h, x:x + w].copy(), cv2.GaussianBlur(al[y:y + h, x:x + w], (0, 0), 0.7)) for x, y, w, h in bx]
HINA = _mag(AI + 'sj13_hina.png'); HF = [TR.ashi(x) for x in HINA]; assert len(HINA) == 5, len(HINA)   # 歩く2コマ・立つ・つつく・小走り
SCH = 150.0 / HINA[0][0].shape[1]                                # ひなは母鳥の4割ほどの大きさ
_bgh = cv2.GaussianBlur(cv2.resize(FK[int(FK.shape[0] * 0.18):int(FK.shape[0] * 0.66), int(FK.shape[1] * 0.2):int(FK.shape[1] * 0.8)], (W + 400, H), interpolation=cv2.INTER_CUBIC), (0, 0), 7)
HIRU = np.array((0.72, 1.16, 0.86), np.float32)
MFX, T_MW, MV = 1250.0, 4.5, 150.0                                                      # メスの立つ所・歩きだす時刻（場面の頭から）・歩く速さ px/秒
def _kaminari(im, u, a):
    """左半分の板：雷（作り手・12月22日（夜）「雷シギとかの話の時、画面半分を雷のアニメーションを出して」）。暗い雲から、いなずまが3回落ちる。落ちた瞬間は板の中が明るくなる"""
    ox = 0; lay = im.copy(); x0, y0, x1, y1 = 40, 50, 900, 950; C0 = (58, 40, 44)
    cv2.rectangle(lay, (x0 + 30, y0), (x1 - 30, y1), C0, -1); cv2.rectangle(lay, (x0, y0 + 30), (x1, y1 - 30), C0, -1)
    for px, py in ((x0 + 30, y0 + 30), (x1 - 30, y0 + 30), (x0 + 30, y1 - 30), (x1 - 30, y1 - 30)): cv2.circle(lay, (px, py), 30, C0, -1, cv2.LINE_AA)
    fl = 0.0
    for n, (tb, bx) in enumerate(((0.45, 420), (1.15, 600), (1.8, 330))):
        e = u - tb
        if 0 <= e < 0.34:
            fl = max(fl, math.exp(-e * 9)); r = np.random.RandomState(40 + n); pts = [(bx + ox, 330)]
            while pts[-1][1] < 860: pts.append((pts[-1][0] + r.randint(-70, 71), pts[-1][1] + r.randint(50, 110)))
            vis = max(2, int(len(pts) * min(e / 0.06, 1))); pp = np.array(pts[:vis], np.int32)                     # 上から下へ走る
            cv2.polylines(lay, [pp], False, (150, 220, 255), 26, cv2.LINE_AA); cv2.polylines(lay, [pp], False, (225, 250, 255), 11, cv2.LINE_AA)
    if fl > 0: m = np.zeros((H, W), np.uint8); cv2.rectangle(m, (max(x0, 0), y0), (max(x1, 1), y1), 255, -1); lay = np.where(m[..., None] > 0, np.clip(lay.astype(np.float32) + 70 * fl, 0, 255).astype(np.uint8), lay)
    for cx, cy, r_ in ((230, 250, 110), (370, 200, 140), (540, 215, 150), (690, 250, 115), (460, 290, 170), (300, 300, 120), (620, 300, 130)):   # 雲（板の上のほう）
        cv2.circle(lay, (cx + ox + int(6 * math.sin(u * 0.8 + cx)), cy), r_, tuple(int(c + 26 * fl) for c in (104, 86, 92)), -1, cv2.LINE_AA)
    for i in range(26):                                                                    # 雨
        q = (u * 1.9 + i * 0.137) % 1.0; rx = 90 + (i * 131) % 760 + ox; ry = 400 + 520 * q; cv2.line(lay, (rx, int(ry)), (rx - 14, int(ry + 44)), (150, 132, 136), 3, cv2.LINE_AA)
    return TS.pon(im, lay, (40, 50, 900, 950), a)
def mesu(t):
    """メスが聞いている。空の急降下（sora）から、落ちる鳥を追って草むらへ降りてきた続き。
       オスの動きは1本の線でつなぐ（作り手・12月22日（夜）「奥の鳥が消えたり、急降下のはずなのに横に飛んでたり不自然」）：
       ①奥で斜め45度に落ちる → ②羽ばたいて左上へ上がり、画面の上へ抜ける → ③右上から、近くを斜め45度に落ちてくる（メスのすぐ後ろ上）→ ④地面の手前で引きおこして、左上へ抜ける
       メス：音に気づいて見上げる → 上がるのを目で追う → 2回めは思わず身をかがめる → 体を起こして、左へ歩きだす（そのまま子育ての場面の母鳥になる）"""
    global HIRU_ON
    u = t - T_MESU; im = _bgh[:, 200:200 + W].copy(); HIRU_ON = True; kusa_layer(im, 0, CAM1, t); kusa_layer(im, 1, CAM1, t)
    def wa(ox, oy, n, sc):
        nonlocal im
        for j in range(3):
            ph = (n - j * 0.5) % 2.0 / 2.0; r = (50 + 90 * ph) * sc; lay = im.copy(); cv2.ellipse(lay, (int(ox + 20 * sc), int(oy - 26 * sc)), (int(r), int(r)), -52, -26, 26, (150, 110, 120), max(int(4 * sc), 2), cv2.LINE_AA); im = cv2.addWeighted(im, ph, lay, 1 - ph, 0)
    if 0.45 <= u < 1.2: d = (u - 0.45) / 0.75; ox, oy = 1130 - 230 * d, 250 + 270 * d; wa(ox, oy, oto_n(u), 1.0); put(im, OTIRU, ox, oy, 0.34, rot=-14)   # ①（空の場面で落ちていた鳥の続き。カメラが引いたぶん小さい）
    elif 1.2 <= u < 2.5:                                                                                                                             # ②
        d = (u - 1.2) / 1.3; ox = 900 - 420 * d; oy = 460 + 70 * math.sin(math.pi * min(d * 2.2, 1)) * (1 - d) - 620 * d ** 1.5; p = (u * 8.0) % 1.0; k = int(p * 8) % 8
        put(im, HANE[k], ox, oy, 0.24, anchor=HA[k], rot=-10 + 38 * smooth(min(d * 2, 1)))
    if 2.6 <= u < 3.75: d = (u - 2.6) / 1.15; ox, oy = 2000 - 640 * d, -120 + 640 * d; wa(ox, oy, oto_n(d * 1.3), 1.7); put(im, OTIRU, ox, oy, 0.62, rot=-14)   # ③ 45度
    elif 3.75 <= u < 4.9:                                                                                                                            # ④
        d = (u - 3.75) / 1.15; ox = 1360 - 760 * d; oy = 520 + 60 * math.sin(math.pi * min(d * 2.5, 1)) * (1 - d) - 700 * d ** 1.6; p = (u * 8.0) % 1.0; k = int(p * 8) % 8
        put(im, HANE[k], ox, oy, 0.5, anchor=HA[k], rot=-12 + 40 * smooth(min(d * 2, 1)))
    if u < T_MW:
        cuts = (0, 0.3, 1.35, 2.55, 3.15, 3.8); k = (0, 2, 1, 0, 3, 0)[max(i for i, c in enumerate(cuts) if c <= u)]; tk = max(c for c in cuts if c <= u)
        sq = 1 - 0.06 * math.exp(-max(u - tk, 0) * 14) * math.cos(max(u - tk, 0) * 30)
        sp = ATAMA[kubi(t)] if k == 0 else TATSU[k]; hidari = (k == 1) or u >= 3.8          # 音のほう（右上）を見る。上がるのを追うとき・通りすぎたあとは左
        if not hidari: sp = (sp[0][:, ::-1], sp[1][:, ::-1])
        ax = TA_[k][0] if hidari else (sp[0].shape[1] - TA_[k][0])
        put(im, sp, MFX, 968, 1.25, anchor=(ax, TA_[k][1]), sy=sq, sx=2 - sq)
    else: w = u - T_MW; aruku_tori(im, MFX - MV * w, 968, 1.25, MV * w / (ARU_C * 1.25))
    kusa_layer(im, 1, CAM1, t, None, True); kusa_layer(im, 3, CAM1, t); HIRU_ON = False
    a = smooth(seg(t, M['雷のような'] - 0.25, M['雷のような'] + 0.15)) * (1 - smooth(seg(t, M['夏のあいだ'] - 0.45, M['夏のあいだ'] - 0.1)))
    if a > 0.03: im = _kaminari(im, t - (M['雷のような'] - 0.25), a)
    return im
def hina(t):
    global HIRU_ON
    u = t - T_HINA; im = _bgh[:, 200:200 + W].copy(); FY = 968; cam = CAM1; HIRU_ON = True
    kusa_layer(im, 0, cam, t); kusa_layer(im, 1, cam, t)
    w0 = T_HINA - T_MESU - T_MW; mx = MFX - MV * w0 - 110 * u                               # 母鳥：メスの場面で歩きだした鳥が、そのまま歩きつづける（場面を切らない）
    aruku_tori(im, mx, FY, 1.25, (MV * w0 + 110 * u) / (ARU_C * 1.25)); deru = lambda j: smooth(seg(u, 0.15 + 0.3 * j, 0.6 + 0.3 * j))
    for j in range(3):                                                                    # ひな：母鳥の後ろに間をあけて。歩く2コマを速く入れかえる
        hx = mx + 330 + 190 * j + 14 * math.sin(u * 2.3 + j * 2); k = int(u * 7 + j * 0.5) % 2; hop = 5 * abs(math.sin(2 * math.pi * 3.5 * u + j))
        if j == 2:                                                                        # 3羽め：つつくのに夢中で遅れ、小走りで追いつく
            stop_x = MFX - MV * w0 - 110 * 0.9 + 710; late = seg(u, 0.9, 2.0); dash = smooth(seg(u, 2.0, 2.9))
            if u < 0.9: pass
            elif late < 1: hx = stop_x; k = 3 if int(u * 4) % 2 else 2; hop = 0
            else: hx = stop_x + (mx + 710 - stop_x) * dash; k = 4 if dash < 1 else k; hop = 9 * abs(math.sin(2 * math.pi * 6 * u)) if dash < 1 else hop
        dj = deru(j)
        if dj > 0: put(im, HINA[k], hx, FY + 2 - hop + 46 * (1 - dj), SCH, anchor=HF[k], sy=0.5 + 0.5 * dj)          # 草の中から顔を出す
    kusa_layer(im, 1, cam, t, None, True); kusa_layer(im, 3, cam, t); HIRU_ON = False
    return im
SIRO = np.full((H, W, 3), 255, np.uint8)
def frame(t):
    if t < T_CU:                                                                         # 広い風景 → 電柱の1本へ寄る
        fr, (qx, qy) = fukei(t, -70 + 140 * min(t, T_ZOOM) / T_ZOOM)
        if t < 0.35: k = seg(t, 0, 0.35); fr = cv2.addWeighted(SIRO, 1 - k, fr, k, 0)       # 飛びこんだ白い光が引くと、牧草地
        if t > T_ZOOM:
            v = seg(t, T_ZOOM, T_CU); z = 1 + 8 * v ** 2.2; fr = cv2.warpAffine(fr, np.float32([[z, 0, W / 2 - (W / 2 + (qx - W / 2) * min(v * 1.6, 1)) * z], [0, z, H / 2 - (H / 2 + (qy - H / 2) * min(v * 1.6, 1)) * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            k = smooth(seg(v, 0.45, 1.0))
            if k > 0:
                z2 = 1.35 - 0.35 * smooth(v); d = cv2.warpAffine(denchu(t), np.float32([[z2, 0, W * 0.56 * (1 - z2)], [0, z2, H * 0.44 * (1 - z2)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); fr = cv2.addWeighted(fr, 1 - k, d, k, 0)
        return fr
    if t < T_SORA: return denchu(t)
    if t < T_SORA + 0.4: return TS.tate(denchu(t), sora(t), smooth(seg(t, T_SORA, T_SORA + 0.4)), ue=True)       # 飛び立った鳥を追って、カメラが空へ上がる
    if t < T_MESU: return sora(t)
    if t < T_MESU + 0.45:                                                                                        # 作り手・12月25日「場面が映るところ手抜き。もっと自然なカメラの移動で」→ 落ちる鳥をカメラが追って下を向く：空が上へ流れ、下から草むら。鳥は画面に残ったまま小さくなって奥へ
        k = smooth(seg(t, T_MESU, T_MESU + 0.45)); NOBIRD[0] = True; a_ = sora(t); NOBIRD[0] = False; fr = TS.tate(a_, mesu(t), k, ue=False); x0, y0, s0, r0 = HERO
        put(fr, OTIRU, x0 + (1130 - x0) * k, y0 + (250 - y0) * k, s0 + (0.34 - s0) * k, rot=r0 + (-14 - r0) * k); return fr
    if t < T_HINA: return mesu(t)
    if t < T_NATSU: return hina(t)                                                       # メスが歩いていくと、後ろの草からひなが出てくる（同じ草むら）
    if t < T_KUSA + 0.5:                                                                 # 同じ風景のまま、夏の昼 → 夏の終わりの夕方
        u = t - T_NATSU; ks = smooth(seg(t, T_NATSU + 0.25, T_KUSA - 0.3)); fr, _ = fukei(t, 40 - 22 * u, ks)
        if t < T_NATSU + 0.35: k = smooth(seg(t, T_NATSU, T_NATSU + 0.35)); fr = cv2.addWeighted(hina(t), 1 - k, fr, k, 0)
        if t >= T_KUSA: k = smooth(seg(t, T_KUSA, T_KUSA + 0.5)); z = 1 + 1.6 * k * k; fr = cv2.warpAffine(fr, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * 0.86 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REPLICATE); fr = cv2.addWeighted(fr, 1 - k, kusa(t), k, 0)   # 手前の草へ降りていく
        return fr
    return kusa(t)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj13_v.mp4'
    encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD, oto_wav('/tmp/narr_vv/sj13_mix.wav'))
