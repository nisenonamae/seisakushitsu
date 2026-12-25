# sj08「穂先から地図のナイルへ」
# 言葉と画面
#   しかもこの槍、鉄の穂先を         → 暗い台の上の槍。穂先の大写し（鉄の面を光がすべる）
#   動物の腱でくくり付けた作りで     → カメラが少し右へ。ひもの巻きが見える
#   ヨーロッパの物ではありません     → カメラが引く。槍は左へ、右に地図が出る。槍の先がドイツ（鳥が降りた所の点）を指し、ヨーロッパが色づく →「ありません」で色がさめる
#   アフリカの                       → 地図が南へ動く。アフリカが色づく。槍が向きを変えはじめる
#   ナイル川の上流あたりで           → ナイル川が河口から上流（南）へ引かれていき、上流のあたりで輪が光る。槍の先がそこを指す
#   使われている物と、見られています → そのまま、輪がゆっくり脈うつ
# 地図の形は Natural Earth（50m の陸・湖・川、110m の国）。文字は入れない（作り手：画面の文字は無し）
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import modoru as MO
import chizu_e as CE_
import shirushi as SH
import zenza3 as Z3
from kumi import encode, put, load, keyG, comps
from zenza3 import seg, smooth
from scipy.interpolate import PchipInterpolator as _P
W, H, FPS = 1920, 1080, 30
def _narr8():
    # この台本は共通の道具（dougu）からも読まれる。ほかのログの手元の声が前の版（印に「くくり付けて」が無い）でも止まらないよう、持ち寄りの新しい方を使う（12月25日・ログ C）
    for p in ('/tmp/narr_vv/sj08_yukkuri.json', os.path.join(Z3.AI, '../narr/sj08_yukkuri.json')):
        if os.path.exists(p):
            n = json.load(open(p))['all']
            if 'くくり付けて' in n['marks']: return n
    m = dict(しかも=0.0, 鉄の穂先=1.07, くくり付けて=1.71, 動物の腱=2.553, 筋肉と骨=3.467, 丈夫な=4.473, 細く裂いて=5.44, ひもに=5.943, ヨーロッパの=6.944, ありません=7.875, アフリカの=8.587, ナイル川=9.066, 上流=9.577, 使われて=10.223, 見られて=11.044); return {'marks': m, 'dur': 11.6937}
