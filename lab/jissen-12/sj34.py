# sj34「キョクアジサシ（月へ行く鳥）」（4-22）。作り手「地球と月の間を3往復ってまじ？かなり衝撃」→ 結びの数秒だった話を1場面に
# 昔の人は鳥は月へ → 1-5 の月の絵／けれどキョクアジサシ…100グラム → 夏の北極の浜に立つ（鳴く・羽づくろい）／大西洋を南へ → 飛び立ち、地図：グリーンランドから南極の海へ
# そこはちょうど夏 → 南極の海を飛ぶ／半年後にはまた北極へ → 地図：北へ戻る線／1年に…7万キロ → 地図の全体（行きと帰り）／30年以上 → 北極の浜に降りる
# 一生ぶん…3往復 → 地球と月のあいだを3往復／本当の話は → そのまま
# 語りはこちらの案。数字：1年に平均7万900キロ・寿命は長いと34年・一生で約240万キロ（Egevang ほか 2010・PNAS）。要確認：道すじはおおよそ（S字の形だけ合わせた）。地球と月の図は縮尺どおりではない
from dougu import *
M, T_END = narr('sj34', tail=0.7)
class Aji(Tori): HORD = [0, 1, 3, 2, 3, 1]      # 絵の並びが 上・少し上・下・少し下
AJ = Aji('sj34_ajisashi.png'); HOK, NAN = bg('sj34_hokkyoku.png'), bg('sj34_nankyoku.png'); TSUKI = cv2.resize(cv2.imread(AI + 'sj04_yoru.png'), (W, H), interpolation=cv2.INTER_CUBIC)
C = Chizu(-180.0, 180.0, -80.0, 82.0, 12.0)
MINAMI = C.michi([(-22, 72), (-30, 60), (-35, 48), (-24, 22), (-16, 5), (-6, -20), (-2, -40), (-20, -60), (-40, -68)]); KITA = C.michi([(-40, -68), (-15, -50), (-5, -35), (-25, -10), (-45, 15), (-46, 35), (-36, 55), (-22, 72)])
T_HOK, T_TOBU, T_MAP, T_NAN, T_MAP2, T_ZEN, T_ORI, T_AJI = M['けれど'] - 0.2, M['大西洋'] - 0.35, M['大西洋'] + 0.35, M['そこは'] - 0.15, M['そして半年'] + 0.35, M['1年に'] - 0.1, M['この鳥は'] - 0.2, M['一生ぶん'] - 0.2
def hama(t, shu=True):
    im = HOK.copy(); br = 1 + 0.012 * math.sin(t * 4.4)
    AJ.tatsu(im, 520, 800, 0.3, 2 if (t * 0.6) % 3 > 1.6 else 0, muki=-1, sy=br); AJ.tatsu(im, 1560, 770, 0.26, 1 if (t * 0.5 + 1) % 3 > 2 else 0, sy=br)
    return im
def hokkyoku(t):
    im = hama(t); w = t - T_HOK; k = 0 if w < 0.9 else (3 if w < 1.7 else (1 if w < 2.6 else (2 if t < M['夏の北極'] + 0.7 else 0)))
    if t < T_TOBU: AJ.tatsu(im, 1040, 930, 0.92, k, sy=1 + 0.014 * math.sin(t * 4.4), rot=1.5 * math.sin(t * 9) if k == 3 else 0)
    else: AJ.tatsu_tobu(im, t, T_TOBU, (1040, 930), 0.92, v=6.5)
    return im
def chizu(t):
    g1 = smooth(seg(t, T_MAP, T_NAN - 0.1)); g2 = smooth(seg(t, T_MAP2, T_ZEN - 0.2)); zen = smooth(seg(t, T_ZEN, T_ZEN + 0.8))
    p = ou(KITA, g2) if t >= T_MAP2 else ou(MINAMI, g1); c0 = C.XY(-20, 0); z = 1.0 + (0.556 - 1.0) * zen
    im, P = C.view(p[0] + (c0[0] - p[0]) * zen, p[1] + (c0[1] - p[1]) * zen, z)
    sen(im, P, MINAMI, g1, dot=t < T_MAP2)
    if t >= T_MAP2: sen(im, P, KITA, g2, hamon_u=seg(t, T_ZEN + 0.8, T_ORI) if g2 >= 1 else None)
    return im
