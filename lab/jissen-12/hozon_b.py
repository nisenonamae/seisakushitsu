# ChatGPT の絵（左右2枚の写し・それぞれ 836×942）をつないで ai/ に保存：python3 hozon_b.py <名前.png> [何組前か（0＝いちばん新しい2枚）]
import sys, glob, os, cv2, numpy as np
A = '/home/claude/notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/ai/'
f = sorted(glob.glob('/tmp/claude-tool-results/*/*.png'), key=os.path.getmtime); k = int(sys.argv[2]) if len(sys.argv) > 2 else 0
f = f[len(f) - 2 * k - 2:len(f) - 2 * k]; im = np.hstack([cv2.imread(p) for p in f])[:940]; cv2.imwrite(A + sys.argv[1], im); print(sys.argv[1], im.shape)