N = _narr8(); LEAD = 0.4
GAP = 0.0   # 作り手・12月22日「作りで の後の間をなくして」（前は 1.3）                                                             # 腱の図を見せるぶん、「ヨーロッパの」の前に語りの間を足す（画面は動いている）
M = {w: LEAD + v + (GAP if v >= N['marks']['ヨーロッパの'] else 0) for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + GAP + 0.35
def _gapwav():
    if not os.path.exists('/tmp/narr_vv/sj08_yukkuri.wav') or 'くくり付けて' not in open('/tmp/narr_vv/sj08_yukkuri.json').read(): return
    import soundfile as sf
    a, sr = sf.read('/tmp/narr_vv/sj08_yukkuri.wav'); c0 = int((N['marks']['ヨーロッパの'] + 0.05) * sr)
    # 切る所は、「作りで、」の読点の無音のまん中（作り手・12月22日「2-4 音声が途中で途切れてる」：読点をなくした文を言葉の途中で切っていた → 読点を戻し、いちばん静かな所で切る）
    e = np.convolve(np.abs(a if a.ndim == 1 else a.mean(axis=1)), np.ones(int(0.04 * sr)) / int(0.04 * sr), 'same'); lo = c0 - int(0.45 * sr); c = lo + int(np.argmin(e[lo:c0 + int(0.05 * sr)])); print('sj08 間を入れる所', round(c / sr, 3), '大きさ', float(e[c]))
    sf.write('/tmp/narr_vv/sj08g.wav', np.concatenate([a[:c], np.zeros((int(GAP * sr),) + a.shape[1:], a.dtype), a[c:]]), sr)
_gapwav()
NE = '/home/claude/data_ne/'
# ---- 地図（経度 -22〜58・緯度 -14〜64。1度＝PD px） ----
L0, L1, B0, B1, PD = -50.0, 92.0, -18.0, 68.0, 30.0; KX = math.cos(math.radians(25))
MW, MH = int((L1 - L0) * PD * KX), int((B1 - B0) * PD)
def XY(lon, lat): return ((lon - L0) * PD * KX, (B1 - lat) * PD)
def _polys(geom):
    if geom['type'] == 'Polygon': return [geom['coordinates']]
    if geom['type'] == 'MultiPolygon': return geom['coordinates']
    return []
def _fill(mask, geom, v=255):
    for poly in _polys(geom):
        ext = poly[0]
        if max(p[0] for p in ext) < L0 - 5 or min(p[0] for p in ext) > L1 + 5 or max(p[1] for p in ext) < B0 - 5 or min(p[1] for p in ext) > B1 + 5: continue
        cv2.fillPoly(mask, [np.array([XY(*p[:2]) for p in ext], np.float32).round().astype(np.int32)], v, cv2.LINE_AA)
        for hole in poly[1:]: cv2.fillPoly(mask, [np.array([XY(*p[:2]) for p in hole], np.float32).round().astype(np.int32)], 0, cv2.LINE_AA)
_CH = {}
def chizu5():
    """画面いっぱいの地図（5版）。重いので、2-4 を描くときだけ作る（この台本は共通の道具からも読まれる）→ [ふつう, ヨーロッパを目立たせた, アフリカを目立たせた]"""
    if _CH: return _CH['t']
    LAND = np.zeros((MH, MW), np.uint8); EUR = np.zeros((MH, MW), np.uint8); AFR = np.zeros((MH, MW), np.uint8)
    for f in json.load(open(NE + 'ne_50m_land.geojson'))['features']: _fill(LAND, f['geometry'])
    for f in json.load(open(NE + 'ne_50m_lakes.geojson'))['features']:
        if (f['properties'].get('scalerank') or 9) <= 1: _fill(LAND, f['geometry'], 0)
    for f in json.load(open(NE + 'ne_110m_admin_0_countries.geojson'))['features']:
        c = f['properties']['CONTINENT']
        if c == 'Europe' and f['properties'].get('ADM0_A3') != 'RUS': _fill(EUR, f['geometry'])
        if c == 'Africa': _fill(AFR, f['geometry'])
    k7 = np.ones((7, 7), np.uint8); EUR, AFR = [cv2.min(cv2.dilate(m, k7), LAND) for m in (EUR, AFR)]; art = CE_.make(L0, L1, B0, B1, PD); f_ = lambda m: np.clip(CE_.hikari(art.astype(np.float32), m.astype(np.float32)[..., None] / 255, 1.0), 0, 255).astype(np.uint8)
    _CH['t'] = [art, f_(EUR), f_(AFR)]
    kita = CE_.make(L0, L1, B1, 84.0, PD); em = np.zeros(kita.shape[:2], np.uint8)     # 傾けるあいだだけ見える、北の先（範囲を変えると模様が変わって 2-5 と合わなくなるので、継ぎ足す）
    for f in json.load(open(NE + 'ne_110m_admin_0_countries.geojson'))['features']:
        if f['properties']['CONTINENT'] == 'Europe' and f['properties'].get('ADM0_A3') != 'RUS':
            for poly in _polys(f['geometry']): cv2.fillPoly(em, [np.array([((p[0] - L0) * PD * KX, (84.0 - p[1]) * PD) for p in poly[0]], np.float32).round().astype(np.int32)], 255, cv2.LINE_AA)
    _CH['kita'] = np.vstack([np.clip(CE_.hikari(kita.astype(np.float32), em.astype(np.float32)[..., None] / 255, 1.0), 0, 255).astype(np.uint8), _CH['t'][1]]); _CH['dy'] = kita.shape[0]; return _CH['t']
NILE = []                                                              # 川の線（点の列）
for f in json.load(open(NE + 'ne_50m_rivers_lake_centerlines.geojson'))['features']:
    if (f['properties'].get('name') or '').strip() in ('Nile', 'Rosetta Branch', 'Damietta Branch', 'El Bahr el Abyad', 'Bahr el Jebel', 'Albert Nile', 'Victoria Nile'):
        g = f['geometry']
        for c in (g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]): NILE.append([(p[0], p[1]) for p in c])
