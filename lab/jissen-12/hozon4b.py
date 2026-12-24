# 4:3 の絵（幅836で出し、[0,0,418,471] [418,0,836,471] [0,156,418,627] [418,156,836,627] を1秒ずつあけて写す）を1枚に：python3 hozon4b.py <名前.png>
import sys, glob, os, cv2, numpy as np
A = '/home/claude/notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/ai/'; f = sorted(glob.glob('/tmp/claude-tool-results/*/*.png'), key=os.path.getmtime)[-4:]; q = [cv2.imread(p) for p in f]
im = np.vstack([np.hstack(q[:2])[:312], np.hstack(q[2:])]); cv2.imwrite(A + sys.argv[1], im); print(sys.argv[1], im.shape, 'つなぎ目のずれ', round(float(np.abs(im[60:900, 834].astype(int) - im[60:900, 837]).mean()), 1))
