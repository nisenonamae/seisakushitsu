# sj13「オオジシギ・草むらの鳥」（本編の1つめ。渡り1：オオジシギの頭）
# 言葉と画面
#   出発は北海道にします。季節は夏の終わり     → 夕方の草むら（sj12 の終わりのまま。鳥はまだ見えない）。ゆっくり右へ
#   背の高い草むらの中に…隠れているのですが、見つかるでしょうか → カメラが右へ動いて引くと、草の中に鳥がいる
#   オオジシギといって                         → 鳥の上に物差し（30センチ）がすっと降りる
#   重さは200グラムほど。缶コーヒー1本と同じくらいです → 鳥の横に缶がぽんと立つ（同じ縮尺。文字なし）
#   昼間はこうして草の中から出てこないので…   → 物差しと缶が引っこむ。鳥にゆっくり寄る
# 要確認：オオジシギの全長 約30センチ・缶の高さ 約10センチ（縮尺の目安）
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sj12 as S12, sj11 as S11
from kumi import encode
from zenza3 import seg, smooth
W, H, FPS = 1920, 1080, 30
N = json.load(open('/tmp/narr_vv/sj13_yukkuri.json'))['all']; LEAD = 0.4
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 1.0
T_P0, T_P1 = M['隠れて'] - 0.2, M['見つかる'] + 0.9
T_R0, T_C0, T_X = M['オオジシギ'] + 0.15, M['缶コーヒー'] - 0.1, M['昼間は'] - 0.15
BX0, BX1 = 792, 1613                                                # 絵の中の鳥：尾の先〜くちばしの先
def cam(t):
    g = smooth(seg(t, T_P0, T_P1)); d = seg(t, 0, T_P0); e = smooth(seg(t, T_X, T_END))
    z = S12.KZ0 + (1.3 - S12.KZ0) * g + 0.16 * e
    return z, S12.KC0[0] + 30 * d + (1130 - S12.KC0[0] - 30) * g + 60 * e, S12.KC0[1] + (650 - S12.KC0[1]) * g + 10 * e
def rr(im, x0, y0, x1, y1, r, col):
    cv2.rectangle(im, (x0 + r, y0), (x1 - r, y1), col, -1, cv2.LINE_AA); cv2.rectangle(im, (x0, y0 + r), (x1, y1 - r), col, -1, cv2.LINE_AA)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)): cv2.circle(im, (cx, cy), r, col, -1, cv2.LINE_AA)
PREV = S11.frame(S11.T_END - 0.04)
def frame(t):
    if t < 0.3: k = smooth(seg(t, 0, 0.3)); return cv2.addWeighted(PREV, 1 - k, frame(0.3), k, 0)   # 鳥の一覧から、すっと草むらへ
    z, cx, cy = cam(t)
    if t < T_R0 - 0.05 or t > T_X + 0.6: return S12.kusa_view(z, cx, cy)
    im = S12.KUSA.copy(); out = seg(t, T_X, T_X + 0.4)
    a = smooth(seg(t, T_R0, T_R0 + 0.45)) * (1 - out)                 # 物差し
    if a > 0:
        y0 = int(372 - 90 * (1 - a)); lay = im.copy(); rr(lay, BX0, y0, BX1, y0 + 50, 8, (206, 232, 246))
        for i in range(31):
            x = int(BX0 + 12 + (BX1 - BX0 - 24) * i / 30); cv2.line(lay, (x, y0 + 50), (x, y0 + 50 - (30 if i % 10 == 0 else 22 if i % 5 == 0 else 13)), (60, 70, 110), 3, cv2.LINE_AA)
        im = cv2.addWeighted(im, 1 - a, lay, a, 0)
    c = seg(t, T_C0, T_C0 + 0.3) * (1 - out)                          # 缶（文字なし）
    if c > 0:
        p = c + 0.2 * math.sin(c * math.pi); hh = int(285 * p); ww = int(146 * (0.9 + 0.1 * p)); x0, yb = 560, 912; lay = im.copy()
        cv2.rectangle(lay, (x0, yb - hh), (x0 + ww, yb), (50, 74, 124), -1, cv2.LINE_AA); cv2.rectangle(lay, (x0 + int(ww * 0.62), yb - hh), (x0 + ww, yb), (40, 58, 100), -1)
        cv2.rectangle(lay, (x0, yb - int(hh * 0.62)), (x0 + ww, yb - int(hh * 0.36)), (190, 222, 240), -1); cv2.rectangle(lay, (x0 + int(ww * 0.62), yb - int(hh * 0.62)), (x0 + ww, yb - int(hh * 0.36)), (160, 196, 220), -1)
        cv2.rectangle(lay, (x0 - 3, yb - hh - 10), (x0 + ww + 3, yb - hh + 8), (200, 204, 210), -1, cv2.LINE_AA); cv2.rectangle(lay, (x0 - 3, yb - 12), (x0 + ww + 3, yb + 4), (170, 176, 184), -1, cv2.LINE_AA)
        im = cv2.addWeighted(im, 1 - min(c * 2, 1), lay, min(c * 2, 1), 0)
    return S12.kusa_view(z, cx, cy, im)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj13_v.mp4'
    encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
