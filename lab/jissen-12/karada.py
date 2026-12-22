# 体の中の図（脂肪と内臓）。fat＝脂肪の割合 0〜1、nai＝内臓の大きさ 1（ふつう）〜0.45（縮めた）
from dougu import *
BGC = (74, 52, 44)
def zu(fat, nai, cx=960, cy=560, s=1.0, im=None, hikaru=0.0):
    im = np.full((H, W, 3), BGC, np.uint8) if im is None else im
    def E(x, y, a, b, col, rot=0): cv2.ellipse(im, (int(cx + x * s), int(cy + y * s)), (int(a * s), int(b * s)), rot, 0, 360, col, -1, cv2.LINE_AA)
    body = (150, 170, 200); E(0, 0, 470, 235, body, -6); E(-430, -95, 120, 105, body)                                   # 体と頭（左向き）
    cv2.fillPoly(im, [np.array([(cx - 520 * s, cy - 120 * s), (cx - 900 * s, cy - 150 * s), (cx - 520 * s, cy - 78 * s)], np.int32)], (120, 130, 150), cv2.LINE_AA)   # くちばし
    cv2.fillPoly(im, [np.array([(cx + 380 * s, cy - 90 * s), (cx + 640 * s, cy - 40 * s), (cx + 400 * s, cy + 40 * s)], np.int32)], body, cv2.LINE_AA)               # 尾
    E(-470, -120, 13, 13, (30, 30, 40))
    E(0, 6, 430 * (0.25 + 0.75 * fat) ** 0.5 + 1, 200 * (0.25 + 0.75 * fat) ** 0.5 + 1, (110 + int(60 * hikaru), 214, 250), -6)                                      # 脂肪（黄色）
    k = nai
    E(-130, 10, 120 * k, 82 * k, (140, 120, 226), 20)                                                                                                                 # 胃（桃色）
    for i in range(5): E(40 + 44 * i * k, 40 + (18 if i % 2 else -18) * k, 44 * k, 44 * k, (156, 150, 238))                                                            # 腸
    E(-40, -70, 110 * k, 60 * k, (60, 70, 150), -10)                                                                                                                  # 肝臓（赤茶）
    return im
def bou(im, a, frac):                                                # 人でいえば：60 のうち 33（55%）が脂肪、の棒
    if a <= 0: return im
    x0, x1, y0, y1 = 460, 1460, 930, 990; lay = im.copy(); cv2.rectangle(lay, (x0, y0), (x1, y1), (150, 170, 200), -1, cv2.LINE_AA); cv2.rectangle(lay, (x0, y0), (int(x0 + (x1 - x0) * frac), y1), (140, 214, 250), -1, cv2.LINE_AA)
    for i in range(1, 6): cv2.line(lay, (x0 + (x1 - x0) * i // 6, y0), (x0 + (x1 - x0) * i // 6, y1), BGC, 3)
    return cv2.addWeighted(im, 1 - a, lay, a, 0)
