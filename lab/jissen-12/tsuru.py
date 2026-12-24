# マナヅルの歩き（4-20。作り手・12月25日「歩き方まだ違和感」：歩く絵2枚を入れかえて横へすべらせていた）
#   足：着いた足は地面で止まり、体が進む。上げた足は、かかとを後ろへ曲げて高く上げ、指をすぼめ、前で開いて着く
#   首：ツルやハトの歩き。頭はその場に残り（体だけ進む）、次に前へすっと出る。1歩に1回
#   使い方：TsuruAruki(絵).draw(im, x, y, 大きさ, 進んだ長さpx, tatsu=0〜1)  tatsu＝1 で立ち止まる
import math, numpy as np, cv2
from kumi import put
class TsuruAruki:
    HIP, HY, FY, L1, L2, S, D = (134.0, 156.0), 214.0, 384.0, 82.0, 96.0, 118.0, 0.64
    def __init__(s, sp):
        s.C = s.S / s.D; o, a = sp[:2]; a = a.astype(np.float32).copy(); a[240:, :196] = 0; s.o, s.a = o, a; h, w = a.shape; s.yy, s.xx = np.mgrid[0:h, 0:w].astype(np.float32)
        q = np.clip((150 - s.yy) / 100.0, 0, 1); s.w = q * q * (3 - 2 * q); s.anc = (146.0, s.FY)      # w＝首から上ほど大きく動く
    def _ashi(s, ph, ta):
        ph %= 1.0
        if ph < s.D: return (-s.S / 2 + s.S * ph / s.D) * (1 - ta), 0.0, 0.0
        q = (ph - s.D) / (1 - s.D); e = q * q * (3 - 2 * q); return (s.S / 2 - s.S * e) * (1 - ta), -46 * math.sin(math.pi * q) ** 1.2 * (1 - ta), math.sin(math.pi * min(q * 1.15, 1)) * (1 - ta)
    def draw(s, im, x, y, sc, dist, tatsu=0.0, atama=0.0):
        """x,y＝足もと。左向き。dist＝歩き始めてから進んだ長さ（画面の px）。atama＝頭を前後へ動かす量（立ち止まっているとき用）"""
        ph = dist / (s.C * sc); ax, ay = s.anc; bob = 3.0 * math.cos(4 * math.pi * ph) * (1 - tatsu); P = lambda px, py: (int(round((x + (px - ax) * sc) * 16)), int(round((y + (py - ay) * sc) * 16)))
        pink, dark, momo = np.array((158, 152, 218.0)), 0.80, np.array((132, 122, 122.0))
        for j, hx in enumerate(s.HIP):                                                          # 奥の足（少し暗い）→ 手前の足
            fx, fy, ag = s._ashi(ph + 0.5 * j, tatsu); f = dark if j == 0 else 1.0; hip = (hx, s.HY + bob); ft = (hx + fx, s.FY + fy)
            dx, dy = ft[0] - hip[0], ft[1] - hip[1]; d = min(math.hypot(dx, dy), s.L1 + s.L2 - 0.4); a0 = math.atan2(dy, dx); a1 = math.acos(min(max((s.L1 ** 2 + d * d - s.L2 ** 2) / (2 * s.L1 * d), -1), 1)); kn = (hip[0] + s.L1 * math.cos(a0 - a1), hip[1] + s.L1 * math.sin(a0 - a1))
            c = tuple(float(v) for v in pink * f); m = tuple(float(v) for v in momo * f); th = lambda v: max(int(round(v * sc)), 2)
            cv2.line(im, P(*hip), P(*kn), c, th(8), cv2.LINE_AA, 4); cv2.line(im, P(*kn), P(*ft), c, th(7), cv2.LINE_AA, 4); cv2.circle(im, P(*kn), int(6.5 * sc * 16), c, -1, cv2.LINE_AA, 4)
            ux, uy = (kn[0] - hip[0]) / s.L1, (kn[1] - hip[1]) / s.L1; e = (hip[0] + ux * 58, hip[1] + uy * 58)        # ももの羽：先が細い
            cv2.fillPoly(im, [np.array([P(hip[0] - uy * 15, hip[1] + ux * 15), P(e[0] - uy * 5, e[1] + ux * 5), P(e[0] + uy * 5, e[1] - ux * 5), P(hip[0] + uy * 15, hip[1] - ux * 15)], np.int32)], m, cv2.LINE_AA, 4)
            for an, ln in ((180, 25), (207, 22), (155, 20), (4, 13)):                             # 指：上げているあいだは、すぼめて下へ垂らす
                r = math.radians(an); tx, ty = math.cos(r) * ln, -math.sin(r) * ln * 0.32; k = min(ag * 1.3, 1); tx, ty = tx * (1 - k) + (9 + (an - 180) * 0.05 if an > 90 else 13) * k, ty * (1 - k) + ln * 0.85 * k; cv2.line(im, P(*ft), P(ft[0] + tx, ft[1] + ty), c, th(5), cv2.LINE_AA, 4)
        q = (ph * 2 + 0.1) % 1.0; mv = 15 * (1 - 2 * (q / 0.62)) if q < 0.62 else -15 + 30 * (lambda v: v * v * (3 - 2 * v))((q - 0.62) / 0.38)      # ＋＝前（左）。q<0.62：頭は残る／あとは前へ出る
        mv = mv * (1 - tatsu) + atama; pad = 30      # 頭が前へ出たとき、絵の左のはしで切れないように
        mx2 = np.hstack([s.xx[:, :pad] - pad, s.xx]) + mv * np.hstack([s.w[:, :pad], s.w]); yy2 = np.hstack([s.yy[:, :pad], s.yy]); o = cv2.remap(s.o, mx2, yy2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); a = cv2.remap(s.a, mx2, yy2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        put(im, (o, a), x, y + bob * sc, sc, anchor=(ax + pad, ay))
