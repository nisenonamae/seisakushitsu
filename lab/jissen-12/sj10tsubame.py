# 横から見たツバメの羽ばたき（目の位置をそろえて置く）。3-1・2-6 で使う（ログ E）
import numpy as np
import setsu2 as S2
from kumi import put
ME = []
for _o, _a, _off in S2.SIDE:
    _m = (_o.astype(int).sum(2) < 120) & (_a > .8); _m[:, :int(_o.shape[1] * .8)] = False; _y, _x = np.where(_m); ME.append((float(np.median(_x)), float(np.median(_y))) if len(_x) > 3 else (_o.shape[1] - 26.0, 14.0))
def yoko(im, c, x, y, sc, rot=0.0): o, a, _ = S2.SIDE[c % 12]; put(im, (o, a), x, y, sc, anchor=ME[c % 12], rot=rot)
