# 絵の地図（作り手・2026-12-19「世界地図はあまり変わっていない」＋見本：あざやかな紫の海、緑の野・だいだいの砂漠・山・氷、岸を太い帯がふちどる地図）
#   見本の絵そのものは写さない。地形のデータ（Natural Earth：陸・砂漠・山脈・氷）から、こちらの塗り方で描く
#   make(L0, L1, B0, B1, PD) → 地図の絵（BGR・uint8）。x＝(経度−L0)×PD×KX、y＝(B1−緯度)×PD
import json, os, math, hashlib, numpy as np, cv2
NE = '/home/claude/data_ne/'; KX = math.cos(math.radians(25))
SEA = (176, 30, 62); H3 = (214, 62, 88); H2 = (255, 120, 72); H1 = (255, 214, 140)          # 海・岸の帯（外→内）
GRN = (72, 178, 112); GRN2 = (58, 150, 78); GRN3 = (96, 208, 160); RIMC = (110, 236, 214)   # 野・森・明るい草・陸のふち
DES = (52, 160, 246); DES2 = (40, 110, 232); DES3 = (96, 200, 252)                         # 砂漠・砂丘
MTN = (58, 70, 176); MTN2 = (44, 48, 140); SNOW = (250, 236, 226); ICE = (255, 238, 214); ICE2 = (255, 205, 150); TUN = (170, 205, 150)
def _polys(g):
    if not g: return []
    return [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates'] if g['type'] == 'MultiPolygon' else []
def make(L0, L1, B0, B1, PD):
    key = hashlib.md5(repr((L0, L1, B0, B1, PD, 7)).encode()).hexdigest()[:10]; fn = f'/tmp/chizu_e_{key}.npy'
    if os.path.exists(fn): return np.load(fn)
    W, H = int((L1 - L0) * PD * KX), int((B1 - B0) * PD); XY = lambda lo, la: ((lo - L0) * PD * KX, (B1 - la) * PD)
    def mask(file, cond=lambda p: True, holes=True):
        m = np.zeros((H, W), np.uint8)
        for f in json.load(open(NE + file))['features']:
            if not cond(f['properties']): continue
            for poly in _polys(f['geometry']):
                e = poly[0]
                if max(p[0] for p in e) < L0 - 5 or min(p[0] for p in e) > L1 + 5 or max(p[1] for p in e) < B0 - 5 or min(p[1] for p in e) > B1 + 5: continue
                cv2.fillPoly(m, [np.array([XY(*p[:2]) for p in e], np.float32).round().astype(np.int32)], 255)
                if holes:
                    for h in poly[1:]: cv2.fillPoly(m, [np.array([XY(*p[:2]) for p in h], np.float32).round().astype(np.int32)], 0)
        return m
    cla = lambda c: (lambda p: (p.get('FEATURECLA') or p.get('featurecla')) == c)
    land = mask('ne_50m_land.geojson'); lk = mask('ne_50m_lakes.geojson', lambda p: (p.get('scalerank') or 9) <= 1); land[lk > 0] = 0
    r = lambda d: max(int(PD * d) | 1, 3); ell = lambda d: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r(d), r(d)))
    land = (cv2.GaussianBlur(land, (0, 0), PD * 0.22) > 118).astype(np.uint8) * 255            # 岸を少し丸める
    des = cv2.dilate(mask('ne_50m_geography_regions_polys.geojson', cla('Desert')), ell(1.6))
    for lo, la, rx, ry in ((46, 24, 9, 7), (133, -25, 13, 6), (57, 31, 6, 4), (-111, 33, 6, 4), (66, 40, 6, 3)):   # データに入っていない大きな乾いた土地
        c_ = XY(lo, la); cv2.ellipse(des, (int(c_[0]), int(c_[1])), (int(rx * PD * KX), int(ry * PD)), 0, 0, 360, 255, -1)
    des = cv2.bitwise_and(des, land)
    mtn = cv2.bitwise_and(mask('ne_50m_geography_regions_polys.geojson', cla('Range/mtn')), land)
    ice = cv2.bitwise_and(cv2.dilate(mask('ne_50m_glaciated_areas.geojson', holes=False), ell(0.5)), land)
    rng = np.random.RandomState(7)
    def noise(sc):
        n = rng.rand(int(H / (PD * sc)) + 3, int(W / (PD * sc)) + 3).astype(np.float32); return cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
    n1, n2, n3 = noise(3.2), noise(2.4), noise(3.0)
    im = np.zeros((H, W, 3), np.uint8); im[:] = SEA
    for d, c in ((2.9, H3), (1.6, H2), (0.6, H1)): im[cv2.dilate(land, ell(d)) > 0] = c       # 岸の帯
    lat = (B1 - np.arange(H) / PD)[:, None] * np.ones((1, W), np.float32)
    L = land > 0; im[L] = GRN; im[L & (n1 > 0.66)] = GRN2; im[L & (n2 < 0.27)] = GRN3
    cold = L & (lat + (n3 - 0.5) * 9 > 61); im[cold] = TUN; im[cold & (n1 > 0.62)] = (150, 190, 128)
    D = (des > 0) & ~cold; im[D] = DES; im[D & (n2 > 0.7)] = DES2; im[D & (n1 < 0.3)] = DES3
    I = (ice > 0) | (L & (lat + (n3 - 0.5) * 6 > 73)); im[I] = ICE; im[I & (n2 > 0.64)] = ICE2
    # 山（作り手・2026-12-19「山だけなんか違和感がある。山に注目して再度作って」）：とがった小さな三角をばらまくのをやめた。
    #   山地そのものを、野や砂漠と同じ「まだらの色の面」（赤茶）で塗り、その上に、低くて幅の広い峰をまばらに置く（上はうすい桃色の雪）
    M = (cv2.dilate(mtn, ell(0.5)) > 0) & L & ~I; MB1, MB2, MB3 = (58, 88, 172), (78, 116, 200), (46, 62, 138); n4 = noise(2.0)
    im[M] = MB1; im[M & (n4 > 0.62)] = MB2; im[M & (n1 < 0.34)] = MB3
    Mi = cv2.erode(M.astype(np.uint8), ell(0.9)) > 0; step = PD * 4.6; sz = PD * 1.9
    im0 = im.copy()                                                                             # 峰を描く前の絵（作り手・2026-12-24「山が海岸線はみ出てる」→ 峰は陸の上だけに残す）
    for yy in np.arange(step / 2, H, step * 0.62):
        for xx in np.arange(step / 2, W, step):
            x, y = int(xx + rng.uniform(-.4, .4) * step), int(yy + rng.uniform(-.2, .2) * step)
            if not (0 <= x < W and 0 <= y < H and Mi[y, x]): continue
            s = sz * rng.uniform(0.8, 1.3); hgt = s * rng.uniform(0.62, 0.8); px = x + s * rng.uniform(-0.18, 0.18); top = (px, y - hgt); bl, br = (x - s, y + s * 0.3), (x + s, y + s * 0.3)
            cv2.fillPoly(im, [np.array([bl, top, br], np.int32)], (40, 48, 112), cv2.LINE_AA)                                  # 影の側
            cv2.fillPoly(im, [np.array([bl, top, (px + s * 0.12, y + s * 0.3)], np.int32)], (64, 78, 158), cv2.LINE_AA)        # 日の当たる側
            f = 0.42; pl = (top[0] + (bl[0] - top[0]) * f, top[1] + (bl[1] - top[1]) * f); pr = (top[0] + (br[0] - top[0]) * f, top[1] + (br[1] - top[1]) * f)
            cv2.fillPoly(im, [np.array([pl, top, pr, (px + s * 0.2, pr[1] - hgt * 0.1), (px + s * 0.02, pr[1] + hgt * 0.06), (px - s * 0.2, pl[1] - hgt * 0.08)], np.int32)], (236, 222, 250), cv2.LINE_AA)
    im[~L] = im0[~L]                                                                            # 海にはみ出た峰を消す
    rim = L & (cv2.erode(land, ell(0.34)) == 0); im[rim] = RIMC                                 # 陸のふち
    im[~L & (cv2.dilate(land, ell(0.5)) == 0) & (cv2.dilate(land, ell(2.9)) == 0) & (noise(3.0) > 0.86) & (np.abs((np.arange(H)[:, None] % int(PD * 2.2)) - PD) < PD * 0.12)] = H3   # 海の小さな波の線
    im = cv2.GaussianBlur(im, (0, 0), 0.8); np.save(fn, im); return im
def hikari(im, m, a, dim=0.5):
    """m（0〜1・H×W×1）の所を目立たせる：ほかを暗くして、ふちを白く光らせる"""
    if a <= 0: return im
    q = m[..., 0]; edge = np.clip(cv2.dilate(q, np.ones((13, 13), np.uint8)) - q, 0, 1)[..., None]
    im = im * (1 - dim * a * (1 - m)); return im * (1 - edge * a) + 255 * edge * a
if __name__ == '__main__':
    a = make(-180.0, 180.0, -60.0, 78.0, 12.0); cv2.imwrite('/tmp/chizu_e.jpg', cv2.resize(a[:, 900:3840], None, fx=0.65, fy=0.65, interpolation=cv2.INTER_AREA)); print(a.shape)
