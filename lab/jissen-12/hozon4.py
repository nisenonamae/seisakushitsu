# 縦に長い絵（左上・右上・左下・右下の4枚の写し）を1枚に：python3 hozon4.py <名前.png> <絵の高さ（836px 幅で出したときの高さ×2）>
import sys, glob, os, cv2, numpy as np
A = '/home/claude/notion-daily/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/ai/'; f = sorted(glob.glob('/tmp/claude-tool-results/*/*.png'), key=os.path.getmtime)[-4:]; q = [cv2.imread(p) for p in f]
im = np.vstack([np.hstack(q[:2]), np.hstack(q[2:])])[:int(sys.argv[2])]; cv2.imwrite(A + sys.argv[1], im); print(sys.argv[1], im.shape)
