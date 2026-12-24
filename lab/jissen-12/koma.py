# 場面のコマを一覧の1枚に：python3 koma.py sj25 <出す所.jpg> <横の数> <秒 秒 …|始まり:終わり:間>
import sys, importlib, numpy as np, cv2
m = importlib.import_module(sys.argv[1]); n = int(sys.argv[3]); ts = []
for a in sys.argv[4:]:
    if ':' in a: p = [float(v) for v in a.split(':')]; ts += list(np.arange(p[0], p[1] + 1e-6, p[2]))
    else: ts.append(float(a))
L = []
for t in ts:
    im = cv2.resize(m.frame(min(t, m.T_END - 0.04)), (480, 270), interpolation=cv2.INTER_AREA); cv2.putText(im, '%.2f' % t, (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 4); cv2.putText(im, '%.2f' % t, (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2); L.append(im)
while len(L) % n: L.append(np.zeros_like(L[0]))
cv2.imwrite(sys.argv[2], np.vstack([np.hstack(L[i:i + n]) for i in range(0, len(L), n)])); print(len(ts), m.T_END)
