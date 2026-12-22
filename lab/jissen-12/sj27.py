# sj27「アマツバメ（降りない鳥）」（4-15）
# コウノトリと一緒に…ドイツまで → 夕方のドイツの村の屋根。煙突の巣にコウノトリ／鎌の形の翼をした鳥が飛び回って → アマツバメ（プログラムの影絵）が輪をかいて飛ぶ
# 10か月のうち99パーセント以上を飛んで → 10か月ぶんの帯（10こに区切った帯が、ほぼ全部「空」の色で満ちる。最後に細い1本だけ別の色）／休む場所そのものを空に → 屋根の空を飛ぶ群れ
# 要確認：アマツバメの形は影絵
from dougu import *
M, T_END = narr('sj27')
KOU = Tori('sj25_kou.png'); YANE = bg('sj27_yane.png'); NEST = (648.0, 640.0)
def kama(im, x, y, s, th, col=(40, 30, 34)):                         # 鎌の形の翼の影絵（th＝進む向き）
    c, sn = math.cos(th), math.sin(th); R = lambda a, b: (x + (a * c - b * sn) * s, y + (a * sn + b * c) * s)
    cv2.fillPoly(im, [np.array([R(34, 0), R(8, -10), R(-22, -74), R(-46, -92), R(-30, -52), R(-18, -8), R(-58, 0), R(-18, 8), R(-30, 52), R(-46, 92), R(-22, 74), R(8, 10)], np.int32)], col, cv2.LINE_AA)
SW = [(700 + 140 * i, 300 + 30 * (i % 3), 0.9 + 0.12 * i, i * 1.1, 0.5 + 0.08 * (i % 4)) for i in range(7)]
T_OBI = M['スウェーデン'] - 0.2; T_SORA = M['ここまで'] - 0.2
def yane(t, n=7):
    im = YANE.copy(); KOU.tatsu(im, NEST[0], NEST[1], 0.62, 0 if int(t * 0.4) % 2 == 0 else 3, sy=1 + 0.01 * math.sin(t * 4))
    if t > M['コウノトリが巣'] - 0.6:
        for cx, cy, w, ph, s in SW[:n]: th = t * w * 1.3 + ph; kama(im, cx + 420 * math.cos(th), cy + 150 * math.sin(th * 1.0) + 60 * math.sin(th * 2), s, th + math.pi / 2 + 0.3 * math.cos(th * 2))
    return im
def obi(t):
    im = np.full((H, W, 3), (74, 52, 44), np.uint8); g = smooth(seg(t, M['10か月'] - 0.2, M['99パーセント'] + 0.9)); x0, x1 = 260, 1660
    cv2.rectangle(im, (x0, 470), (x1, 610), (110, 92, 84), -1, cv2.LINE_AA); xe = int(x0 + (x1 - x0) * g); cv2.rectangle(im, (x0, 470), (xe, 610), (240, 200, 130), -1, cv2.LINE_AA)
    if g >= 1: cv2.rectangle(im, (x1 - 10, 470), (x1, 610), (90, 130, 200), -1)                        # 降りていた時間（1パーセント未満）
    for i in range(1, 10): cv2.line(im, (x0 + (x1 - x0) * i // 10, 470), (x0 + (x1 - x0) * i // 10, 610), (74, 52, 44), 5)
    kama(im, min(xe, x1 - 40), 400 + 18 * math.sin(t * 3), 0.8, 0.0, (240, 226, 214)); return im
def frame(t):
    if t < T_OBI + 0.35: return toke(yane(t), obi(t), smooth(seg(t, T_OBI, T_OBI + 0.35)))
    return toke(obi(t), yane(t), smooth(seg(t, T_SORA, T_SORA + 0.4)))
if __name__ == '__main__': run(frame, T_END, 'sj27')
