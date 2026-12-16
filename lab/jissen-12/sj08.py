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
import zenza3 as Z3
from kumi import encode, put
from zenza3 import seg, smooth
from scipy.interpolate import PchipInterpolator as _P
W, H, FPS = 1920, 1080, 30
N = json.load(open('/tmp/narr_vv/sj08_yukkuri.json'))['all']; LEAD = 0.4
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.8
NE = '/home/claude/data_ne/'
# ---- 地図（経度 -22〜58・緯度 -14〜64。1度＝PD px） ----
L0, L1, B0, B1, PD = -22.0, 58.0, -14.0, 64.0, 36.0; KX = math.cos(math.radians(25))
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
LAND = np.zeros((MH, MW), np.uint8)
for f in json.load(open(NE + 'ne_50m_land.geojson'))['features']: _fill(LAND, f['geometry'])
for f in json.load(open(NE + 'ne_50m_lakes.geojson'))['features']:
    if (f['properties'].get('scalerank') or 9) <= 1: _fill(LAND, f['geometry'], 0)
EUR = np.zeros((MH, MW), np.uint8); AFR = np.zeros((MH, MW), np.uint8)
for f in json.load(open(NE + 'ne_110m_admin_0_countries.geojson'))['features']:
    c = f['properties']['CONTINENT']
    if c == 'Europe' and f['properties'].get('ADM0_A3') != 'RUS': _fill(EUR, f['geometry'])
    if c == 'Africa': _fill(AFR, f['geometry'])
EUR = cv2.min(cv2.dilate(EUR, np.ones((7, 7), np.uint8)), LAND); AFR = cv2.min(cv2.dilate(AFR, np.ones((7, 7), np.uint8)), LAND)
NILE = []                                                              # 川の線（点の列）
for f in json.load(open(NE + 'ne_50m_rivers_lake_centerlines.geojson'))['features']:
    if (f['properties'].get('name') or '').strip() in ('Nile', 'Rosetta Branch', 'Damietta Branch', 'El Bahr el Abyad', 'Bahr el Jebel', 'Albert Nile', 'Victoria Nile'):
        g = f['geometry']
        for c in (g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]): NILE.append([(p[0], p[1]) for p in c])