# 地図の色 2版（作り手・2026-12-19「世界地図が退屈。kurzgesagt みたいに洗練させて」）：暗い紺の海に、明るい陸が浮かぶ。岸のまわりは浅い海の色・陸のふちに細い光・10度ごとのうすい線・画面のすみは少し暗く
SEA = np.array((92, 40, 44), np.float32); SEA2 = np.array((150, 78, 78), np.float32); CL = np.array((214, 150, 152), np.float32); RIM = np.array((246, 205, 206), np.float32)
CE = np.array((196, 150, 246), np.float32); CE2 = np.array((176, 132, 150), np.float32); CA = np.array((104, 196, 248), np.float32); CN = np.array((255, 226, 120), np.float32); WALL = np.array((76, 37, 67), np.float32)
_VG = {}
def nuri(land, xy=None, A=None):
    """land：陸＝1 の絵（H×W×1）。xy・A を渡すと、経線・緯線を10度ごとに引く"""
    h, w = land.shape[:2]; q = cv2.resize(land[..., 0], (w // 4, h // 4), interpolation=cv2.INTER_AREA)
    g = cv2.resize(cv2.GaussianBlur(q, (0, 0), 9), (w, h))[..., None]; g = np.clip(g * 1.6, 0, 1) * (1 - land)
    if (h, w) not in _VG:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); _VG[(h, w)] = (1 - 0.34 * np.clip(((xx / w - 0.5) ** 2 + (yy / h - 0.5) ** 2) * 2.2, 0, 1))[..., None]
    sea = SEA + (SEA2 - SEA) * g
    if xy is not None:
        ln = np.zeros((h, w), np.uint8)
        for lon in range(-180, 181, 10):
            x = int(xy(lon, 0)[0] * A[0, 0] + A[0, 2])
            if 0 <= x < w: cv2.line(ln, (x, 0), (x, h), 255, 2)
        for lat in range(-80, 81, 10):
            y = int(xy(0, lat)[1] * A[1, 1] + A[1, 2])
            if 0 <= y < h: cv2.line(ln, (0, y), (w, y), 255, 2)
        sea = sea + (ln.astype(np.float32)[..., None] / 255) * 16
    lm = (land[..., 0] * 255).astype(np.uint8); rim = ((lm.astype(np.float32) - cv2.erode(lm, np.ones((7, 7), np.uint8))) / 255)[..., None]
    return (sea * (1 - land) + (CL + (RIM - CL) * rim) * land) * _VG[(h, w)]
DE = (11.2, 53.9)                                                      # 鳥が降りたあたり（ドイツ北部・メクレンブルク）
UP = (31.4, 6.5)                                                       # ナイル川の上流のあたり（要確認：元の資料は「中央アフリカ」「ナイル上流」くらいの言い方）
PX0, PY0, PW, PH = 0, 0, 1920, 1080                                  # 地図の窓
T_PG0 = M['動物の腱'] - 0.2; T_PG1 = M['ヨーロッパの'] - 0.12            # 図鑑のページが開く・閉じる
TM0 = T_PG1 + 0.02; TM1 = M['ヨーロッパの'] + 0.72                        # 上を向いた空から、真下（地図）まで
TA_ = M['アフリカの'] - 0.2; TN0 = M['ナイル川'] - 0.1; TN1 = M['上流'] + 0.55
MC = [(TM0, 13, 50.0, 30.0), (TA_, 13, 49.4, 30.6), (TN0 + 0.45, 23.5, 14.5, 23.4), (T_END + 1, 24.5, 12.5, 23.8)]
_mt = [k[0] for k in MC]; _mc = [_P(_mt, [k[i] for k in MC]) for i in (1, 2, 3)]
def mapP(t):
    tt = min(max(t, _mt[0]), _mt[-1]); lon, lat, s = [float(f(tt)) for f in _mc]; k = s / PD; cx, cy = XY(lon, lat); A = np.array([[k, 0, W / 2 - cx * k], [0, k, H / 2 - cy * k]], np.float32)
    return A, s, (lambda lo, la: (XY(lo, la)[0] * k + A[0, 2], XY(lo, la)[1] * k + A[1, 2])), (cx, cy, k)
def mapview(t):
    A, s, P, _ = mapP(t); T0, TE, TF = chizu5(); wp = lambda m: cv2.warpAffine(m, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    e = 1 - smooth(seg(t, M['ありません'] - 0.05, M['ありません'] + 0.45)); a = smooth(seg(t, M['アフリカの'] - 0.05, M['アフリカの'] + 0.5)) * (1 - smooth(seg(t, T_END - 0.75, T_END - 0.1)))      # 終わりで光をもどす（2-5 の頭とそろえる）
    im = wp(T0)
    if e > 0: im = cv2.addWeighted(im, 1 - e, wp(TE), e, 0)
    if a > 0: im = cv2.addWeighted(im, 1 - a, wp(TF), a, 0)
    g = seg(t, TN0, TN1)                                                # ナイル川：河口（北）から上流（南）へ
    if g > 0:
        lim = 31.6 - 33.6 * smooth(g) ** 0.9; hd = None; w_ = max(int(5 * s / 17), 3) + int(round(4 * (1 - seg(t, TN1 + 0.6, T_END - 0.2))))
        for line in NILE:
            pts = [P(*p) for p in line if p[1] >= lim]
            if len(pts) > 1:
                cv2.polylines(im, [np.array(pts, np.float32).round().astype(np.int32)], False, CN.tolist(), w_, cv2.LINE_AA); q = max(pts, key=lambda p: p[1]); hd = q if hd is None or q[1] > hd[1] else hd
        if hd and g < 1: cv2.circle(im, (int(hd[0]), int(hd[1])), 13, (255, 246, 214), -1, cv2.LINE_AA)          # 川の先で光が進む
    SH.wa(im, *P(*UP), 5.2 * s * (1 + 0.08 * math.sin((t - T_END + 3) * 3.2)), smooth(seg(t, M['上流'] + 0.1, M['上流'] + 0.55)))
    return im, P
# ---- 槍 ----
YL = MO.YL; YH = MO.YARI[0].shape[0]
def spear_pose(t, P): return (-3000.0, 585.0), 0.54, 0.0                   # 5版：槍だけを地図の横に置くのはやめた（2-5 の台本が読むので、画面の外の値を返す）
_g = np.zeros((H, W), np.float32); cv2.ellipse(_g, (W // 2, H // 2 + 30), (900, 420), 0, 0, 360, 1.0, -1); GLOW = cv2.GaussianBlur(cv2.resize(_g, (W // 4, H // 4)), (0, 0), 40); GLOW = cv2.resize(GLOW, (W, H))[..., None]
BASE = (WALL * (1 - GLOW * 0.55) + np.array((108, 62, 98), np.float32) * GLOW * 0.55).astype(np.uint8)   # 暗い台（まん中がほんのり明るい）
# 動物の腱 2版（作り手・2026-12-19「動物の絵を拡大して、途中から解剖図みたいにして、腱のところにマークをつける」）
#   穂先の巻きから丸く広がって、図鑑のページに → アンテロープ → 骨と筋の図に溶ける → 後ろ脚の腱へ寄り、輪のマーク → 巻きへ丸く閉じる
def _left(name):
    im = load(Z3.AI + name); o, a_ = keyG(im[:, :836] if im.shape[1] > 900 else im); return o, a_
(_o1, _a1), (_o2, _a2) = _left('sj08_antelope.png'), _left('sj08_kaibou.png')
_n, _lab, _cst, _ = cv2.connectedComponentsWithStats(cv2.dilate((_a1 > 0.3).astype(np.uint8), np.ones((9, 9), np.uint8))); _a1 = _a1 * (_lab == 1 + int(np.argmax(_cst[1:, 4])))
_n, _lab, _cst, _ = cv2.connectedComponentsWithStats(cv2.dilate((_a2 > 0.3).astype(np.uint8), np.ones((9, 9), np.uint8))); _a2 = _a2 * (_lab == 1 + int(np.argmax(_cst[1:, 4])))
_ys, _xs = np.where(np.maximum(_a1, _a2) > 0.3); _bx0, _by0, _bx1, _by1 = _xs.min() - 4, _ys.min() - 4, _xs.max() + 5, _ys.max() + 5
ANT = (_o1[_by0:_by1, _bx0:_bx1].copy(), _a1[_by0:_by1, _bx0:_bx1].copy()); KAI = (_o2[_by0:_by1, _bx0:_bx1].copy(), _a2[_by0:_by1, _bx0:_bx1].copy())
_red = (KAI[0][..., 2] > 200) & (KAI[0][..., 1] < 110) & (KAI[0][..., 0] < 110) & (KAI[1] > 0.7); _ry, _rx = np.where(_red); KEN = (float(_rx.mean()), float(_ry.mean()))
REDM = cv2.dilate(_red.astype(np.uint8) * 255, np.ones((5, 5), np.uint8))
_ah, _aw = ANT[1].shape; PAGE = np.array((206, 233, 244), np.uint8)
# ---- 5版（作り手・2026-12-25）：下絵 OK＋メモ「『動物のけんが使われている』という直接的な表現がないからわかりずらい。鹿の絵を出してるだけだから」
#   語り（私の案）で「くくり付けているのは動物の腱」と言い切り、絵も 脚の腱 → 取り出す → 乾く → 裂く → よってひもに → 槍に巻く まで見せる（ai/sj08_ken4.png・sj08_maku6.png）
#   頭は 2-3 の続き：飛んでいる鳥へ寄って、羽の見える近くの絵（ai/yori_kou.png）と槍のつなぎ目へ。終わりは、引きながらカメラが真下を向いて、画面いっぱいの地図へ（窓・暗い台はやめた）
_K = {}
def _buhin():
    if _K: return _K
    import sj07 as S7, kirinuki as KN
    _K.update(S7=S7, kou=S7.chikai('yori_kou.png', 2, 2), wa=KN.masu('sj25_kou_wa.png', 2, 4), maku=KN.masu('sj08_maku6.png', 2, 3)); kn = _ken(); L = []
    for o, a in kn: ys, xs = np.where(a > 0.3); L.append((o[ys.min():ys.max() + 1, xs.min():xs.max() + 1], a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]))
    _K['ken'] = L; e = S7.T_END; x, y = S7.tobi_me(e); sc = S7._q1 * 1.42; ev = MO._eye(MO.FLP[3]) or (MO.FA[3][0] - MO._dv[0], MO.FA[3][1] - MO._dv[1]); n = MO.FNECK[3][0]
    _K['n0'] = (x + (n[0] - ev[0]) * sc, y + (n[1] - ev[1]) * sc); _K['q0'] = sc; _K['ev'] = ev; _K['ang'] = math.degrees(math.atan2(MO.FNECK[3][1][1], MO.FNECK[3][1][0])) + MO.YTURN - 1.0
    q0 = _K['q0']; n0 = _K['n0']; lg = math.log; T1 = M['鉄の穂先'] - 0.1
    ks = [(-0.3, lg(q0), *n0), (0.0, lg(q0), *n0), (0.25, lg(q0 * 1.08), n0[0] + 4, n0[1] + 4), (T1, lg(8.2), 1130, 905), (T_PG0 + 0.5, lg(8.7), 1140, 945), (TM0, lg(8.9), 1142, 960), (TM0 + 0.42, lg(2.6), 1010, 640), (TM1, lg(0.95), 905, 400), (TM1 + 9, lg(0.95), 905, 400)]
    t_ = [k[0] for k in ks]; f = [_P(t_, [k[i] for k in ks]) for i in (1, 2, 3)]; _K['cam'] = lambda t: (math.exp(float(f[0](t))), float(f[1](t)), float(f[2](t))); return _K
def _ken():                                                             # 腱の4コマ：細い糸は地のマゼンタが透けて緑や桃色に転ぶので、透けぐあいは緑の明るさから取り、透けた所は腱の色で塗る
    im = load(Z3.AI + 'sj08_ken4.png').astype(np.float32); out = []
    for i in range(4):
        r, c = divmod(i, 2); q = im[r * 512 + 3:(r + 1) * 512 - 3, c * 768 + 3:(c + 1) * 768 - 3]; g = q[..., 1]; op = cv2.erode((g > 150).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; col = np.median(q[op], axis=0); col = np.array((min(col[0], col[1] - 4), col[1], col[2]), np.float32) if i else col
        a = np.clip((g - 18) / (col[1] * 0.92 - 18), 0, 1); o = np.where((op & (g > np.minimum(q[..., 0], q[..., 2]) - 25))[..., None], q, col); out.append((o.astype(np.uint8), a.astype(np.float32)))
    return out
def shita(tex, cx, cy, z, pitch, sora, umi):                            # ryo_b.miorosu と同じ見え方。地図の外は鏡写しにせず海の色・遠くは空の色にかすむ
    p = math.radians(min(pitch, 89.99)); F = 1150.0; h = F / z; c, s = math.cos(p), math.sin(p); w = np.array([0, c / h, (F * s - H / 2 * c) / h]); X = cx * w + np.array([1, 0, -W / 2.0]); Y = -cy * w + np.array([0, -s, F * c + H / 2 * s]); G = np.array([X, -Y, w])
    im = np.empty((H, W, 3), np.uint8); im[:] = sora[:, None, :]; hz = H / 2 - F * s / max(c, 1e-6)
    if hz >= H: return im
    y0 = max(int(hz) + 2, 0); g = cv2.warpPerspective(tex, G, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT, borderValue=umi); im[y0:] = g[y0:]
    ys = np.arange(H, dtype=np.float32); d = np.clip((ys - hz) / 620.0, 0, 1); a = ((1 - d) ** 2.2 * min(1, max(hz + 700, 0) / 700.0))[:, None, None]; a[:y0] = 0; b = sora[min(max(int(hz), 0), H - 1)]; return (im * (1 - a) + b * a).astype(np.uint8)
def _hikaru(u, ua, ub):                                                  # 槍の絵の ua〜ub（穂先からの割合）の上を、光がすべる
    Y_ = _buhin()['S7'].YC
    if not 0 < u < 1: return Y_
    o, a = Y_; w = o.shape[1]; xs = np.arange(w, dtype=np.float32) / w; c = ua + (ub - ua) * (1.3 * u - 0.15); g = np.exp(-((xs - c) / 0.011) ** 2) * ((xs > ua) & (xs < ub)) * 0.75; g = g[None, :, None]; return ((o * (1 - g) + 255 * g).astype(np.uint8), a)
def tori_yori(fr, t):                                                    # 飛んでいる鳥と槍（遠い絵 → 近い絵 → 上から見た小さな姿）
    K = _buhin(); q, nx, ny = K['cam'](t); ang = K['ang'] + 0.8 * math.sin(t * 1.9); far = q < 3.0; ue = t > TM0 and q < 2.0
    ny += 5 * math.sin(t * 1.9) * min(q / 3, 1.5)
    if t > TM1: A, s, P, _ = mapP(t); p0 = mapP(TM1)[2](*DE); p = P(*DE); q *= s / mapP(TM1)[1]; nx += p[0] - p0[0] - 46 * (t - TM1); ny += p[1] - p0[1]      # 地図の上を、そのまま左へ飛んでいく
    if ue:
        h = smooth(seg(q, 2.0, 1.0)) if False else 1.0; sh = fr.copy(); put(sh, (np.full_like(K['wa'][0][0], (60, 26, 30)), K['wa'][0][1]), nx + 60 + 38, ny + 130, q * 0.82, anchor=(125, 292)); cv2.addWeighted(sh, 0.32 * seg(t, TM1 - 0.25, TM1), fr, 1 - 0.32 * seg(t, TM1 - 0.25, TM1), 0, fr)
        put(fr, MO.YARI, nx, ny, MO.YK * q, anchor=MO.YPIV, rot=ang - 180, sy=max(1.0, 3.4 / (14 * MO.YK * q))); put(fr, K['wa'][0], nx, ny, q, anchor=(125, 292), rot=1.5 * math.sin(t * 1.9)); return
    sp = None
    if t < T_PG0 + 0.5: sp = _hikaru(seg(t, M['鉄の穂先'], M['鉄の穂先'] + 0.6), 0.0, 0.172) if t < M['くくり付けて'] - 0.05 else _hikaru(seg(t, M['くくり付けて'], M['くくり付けて'] + 0.6), 0.165, 0.205)
    if far and t < TM0: put(fr, MO.YARI, nx, ny, MO.YK * q, anchor=MO.YPIV, rot=ang - 180)
    else: K['S7'].yari_chika(fr, nx, ny, q, ang - 180, sp)
    if far and t < TM0: n = MO.FNECK[3][0]; put(fr, MO.FLP[3], nx, ny, q, anchor=n, rot=-1.0)
    else: i = (0, 1, 2, 1)[int(t * 5) % 4]; put(fr, K['kou'][i], nx, ny, q / 1.81, anchor=(226, 226), rot=0.8 * math.sin(t * 1.9))
def sora_ushiro(t):                                                      # 奥：2-3 の空の続き → 上の空へ → 真下の地図
    K = _buhin(); S7 = K['S7']; b = S7._kb(S7.T_END + min(t, 1.15)); e = smooth(seg(t, 0.1, M['鉄の穂先'])); cy = b[1] + (-420 - b[1]) * e; im = S7.oku(b[0] - 26 * t, cy, b[2] + 0.25 * e, 9 * e)
    if t < TM0: return im
    k = smooth(seg(t, TM0, TM1))
    if k >= 1: return mapview(t)[0]
    _, s, _, (cx, cy_, kz) = mapP(t); chizu5(); tex = _CH['kita']; u_ = XY(-32, 47); return shita(tex, cx, cy_ + _CH['dy'], kz, -32 + 122 * k, im.mean(axis=1), tuple(int(v) for v in tex[int(u_[1]) + _CH['dy'], int(u_[0])]))
T_AN = T_PG0 + 0.62; T_MK = M['筋肉と骨'] + 0.15; T_TR = M['丈夫な'] + 0.05; T_KW = T_TR + 0.55; T_SK = M['細く裂いて'] + 0.02; T_HM = M['ひもに'] - 0.05; T_MA = T_HM + 0.36
def page(t):                                                            # 止まって見えないように、ページ全体へゆっくり寄りつづける
    z = 1 + 0.075 * seg(t, T_PG0, T_PG1 + 0.4); return cv2.warpAffine(_page(t), np.float32([[z, 0, 960 * (1 - z)], [0, z, 540 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def _page(t):                                                            # 図鑑のページ：動物 → 骨と筋 → 腱 → ひも → 槍
    K = _buhin(); lay = np.empty((H, W, 3), np.uint8); lay[:] = PAGE; cv2.circle(lay, (960, 560), 470, (190, 222, 238), -1, cv2.LINE_AA)
    out_ = smooth(seg(t, T_TR + 0.1, T_TR + 0.55)); zz = smooth(seg(t, T_AN + 0.15, T_MK + 0.55)); k0 = 820.0 / _ah; k = k0 * (1 + 0.95 * zz + 0.35 * smooth(seg(t, T_TR, T_TR + 0.6)))
    hx, hy = 960 + (KEN[0] - _aw / 2) * k0, 560 + (KEN[1] - _ah / 2) * k0; kx, ky = hx + (960 - hx) * zz * 0.85, hy + (560 - hy) * zz * 0.85
    if out_ < 1:
        L = lay.copy(); x = smooth(seg(t, T_AN, T_AN + 0.45)); sh = L.copy(); cv2.ellipse(sh, (int(kx + (_aw * 0.45 - KEN[0]) * k), int(ky + (_ah - 6 - KEN[1]) * k)), (int(_aw * 0.42 * k), int(16 * k)), 0, 0, 360, (150, 190, 215), -1, cv2.LINE_AA); cv2.addWeighted(sh, 0.8, L, 0.2, 0, L)
        if x < 1: put(L, ANT, kx, ky, k, anchor=KEN, alpha=1 - x)
        if x > 0: put(L, KAI, kx, ky, k, anchor=KEN, alpha=x)
        m_ = smooth(seg(t, T_MK, T_MK + 0.4))
        if m_ > 0:                                                     # 腱だけを残して、まわりを暗く。腱はふちが白く光る
            A_ = np.float32([[k, 0, kx - KEN[0] * k], [0, k, ky - KEN[1] * k]]); tm = cv2.warpAffine(REDM, A_, (W, H), flags=cv2.INTER_LINEAR); gl = (cv2.dilate(tm, np.ones((19, 19), np.uint8)).astype(np.float32) / 255 * m_)[..., None]; tf = (tm.astype(np.float32) / 255)[..., None]
            dk = cv2.addWeighted(L, 1 - 0.66 * m_, np.full_like(L, SH.OUT), 0.66 * m_, 0).astype(np.float32); yb = ky + (((t - T_MK) * 1.1) % 1.0 - 0.5) * 300 * k / k0; band = np.exp(-((np.arange(H, dtype=np.float32) - yb) / (16 * k / k0)) ** 2)[:, None, None]
            o = dk * (1 - gl) + 255 * gl; red = np.array((70, 70, 245), np.float32) * (1 - band * 0.8) + 255 * band * 0.8; L[:] = np.clip(o * (1 - tf) + red * tf, 0, 255).astype(np.uint8)
        lay = cv2.addWeighted(L, 1 - out_, lay, out_, 0)
    if t < T_TR: return lay
    C = K['ken']; y0 = 500                                              # 腱：脚の所から抜け出て、横になって大きくなる
    if t < T_KW:
        u = smooth(seg(t, T_TR, T_KW - 0.05)); ln = 175 * k / C[0][0].shape[1]; put(lay, C[0], kx + (960 - kx) * u, ky + (y0 - ky) * u - 60 * math.sin(math.pi * u), ln + (1.95 - ln) * u, rot=-63 * (1 - u))
    elif t < T_SK:                                                      # 乾いて細くちぢみ、あめ色に
        u = smooth(seg(t, T_KW, T_KW + 0.26)); h0, h1 = C[0][0].shape[0], C[1][0].shape[0]; h = h0 + (h1 - h0) * u
        put(lay, C[0], 960, y0, 1.95, sy=h / h0, sx=1 - 0.02 * u); put(lay, C[1], 960, y0, 1.95 * C[0][0].shape[1] / C[1][0].shape[1], sy=h / h1, alpha=u)
    elif t < T_HM:                                                      # 右はしから、細い糸に裂けて広がる
        u = 1 - (1 - seg(t, T_SK, T_SK + 0.36)) ** 2.2; put(lay, C[2], 960, y0, 1.95, anchor=(C[2][0].shape[1] / 2, C[2][0].shape[0] * 0.5), sy=0.22 + 0.78 * u)
    if t >= T_HM:
        v = smooth(seg(t, T_MA - 0.06, T_MA + 0.16)); u = smooth(seg(t, T_HM, T_HM + 0.2)); wx, wy, sc = 960, 600, 2.75; n = int((t - T_MA - 0.1) / 0.115) + 1 if t >= T_MA + 0.1 else 0; n = min(max(n, 0), 5)
        p = seg(t, T_HM + 0.16, T_HM + 0.36)
        if p > 0: pp = 1 + 0.12 * math.sin(p * math.pi); put(lay, K['maku'][n], wx, wy + 40, sc * (0.55 + 0.45 * smooth(p)) * pp, alpha=min(p * 3, 1))                      # 穂先と柄（その場でぽんと出る）→ ひもが巻かれていく
        if v < 1:
            if u < 0.5: put(lay, C[2], 960, y0 - 170 * u, 1.95, sy=1 - 1.7 * u)
            else: put(lay, C[3], 960 + (wx - 60 - 960) * v, y0 - 170 * u + (wy + 20 - y0 + 170) * v, 1.95 * (1 - 0.72 * v), sy=(0.3 + 0.7 * smooth(seg(u, 0.5, 1))) * (1 + 0.1 * math.sin(t * 22)), rot=70 * v)
        if n >= 5:
            g = seg(t, T_MA + 0.72, T_PG1 + 0.1)
            if 0 < g < 1: pass
    return lay
def frame(t):
    if t >= TM1 + 1.6: return mapview(t)[0]
    e = smooth(seg(t, T_PG0, T_PG0 + 0.42)) * (1 - smooth(seg(t, T_PG1, T_PG1 + 0.36)))
    if e >= 0.999: return page(t)
    fr = sora_ushiro(t)
    tori_yori(fr, t)
    if e > 0.004:                                                       # ひもの巻きの所から、ページが丸く開く・閉じる
        q, nx, ny = _buhin()['cam'](t); r = math.radians(_buhin()['ang']); S7_ = _buhin()['S7']; d = S7_.YLEN * q * (S7_.YPV - S7_.MAKI); cx, cy = int(nx + d * math.cos(r)), int(ny + d * math.sin(r)); Rw = int(e * 1500); mk = np.zeros((H, W), np.uint8); cv2.circle(mk, (cx, cy), Rw, 255, -1, cv2.LINE_AA); m = mk[..., None].astype(np.float32) / 255
        fr = (page(t) * m + fr * (1 - m)).astype(np.uint8); cv2.circle(fr, (cx, cy), Rw, (110, 58, 96), 12, cv2.LINE_AA)
    return fr
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj08_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (255, 255, 255), 2)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else: encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
