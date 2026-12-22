# ChatGPT の絵（左右2枚の切り抜き）を1枚にして ai/ に保存： python3 hozon.py <名前.png> <左のID> <右のID>
import sys, glob, cv2, numpy as np
T = '/tmp/claude-tool-results/5bc2f8cd-b937-599a-8f68-ac688dcc6090/'; A = '/home/claude/notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/ai/'
l, r = [cv2.imread(glob.glob(T + '*' + k + '*.png')[0]) for k in sys.argv[2:4]]; im = np.hstack([l, r])[:940]; cv2.imwrite(A + sys.argv[1], im); print(sys.argv[1], im.shape)