SEA = np.array((236, 208, 196), np.float32); CL = np.array((206, 233, 244), np.float32); CE = np.array((236, 190, 208), np.float32); CE2 = np.array((200, 200, 205), np.float32)
CA = np.array((158, 214, 246), np.float32); CN = np.array((228, 150, 92), np.float32); WALL = np.array((76, 37, 67), np.float32)
DE = (11.2, 53.9)                                                      # 鳥が降りたあたり（ドイツ北部・メクレンブルク）
UP = (31.4, 6.5)                                                       # ナイル川の上流のあたり（要確認：元の資料は「中央アフリカ」「ナイル上流」くらいの言い方）
PX0, PY0, PW, PH = 800, 60, 1060, 960                                  # 地図の窓
_pm = np.zeros((PH, PW), np.float32); cv2.rectangle(_pm, (30, 30), (PW - 30, PH - 30), 1.0, -1); _pm = cv2.GaussianBlur(cv2.dilate(_pm, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (57, 57))), (0, 0), 1.2)[..., None]   # 角の丸い窓
TM0 = M['ヨーロッパの'] - 0.55; TA_ = M['アフリカの'] - 0.25; TN0 = M['ナイル川'] - 0.1; TN1 = M['上流'] + 0.55
MC = [(TM0, 16, 47, 19.0), (TA_, 16, 46, 19.0), (TN0 + 0.2, 22, 15, 16.5), (T_END + 1, 23, 14, 16.8)]
_mt = [k[0] for k in MC]; _mc = [_P(_mt, [k[i] for k in MC]) for i in (1, 2, 3)]
def mapview(t):
    tt = min(max(t, _mt[0]), _mt[-1]); lon, lat, s = [float(f(tt)) for f in _mc]; k = s / PD
    cx, cy = XY(lon, lat); A = np.array([[k, 0, PW / 2 - cx * k], [0, k, PH / 2 - cy * k]], np.float32)
    wp = lambda m: cv2.warpAffine(m, A, (PW, PH), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_CONSTANT, borderValue=0).astype(np.float32)[..., None] / 255
    land, eur, afr = wp(LAND), wp(EUR), wp(AFR)
    P = lambda lon_, lat_: (XY(lon_, lat_)[0] * k + A[0, 2], XY(lon_, lat_)[1] * k + A[1, 2])
    e1 = smooth(seg(t, M['ヨーロッパの'] - 0.1, M['ヨーロッパの'] + 0.4)); e2 = smooth(seg(t, M['ありません'] - 0.05, M['ありません'] + 0.5))
    a1 = smooth(seg(t, M['アフリカの'] - 0.05, M['アフリカの'] + 0.6))
    im = SEA * (1 - land) + CL * land
    ce = CE * (1 - e2) + CE2 * e2; im = im * (1 - eur * e1 * (1 - 0.45 * e2)) + ce * eur * e1 * (1 - 0.45 * e2)
    im = im * (1 - afr * a1) + CA * afr * a1
    im = np.clip(im, 0, 255).astype(np.uint8)
    g = seg(t, TN0, TN1)                                               # ナイル川：河口（北）から上流（南）へ。緯度で少しずつ見せる
    if g > 0:
        lim = 31.6 - (31.6 - (-1.0)) * smooth(g) ** 0.9
        for line in NILE:
            pts = [P(*p) for p in line if p[1] >= lim]
            if len(pts) > 1: cv2.polylines(im, [np.array(pts, np.float32).round().astype(np.int32)], False, CN.tolist(), 5, cv2.LINE_AA)
    r1 = smooth(seg(t, M['上流'] + 0.1, M['上流'] + 0.7))               # 上流のあたりの輪
    if r1 > 0:
        ux, uy = P(*UP); ov = im.copy(); pul = 1 + 0.08 * math.sin((t - M['上流']) * 3.2)
        cv2.circle(ov, (int(ux), int(uy)), int(5.2 * s * pul * r1), (120, 190, 255), -1, cv2.LINE_AA); cv2.addWeighted(ov, 0.38 * r1, im, 1 - 0.38 * r1, 0, im)
        cv2.circle(im, (int(ux), int(uy)), int(5.2 * s * pul * r1), (90, 160, 250), 5, cv2.LINE_AA)
    dx, dy = P(*DE); pd = smooth(seg(t, TM0 + 0.35, TM0 + 0.7))          # ドイツの点（鳥が降りた所）
    if pd > 0 and -20 < dy < PH + 20:
        cv2.circle(im, (int(dx), int(dy)), int(13 * pd), (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(im, (int(dx), int(dy)), int(8 * pd), (95, 80, 210), -1, cv2.LINE_AA)
    return im, P
# ---- 槍 ----
YL = MO.YL; YH = MO.YARI[0].shape[0]
SC = [(-0.5, 150, 2.4, 0.5), (M['動物の腱'] - 0.1, 170, 2.5, 0.5), (M['くくり付けた'] + 0.5, 330, 2.9, 0.5), (TM0, 380, 2.6, 0.5)]   # 大写し：槍の上の位置（穂先から px）・倍率
_st = [k[0] for k in SC]; _sx = _P(_st, [k[1] for k in SC]); _sz = _P(_st, [k[2] for k in SC])
TIPP = (748.0, 585.0); SP_S = 0.54                                     # 地図の横に置いたときの、穂先の位置と大きさ（穂先を支点に向きを変える）
def spear_pose(t, P):
    """（まん中の位置, 大きさ, 穂先の向きの角度）。穂先はずっと右向き（大写しのときも）なので、地図へ移るときに大きく回らない"""
    if t < TM0:
        tt = max(t, _st[0]); z = float(_sz(tt)); u = float(_sx(tt)); return (W / 2 - (YL / 2 - u) * z, H / 2 + 20), z, 0.0
    k = smooth(seg(t, TM0, TM0 + 0.9)); z0 = float(_sz(TM0)); c0 = (W / 2 - (YL / 2 - float(_sx(TM0))) * z0, H / 2 + 20)
    z = math.exp(math.log(z0) * (1 - k) + math.log(SP_S) * k)
    tgt = lambda p: math.degrees(math.atan2(PY0 + p[1] - TIPP[1], PX0 + p[0] - TIPP[0]))
    k2 = smooth(seg(t, M['アフリカの'] + 0.1, M['上流'] + 0.2)); a1 = tgt(P(*DE)) * (1 - k2) + tgt(P(*UP)) * k2
    ang = a1 * k; r = math.radians(ang)
    c1 = (TIPP[0] - math.cos(r) * YL / 2 * z, TIPP[1] - math.sin(r) * YL / 2 * z)
    return (c0[0] + (c1[0] - c0[0]) * k, c0[1] + (c1[1] - c0[1]) * k), z, ang
_g = np.zeros((H, W), np.float32); cv2.ellipse(_g, (W // 2, H // 2 + 30), (900, 420), 0, 0, 360, 1.0, -1); GLOW = cv2.GaussianBlur(cv2.resize(_g, (W // 4, H // 4)), (0, 0), 40); GLOW = cv2.resize(GLOW, (W, H))[..., None]
BASE = (WALL * (1 - GLOW * 0.55) + np.array((108, 62, 98), np.float32) * GLOW * 0.55).astype(np.uint8)   # 暗い台（まん中がほんのり明るい）
def frame(t):
    fr = BASE.copy(); P = None
    if t >= TM0:
        im, P = mapview(t); k = smooth(seg(t, TM0, TM0 + 0.8)); ox = int((1 - k) * 1200)
        x0 = PX0 + ox; xa, xb = x0, min(x0 + PW, W)
        if xb > xa:
            m = _pm[:, :xb - xa]; reg = fr[PY0:PY0 + PH, xa:xb]; reg[:] = (im[:, :xb - xa] * m + reg * (1 - m)).astype(np.uint8)
    c, z, ang = spear_pose(t, P)
    piv = (YL / 2, YH / 2); TH = 1 + 0.6 * smooth(seg(t, TM0, TM0 + 0.9))    # 小さく置くときは少し太らせる
    sh = fr.copy(); put(sh, (np.zeros_like(MO.YARI[0]) + np.array((40, 16, 34), np.uint8), MO.YARI[1]), c[0] + 6 * z + 4, c[1] + 9 * z + 6, z, anchor=piv, rot=ang - 180, sy=TH); cv2.addWeighted(sh, 0.45, fr, 0.55, 0, fr)   # 台に落ちる影
    put(fr, MO.YARI, c[0], c[1], z, anchor=piv, rot=ang - 180, sy=TH)
    if t < TM0:                                                        # 鉄の穂先を、光がすべる
        g = seg(t, M['鉄の穂先'] - 0.1, M['鉄の穂先'] + 0.9)
        if 0 < g < 1:
            tipx = c[0] + YL / 2 * z; hx = tipx - (-60 + 520 * g) * z / 2.4; lay = np.zeros((H, W), np.float32)
            cv2.line(lay, (int(hx + 60), int(c[1] - 120)), (int(hx - 60), int(c[1] + 120)), 1.0, int(26 * z / 2.4), cv2.LINE_AA)
            iron = (np.abs(fr.astype(np.int16) - np.array((113, 107, 112), np.int16)).sum(axis=2) < 70).astype(np.float32)
            lay = (lay * iron * math.sin(math.pi * g) * 0.55)[..., None]; fr = (fr * (1 - lay) + 255 * lay).astype(np.uint8)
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
