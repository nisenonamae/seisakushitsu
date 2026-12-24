# 横長の絵（幅836で出し、[0,0,418,471] と [418,0,836,471] を写す）を1枚に。写しの大きさ（836 か 896 か）は自分で見分ける：python3 hozon_c.py <名前.png>
import sys, glob, os, cv2, numpy as np
A = '/home/claude/notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/ai/'; f = sorted(glob.glob('/tmp/claude-tool-results/*/*.png'), key=lambda p: (os.path.getmtime(p)))[-2:]; L, R = [cv2.imread(p) for p in f]
if (L[:900, -40:].max(2) < 8).all(): L, R = R, L                         # 右はしが黒い方が右
zure = lambda p, q: float(np.abs(p[20:920, -3].astype(int) - q[20:920, 1]).mean())
if L.shape[1] == 836 and zure(R, L) < zure(L, R): L, R = R, L              # 836 の2枚は、つなぎ目が合う並びにする（時刻が同じで逆になることがある）
w = 1672 - L.shape[1]; im = np.hstack([L, R[:, :w]])[:940]; print(sys.argv[1], im.shape, 'つなぎ目のずれ', round(float(np.abs(im[:, L.shape[1] - 2].astype(int) - im[:, L.shape[1] + 1]).mean()), 1)); cv2.imwrite(A + sys.argv[1], im)
