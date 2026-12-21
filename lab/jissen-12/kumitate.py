# ChatGPT の絵を、画面の左右2枚の切り抜きから1枚に組み立てる（ページの拡大率が変わったので、切り抜き＝もとの絵と同じ画素数。左 910px＋右の残り）
import sys, cv2, numpy as np
out, w, h, L, R = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), cv2.imread(sys.argv[4]), cv2.imread(sys.argv[5])
im = np.hstack([L[:h, :910], R[:h, :w - 910]]); cv2.imwrite(out, im); print(out, im.shape)
