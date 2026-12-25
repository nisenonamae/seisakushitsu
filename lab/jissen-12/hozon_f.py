# ChatGPT の絵（左右2枚の写し。重なりあり）をつないで ai/ に保存：python3 hozon_f.py <名前.png> [何組前か（0＝いちばん新しい2枚）] [幅 高さ]
#   ログ F・12月25日：写しの大きさは画面の幅で毎回変わるので、写しの幅から、つなぐ所を計算する
import sys, glob, os, cv2, numpy as np
A = '/home/claude/notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/ai/'
f = sorted(glob.glob('/tmp/claude-tool-results/*/*.png'), key=lambda p: int(os.path.basename(p).split('-blob-')[1].split('-')[0]))   # 名前の中の時刻の順（保存の時刻は左右が逆になることがある）
k = int(sys.argv[2]) if len(sys.argv) > 2 else 0; w, h = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1672, 941)
L, R = [cv2.imread(p) for p in f[len(f) - 2 * k - 2:len(f) - 2 * k]]; x = int(round(L.shape[1] * 380 / 400.0))   # 写す範囲は 左 [0,400]・右 [380,780]（画面の座標）と決めておく。右は左の 380/400 の所から始まる
im = np.hstack([L[:h, :x], R[:h]])[:, :w]; cv2.imwrite(A + sys.argv[1], im); print(sys.argv[1], im.shape, 'つなぎ目', x)
