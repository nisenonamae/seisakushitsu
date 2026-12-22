# sj14「南の海へ」（4-2。渡り1：オオジシギの続き）
# 言葉と画面
#   8月、この鳥は南の海へ飛び立ちます        → 4-1 の夕方の草むらのまま。鳥がかがんで、飛び立つ
#   その先はほとんどが海                     → 絵の地図（日本〜オーストラリア）。北海道の点から、線が南へ伸びはじめる。画面は点について南へ下がっていく
#   昼も夜も飛びつづけて3日から5日           → 進むあいだ、地図が 昼 → 夜 → 昼 … と4回入れかわる
#   7000キロ以上先のオーストラリアの湿地に降ります → オーストラリアの東に着く。波紋
# 要確認：道すじはおおよそ（北海道・苫小牧あたり → 太平洋をまっすぐ南 → ニューギニアの東 → オーストラリア東部。環境省 RDB 2026「太平洋上を直接渡った」）。
#         「3日から5日・7000キロ以上」は肉付けの数字。Canon の図鑑の例は「6日後にパプアニューギニア・約5800キロ」で、数字が合わない → 作り手に確認
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sj13 as D, sj08 as S8, shirushi as SH
from kumi import encode
from zenza3 import seg, smooth
from sj01_v6 import catmull
W, H, FPS = 1920, 1080, 30
N = json.load(open('/tmp/narr_vv/sj14_yukkuri.json'))['all']; LEAD = 0.3
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.45
T_TOBU = M['飛び立ち'] - 0.1; T_MAP = M['その先は'] - 0.25; T_GO, T_AR = M['その先は'] + 0.1, M['オーストラリア'] + 0.5
L0, L1, B0, B1, PD = 100.0, 180.0, -50.0, 56.0, 27.0; KX = S8.KX
def XY(lon, lat): return ((lon - L0) * PD * KX, (B1 - lat) * PD)
ART = S8.CE_.make(L0, L1, B0, B1, PD)
YORU = np.clip(ART.astype(np.float32) * 0.34 + np.array((88, 32, 28), np.float32) * 0.66, 0, 255).astype(np.uint8)
RP = catmull([XY(*p) for p in ((141.7, 42.7), (144, 30), (147, 12), (150, -4), (152, -20), (151.2, -32.5))], n=400)[0]
def chizu(t):
    g = smooth(seg(t, T_GO, T_AR)); i = int(g * (len(RP) - 1)); px, py = RP[i]
    cy = min(max(py + 60, H / 2), ART.shape[0] - H / 2); cx = min(max(px, W / 2), ART.shape[1] - W / 2); x0, y0 = int(cx - W / 2), int(cy - H / 2)
    nt = 0.5 - 0.5 * math.cos(2 * math.pi * 4 * seg(t, M['昼も'] - 0.2, T_AR - 0.2))      # 昼と夜が4回入れかわる
    im = cv2.addWeighted(ART[y0:y0 + H, x0:x0 + W], 1 - nt, YORU[y0:y0 + H, x0:x0 + W], nt, 0)
    if i > 1: SH.sen(im, [(int(x - x0), int(y - y0)) for x, y in RP[:i + 1:4]], w=9)
    sx, sy = XY(141.7, 42.7); SH.ten(im, int(sx - x0), int(sy - y0), 12)
    if g >= 1: SH.hamon(im, int(px - x0), int(py - y0), seg(t, T_AR, T_END))
    SH.ten(im, int(px - x0), int(py - y0), 14 * (1 + 0.25 * math.exp(-max(t - T_AR, 0) * 5) * math.sin(max(t - T_AR, 0) * 20) * (t > T_AR)))
    return im
def frame(t):
    if t < T_MAP + 0.35:
        fr = D.kusa(D.T_END + t, tobu=t - T_TOBU if t > T_TOBU - 0.3 else None)
        if t >= T_MAP: k = smooth(seg(t, T_MAP, T_MAP + 0.35)); fr = cv2.addWeighted(fr, 1 - k, chizu(t), k, 0)
        return fr
    return chizu(t)
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj14_v.mp4'
    encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