import yori as YR
YJ = YR.Yori('ajisashi')                                             # 近づいて見せる（12月24日・作り手の指示）：南極の海で、空中で止まってねらい → 飛びこむ → 魚をくわえて上がる
def nankyoku(t):
    t0 = T_NAN - 0.2; e = smooth(seg(t, t0, t0 + 0.75)); zf = 1 + 0.45 * e; im = cv2.warpAffine(NAN, np.float32([[zf, 0, 900 * (1 - zf)], [0, zf, 700 * (1 - zf)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)   # カメラが海へ寄る
    u = seg(t, t0, T_MAP2 + 0.4); AJ.tobu(im, 2500 - 2300 * u, 250 - 40 * math.sin(math.pi * u), 0.34 * zf, t, ph=0.4, hz=4.5)
    sc = 0.62 + 0.9 * e; x, y = 2150 - 1250 * e, 380 + 60 * e
    if e < 0.55: AJ.tobu(im, x, y, sc, t, hz=4.5, rot=-4)                # 遠くから近づいてくる
    else: YJ.kaku(im, x + 60, y + 40, sc * AJ.sp[4][0].shape[1] / 760.0, (t - t0 - 0.42) * 1.75, t, kurikaesu=False)   # 近くの絵（近づいてくる途中で入れかえる）
    return im
def kaeri(t):
    im = hama(t); AJ.oriru(im, t, T_ORI + 0.1, T_ORI + 1.5, (2050, 260), (1040, 930), 0.92); return im
def aji(t):
    im = np.full((H, W, 3), (58, 28, 22), np.uint8); e, m = (420, 560), (1560, 480); cv2.circle(im, e, 150, (200, 140, 60), -1, cv2.LINE_AA); cv2.ellipse(im, (e[0] - 30, e[1] - 20), (70, 90), 20, 0, 360, (110, 170, 90), -1, cv2.LINE_AA); cv2.ellipse(im, (e[0] + 60, e[1] + 50), (40, 50), -30, 0, 360, (110, 170, 90), -1, cv2.LINE_AA)
    cv2.circle(im, m, 60, (232, 236, 240), -1, cv2.LINE_AA); cv2.circle(im, (m[0] - 18, m[1] - 12), 14, (210, 216, 224), -1, cv2.LINE_AA)
    u = seg(t, M['240万'] - 0.1, M['本当の話'] - 0.2) * 3; n = int(u); f = u - n; x0, x1 = e[0] + 170, m[0] - 80
    for i in range(min(n, 3) + (1 if n < 3 else 0)):
        ff = 1.0 if i < n else f; yy = 520 + 30 * (i - 1); pts = []
        for s in np.linspace(0, ff, 60): tri = 1 - abs(2 * s - 1); pts.append((x0 + (x1 - x0) * tri, yy - 90 * math.sin(math.pi * tri) * (1 if s < 0.5 else -1) * 0.5))
        cv2.polylines(im, [np.array(pts, np.int32)], False, (150, 220, 255), 4, cv2.LINE_AA)
        if i == n and n < 3: AJ.tobu(im, pts[-1][0], pts[-1][1], 0.2, t, hz=5, muki=-1 if f < 0.5 else 1)
    if n >= 3: AJ.tobu(im, x0, 520 + 30, 0.2, t, hz=5)
    return im
def frame(t):
    if t < T_HOK + 0.35: return toke(TSUKI, hokkyoku(max(t, T_HOK)), smooth(seg(t, T_HOK, T_HOK + 0.35)))
    if t < T_MAP + 0.3: return toke(hokkyoku(t), chizu(t), smooth(seg(t, T_MAP, T_MAP + 0.3)))
    if t < T_NAN + 0.3: return toke(chizu(t), nankyoku(t), smooth(seg(t, T_NAN, T_NAN + 0.3)))
    if t < T_MAP2 + 0.3: return toke(nankyoku(t), chizu(t), smooth(seg(t, T_MAP2, T_MAP2 + 0.3)))
    if t < T_ORI + 0.3: return toke(chizu(t), kaeri(t), smooth(seg(t, T_ORI, T_ORI + 0.3)))
    return toke(kaeri(t), aji(t), smooth(seg(t, T_AJI, T_AJI + 0.35)))
if __name__ == '__main__': run(frame, T_END, 'sj34')
