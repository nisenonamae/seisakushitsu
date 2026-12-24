# 体の断面（オオソリハシシギを縦にまっぷたつに切った絵。ChatGPT・12月24日）を動かす部品。4-5 の板と 4-6 の机の上で使う
#   作り手（12月24日）「まるで横から切ったみたいな感じにしてほしい」→ 前の「鳥の上に黄色い丸」の絵（sj17_naka.png）をやめた
#   e(fat, nai, hk)：fat 0〜1＝脂肪の層の厚み（皮の下から内へ広がる。1 で絵のとおり）／nai＝胃・腸・肝臓の大きさ（1.8 → 1.0 で絵のとおり）／hk＝脂肪が光る。返り値は絵（BGR）。ぬき型は AL
#   要確認：説明のための形（本物の配置・割合ではない）。出発前の体（fat=0・nai=1.8）は、この絵から計算で作った物
import cv2, numpy as np
from dougu import AI
NK = cv2.imread(AI + 'sj17_danmen.png'); NH, NW = NK.shape[:2]; _b, _g, _r = [NK[..., i].astype(np.int32) for i in range(3)]
A_ = ((np.abs(_b - 255) + _g + np.abs(_r - 255)) > 120).astype(np.uint8); AL = cv2.GaussianBlur(A_ * 255, (0, 0), 1.2); AL[:, -90:] = (AL[:, -90:] * np.linspace(1, 0, 90)[None, :]).astype(np.uint8)   # 足の先は絵の端で切れているので、すっと消す
_h = cv2.cvtColor(NK, cv2.COLOR_BGR2HSV); H_, S_, V_ = [_h[..., i].astype(np.int32) for i in range(3)]; _yy, _xx = np.mgrid[0:NH, 0:NW]
Y_ = ((H_ > 17) & (H_ < 30) & (S_ > 150) & (V_ > 215) & (A_ > 0)).astype(np.uint8); Y_ = cv2.morphologyEx(Y_, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))                 # 脂肪（黄色）
_kin = ((H_ < 6) | (H_ > 176)) & (S_ > 165) & (S_ < 215) & (V_ > 160) & (V_ < 200); _shin = (H_ > 168) & (S_ > 200) & (V_ < 185); _hone = (H_ > 14) & (H_ < 32) & (S_ < 110) & (V_ > 200)      # 筋肉・心臓・骨（動かさない）
D_ = ((_xx > 1004) & (_xx < 1335) & (_yy > 705) & (_yy < 862) & (A_ > 0) & (Y_ == 0) & ~_kin & ~_shin & ~_hone).astype(np.uint8)                                                # 胃・腸・肝臓＝おなかの中の、脂肪でも筋肉でも心臓でも骨でもない所
D_ = cv2.morphologyEx(cv2.morphologyEx(D_, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)), cv2.MORPH_CLOSE, np.ones((13, 13), np.uint8)); _n, _lab, _st, _ = cv2.connectedComponentsWithStats(D_); D_ = (_lab == 1 + int(np.argmax(_st[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
_ys, _xs = np.nonzero(D_); DC = (float(_xs.mean()), float(_ys.mean())); FATC = np.median(NK[Y_ > 0], axis=0).astype(np.float32)
_w = cv2.GaussianBlur(cv2.dilate(D_, np.ones((7, 7), np.uint8)).astype(np.float32), (0, 0), 1.5)[..., None]; BG0 = (NK * (1 - _w) + FATC * _w).astype(np.uint8)              # 内臓をどけた所は脂肪の色（荷物を減らして、そのぶん燃料を積む）
_ff = np.zeros((NH + 2, NW + 2), np.uint8); _body = (A_ > 0).astype(np.uint8); _fill = Y_.copy(); cv2.floodFill(_fill, _ff, (0, 0), 1); IN_ = ((_fill == 0) | (Y_ > 0)).astype(np.uint8)   # 脂肪と、脂肪に囲まれた中
DI = cv2.distanceTransform(IN_, cv2.DIST_L2, 5); DY = float(DI[Y_ > 0].max()) if Y_.any() else 1.0; NIKU = np.array((74, 86, 198), np.float32)
def e(fat, nai, hk=0.0):
    th = DY * (0.16 + 0.9 * fat); lean = np.clip((DI - th) / 3.0 + 0.5, 0, 1)[..., None] * (Y_[..., None] > 0)                    # 脂肪の層のうち、まだ脂肪になっていない内側（赤身の色）
    o = BG0.astype(np.float32); ym = (Y_[..., None] > 0)
    if hk > 0: o = np.where(ym, np.clip(o * (1 + 0.05 * hk) + 12 * hk, 0, 255), o)
    o = o * (1 - lean) + NIKU * lean
    if abs(nai - 1.0) > 0.01:
        Mx = np.float32([[nai, 0, DC[0] * (1 - nai)], [0, nai, DC[1] * (1 - nai)]]); wo = cv2.warpAffine(NK, Mx, (NW, NH), flags=cv2.INTER_LINEAR); wm = cv2.warpAffine(D_ * 255, Mx, (NW, NH), flags=cv2.INTER_LINEAR)
    else: wo, wm = NK, D_ * 255
    wm = (cv2.GaussianBlur(wm, (0, 0), 1.0).astype(np.float32) / 255)[..., None]; return (o * (1 - wm) + wo * wm).astype(np.uint8)
