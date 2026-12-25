# sj07「首に刺さった槍」
# 言葉と画面
#   ところが、様子がおかしい         → 野原に立つコウノトリへ、カメラがぐっと寄っていく（sj06 の続き）
#   首から、棒のような物が突き出して → 上半身の大写し。長い首を、棒が斜めに横切っている（左下から右上へ、画面の対角線）。鳥はまばたきする
#   棒の正体は、長さ75センチほどの槍で → カメラが棒をたどって右上へ。先に、鉄の穂先とひもの巻きが見えてくる
#   首を縦に貫いたまま、鳥は生きて飛んでいました → 空。槍を付けたまま、ゆったり羽ばたいて飛んでいく（雲と大地が流れる）
import sys, os, math, json, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import modoru as MO
import zenza3 as Z3
from kumi import load, encode, put, keyG
from zenza3 import seg, smooth
from scipy.interpolate import PchipInterpolator as _P
W, H, FPS = 1920, 1080, 30
AI = Z3.AI
N = json.load(open('/tmp/narr_vv/sj07_yukkuri.json'))['all']; LEAD = 0.35
M = {w: LEAD + v for w, v in N['marks'].items()}; T_END = LEAD + N['dur'] + 0.3
# ---- 3版（作り手・2026-12-25）：下絵 OK（透かしと切り替えをなくす）＋メモ「ほかの鳥の時みたいに、ちょっと拡大したら現実度をあげるやつで」
#   野原の1羽へ寄りつづける（奥だけだんだんぼける）→ 同じ場所・同じ大きさになった所で、羽の1枚1枚が見える近くの絵（ai/yori_koutatsu.png）に → 槍をたどって穂先 → 引くと元の姿 → かがんで、けって、飛び立つ（ai/sj07_tobitatsu8.png）→ カメラも一緒に同じ野原の空へ
#   鳥と奥の景色は別々のカメラ（近い物へ寄るとき、遠くの丘はほとんど大きくならない）
import kirinuki as RB
from kirinuki import kesu_mg
def chikai(fn, r, c, nobi=0.0):                                         # 近くの絵：内がわは元の絵の色のまま（赤いくちばしが地のマゼンタに引かれて茶色くなっていた）。nobi：右はしで切れた体を、下がりぐあい nobi で少し先まで続ける
    raw = load(AI + fn); L = RB.masu(fn, r, c); out = []
    for i, (o, a) in enumerate(L):
        h, w = a.shape; y, x = divmod(i, c); y0, x0 = int(round(y * raw.shape[0] / r)), int(round(x * raw.shape[1] / c)); q = raw[y0:y0 + h, x0:x0 + w]; qf = q.astype(np.float32); d = np.minimum(qf[..., 0], qf[..., 2]) - qf[..., 1]; rb = qf[..., 2] - qf[..., 0]          # rb：赤いくちばし・脚は、地のマゼンタとちがって赤だけが強い
        a = np.maximum(np.clip((110 - d) / 95, 0, 1), np.clip((rb - 25) / 65, 0, 1)).astype(np.float32); n_, lb, st, _ = cv2.connectedComponentsWithStats((a > 0.05).astype(np.uint8)); a[(st[:, 4] < 60)[lb]] = 0
        inn = cv2.erode(((d < 20) | (rb > 90)).astype(np.uint8), np.ones((3, 3), np.uint8)); _, lb = cv2.distanceTransformWithLabels(1 - inn, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); tb = np.zeros((lb.max() + 1, 3), np.uint8); tb[lb[inn > 0]] = q[inn > 0]; o = np.where((inn > 0)[..., None], q, tb[lb])      # ふちの色は、いちばん近い内がわの色で塗る（緑や桃色の点が残らない）
        if nobi:
            e = 190; o2 = np.zeros((h + 150, w + e, 3), np.uint8); a2 = np.zeros((h + 150, w + e), np.float32); o2[:h, :w] = o; a2[:h, :w] = a; o2[h - 4:, :w] = o[h - 5]; a2[h - 4:, :w] = a[h - 5]; o2[:, w - 5:] = 0; a2[:, w - 5:] = 0
            for j in range(e + 5):
                d = int(nobi * j); co, ca = o2[:h + 150 - d, w - 6].copy(), a2[:h + 150 - d, w - 6].copy(); o2[d:, w - 5 + j] = co; a2[d:, w - 5 + j] = ca
            o, a = o2, a2
        out.append((o, a))
    return out
MA = chikai('yori_koutatsu.png', 2, 2, nobi=0.62); KR = 2.7; KN = (331.0, 200.0)      # 近くの絵：小さい絵の何倍か・首の、槍が通る所
# 近くで見る槍（作り手・2026-12-25「コウノトリがリアルなのに対して槍がチープで見づらい」）：打ちきたえた鉄・腱の巻き・木目のある柄（ai/yori_yari.png）。穂先が左。近くの鳥の絵のときだけ使う
def _yari_c():
    q = load(AI + 'yori_yari.png').astype(np.float32); d = np.minimum(q[..., 0], q[..., 2]) - q[..., 1]; a = (d < 45).astype(np.uint8); a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)); a = cv2.erode(a, np.ones((5, 5), np.uint8)).astype(np.float32); a = cv2.GaussianBlur(a, (0, 0), 1.0); ys, xs = np.where(a > 0.5); y0, y1, x0, x1 = ys.min() - 3, ys.max() + 4, xs.min() - 2, xs.max() + 3
    o = q[y0:y1, x0:x1]; a = a[y0:y1, x0:x1]; inn = cv2.erode((d[y0:y1, x0:x1] < 25).astype(np.uint8), np.ones((5, 5), np.uint8)); o = cv2.inpaint(np.clip(o, 0, 255).astype(np.uint8), ((inn == 0) & (a > 0)).astype(np.uint8), 3, cv2.INPAINT_TELEA); a = a.astype(np.float32)
    # 柄をのばす（作り手・12月25日「槍の長さが75cmで足りているのか不自然」）：頼んだ絵は穂先が全体の 27% もあった（実物は 5% ほど）。柄の所を鏡写しで1回つぎ足して、穂先を 17% に
    w = o.shape[1]; x0, x1 = int(w * 0.342), int(w * 0.957); ex = lambda m: np.hstack([m[:, :x1], m[:, x1 - 1:x0 - 1:-1], m[:, x1:]]); return ex(o), ex(a)
YC = _yari_c(); YCL = float(YC[0].shape[1]); YLEN = MO.YK * MO.YL; YPV = MO.YPIV[0] / MO.YL; MAKI = 0.183      # 長さ（遠くの槍と同じ）・首の所・ひもの巻きの所（穂先からの割合）
YCU = (YC[0][::-1].copy(), YC[1][::-1].copy())      # YCU＝上下を返した物（穂先が右を向くとき、光が上から当たるように）
def yari_chika(fr, x, y, q, rot, e=None):                                # (x, y)＝首の、槍が通る所。長さは遠くの槍と同じ（75cm＝YLEN）
    put(fr, e or (YCU if math.cos(math.radians(rot)) < 0 else YC), x, y, YLEN * q / YCL, anchor=(YCL * YPV, YC[0].shape[0] / 2), rot=rot)
TB8 = RB.masu('sj07_tobitatsu8.png', 2, 4); EYE8 = [(107, 243), (94, 242), (89, 223), (75, 227), (113, 143), (89, 165), (77, 168), (70, 181)]; NEK8 = [((158, 268), (-1, -0.45)), ((146, 268), (-1, -0.45)), ((128, 252), (-0.8, -0.65)), ((122, 250), (-1, -0.4)), ((160, 175), (-0.9, -0.6)), ((136, 196), (-0.8, -0.6)), ((124, 188), (-1, -0.3)), ((122, 198), (-1, -0.2))]
L6, A6 = MO.LND[6], MO.LA_[6]; N6 = MO.LNECK[6][0]; E6 = MO._eye(L6)
# 空を上へ足した野原（1672×1841。元の絵の y は +900）
def _harusora():
    h = MO.HARU.astype(np.float32); so = load(AI + 'sj07_sora.png').astype(np.float32); top = np.median(h[:4], axis=(0, 1)); up = np.array((250, 206, 160), np.float32); g = np.linspace(0, 1, 900, dtype=np.float32)[:, None, None]; g = g * g * (3 - 2 * g)
    ex = np.repeat(up * (1 - g) + top * g, 1672, 1); med = np.median(so, axis=1, keepdims=True); a = np.clip((np.abs(so - med).sum(2) - 14) / 22, 0, 1); a[610:] = 0; a = cv2.GaussianBlur(cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), (0, 0), 0.8)[..., None]
    y0 = 150; ex[y0:y0 + 620] = ex[y0:y0 + 620] * (1 - a[:620]) + so[:620] * a[:620]; return np.clip(np.vstack([ex, h]), 0, 255).astype(np.uint8)
HS = _harusora(); HX = HS.shape[1]; HS = np.hstack([HS[:, ::-1], HS]); HB = {0: HS}
for _r in (3, 7, 14): HB[_r] = cv2.GaussianBlur(HS, (0, 0), _r)
_e = MO.T_END; _z0 = float(MO._f[2](_e)); _c0 = (float(MO._f[0](_e)), float(MO._f[1](_e)))
def oku(cx, cy, z, boke=0.0):                                            # cx, cy は元の野原の絵の座標（空は y が負）。boke：ぼけ（元の絵の px）
    z = max(z, W / 1672); cx = min(max(cx + HX, W / 2 / z), 2 * HX - W / 2 / z); cy = min(max(cy + 900, H / 2 / z), 1841 - H / 2 / z); A = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]])
    wp = lambda im: cv2.warpAffine(im, A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); ks = sorted(HB)
    if boke <= 0: return wp(HS)
    for p, q in zip(ks, ks[1:]):
        if boke <= q: return cv2.addWeighted(wp(HB[p]), 1 - (boke - p) / (q - p), wp(HB[q]), (boke - p) / (q - p), 0)
    return wp(HB[ks[-1]])
def _keys(L): t_ = [k[0] for k in L]; f = [_P(t_, [k[i] for k in L]) for i in range(1, len(L[0]))]; return lambda t: [float(g(min(max(t, t_[0]), t_[-1]))) for g in f]
_S0 = lambda x, y: ((x - _c0[0]) * _z0 + W / 2, (y - _c0[1]) * _z0 + H / 2); _n0 = _S0(MO.LP[0] + (N6[0] - A6[0]) * MO.SC1, MO.LP[1] + (N6[1] - A6[1]) * MO.SC1); _lg = math.log
T_YO = M['首から'] + 0.02; T_TO = M['槍で'] + 0.14; T_HI = T_TO + 0.60; T_KE = T_HI + 0.13         # 寄りきる・引きはじめる・立ち姿にもどる・地面をける（4版：前より0.5秒早くけって、飛ぶ所を長く）
_kq = _keys([(0, _lg(MO.SC1 * _z0), *_n0), (0.3, _lg(MO.SC1 * _z0 * 1.06), _n0[0] + 6, _n0[1] + 4), (T_YO, _lg(5.15), 1078, 498), (M['棒の正体'] - 0.1, _lg(5.4), 1086, 505), (M['槍で'] - 0.12, _lg(8.0), 445, 770), (T_TO, _lg(8.3), 420, 785), ((T_TO + T_HI) / 2, _lg(5.0), 1080, 540), (T_HI - 0.07, _lg(1.42), 1250, 470), (T_HI, _lg(1.36), 1256, 466)])
_kb = _keys([(0, *_c0, _z0, 0), (0.3, _c0[0] - 2, _c0[1] - 6, _z0 * 1.02, 0), (T_YO, 905, 470, 2.7, 13), (M['棒の正体'] - 0.1, 900, 466, 2.75, 14), (M['槍で'] - 0.12, 1010, 440, 2.95, 14), (T_TO, 1015, 438, 3.0, 14), (T_HI - 0.07, 905, 545, 1.5, 0), (T_KE + 0.03, 903, 543, 1.5, 0),
    (T_KE + 0.15, 880, 515, 1.5, 0), (T_KE + 0.30, 790, 350, 1.47, 0), (T_KE + 0.50, 590, 10, 1.42, 0), (T_KE + 0.75, 230, -170, 1.38, 0), (T_KE + 1.2, -230, -270, 1.36, 0), (T_END, -900, -330, 1.34, 0), (T_END + 1.2, -1130, -345, 1.34, 0)])
SWQ = 4.95                                                              # この大きさを越えたら、近くの絵
def sugata(t):                                                          # 近くの姿のしぐさ：まばたき → 飾り羽をふくらませる → 自分の槍を見るように首をかしげる
    tb = M['棒のような']; ts = M['突き出して']; tk = M['棒の正体'] + 0.35
    for a_, b_, k in ((tb + 0.1, tb + 0.22, 1), (ts + 0.1, ts + 0.72, 3), (tk, tk + 1.0, 2), (M['槍で'] + 0.1, M['槍で'] + 0.21, 1)):
        if a_ <= t < b_: return k, t - a_
    e_ = [b_ for b_ in (tb + 0.22, ts + 0.72, tk + 1.0) if t >= b_]; return 0, t - e_[-1] if e_ else 9.0
def tatsu(fr, t):                                                       # 立っている鳥（遠く → 近く → 遠く）
    lq, nx, ny = _kq(t); q = math.exp(lq); an = math.degrees(math.atan2(-0.423, 0.906))
    if q >= SWQ:
        k, u = sugata(t); s = q / KR; ny += 4 * math.sin(t * 1.7); ro = 0.9 * math.exp(-u * 13) * (1 if k else -1) * (u < 0.5) * (k != 1)
        yari_chika(fr, nx, ny, q, an - 180 + 0.5 * math.sin(t * 1.7 + 1) + ro); put(fr, MA[k], nx, ny, s, anchor=KN, rot=ro, sy=1 + 0.006 * math.sin(t * 2.6)); return
    fx, fy = nx + (A6[0] - N6[0]) * q, ny + (A6[1] - N6[1]) * q
    if fy < H + 60: MO.shadow(fr, fx - 4 * q, fy + 3 * q, 70 * q, 10 * q, 0.3, col=(60, 110, 90))
    put(fr, MO.YARI, nx, ny, MO.YK * q, anchor=MO.YPIV, rot=yari_kaku(t), sy=max(1.0, 3.4 / (14 * MO.YK * q))); put(fr, L6, fx, fy, q, anchor=A6, sy=1 + 0.010 * math.sin(t * 2.2))
_q1, _nx1, _ny1 = _kq(T_HI); _q1 = math.exp(_q1); FOOT = (_nx1 + (A6[0] - N6[0]) * _q1, _ny1 + (A6[1] - N6[1]) * _q1)
_koma = [(T_HI, 0), (T_KE - 0.05, 1), (T_KE, 2), (T_KE + 0.055, 3), (T_KE + 0.10, 4), (T_KE + 0.165, 5), (T_KE + 0.23, 6), (T_KE + 0.275, 7)]; T_FL = T_KE + 0.34; HB_ = 0.30      # 羽ばたき：1秒に約3回
_yk = [(T_HI - 0.02, MO.LNECK[6][1])] + [(a_ + 0.03, NEK8[i][1]) for a_, i in _koma]
def yari_kaku(t):                                                       # 槍の向き：コマが替わっても飛ばないように、つないで回す
    A_ = np.degrees(np.unwrap([math.atan2(d[1], d[0]) for _, d in _yk])); return float(np.interp(t, [k[0] for k in _yk], A_)) + MO.YTURN - 180
def tobi_me(t):                                                         # 目の位置（画面）。足が地面についているあいだは足が動かない → けった瞬間から速い（画面の中の動き＋奥の景色の流れで、1秒に体 5〜8こぶん）
    p2 = (FOOT[0] - 176 * _q1, FOOT[1] - 172 * _q1)
    if t < T_KE: return [FOOT[0] - 160 * _q1, FOOT[1] - 130 * _q1]
    u = t - T_KE; w = 1 - math.exp(-u * 5.0); return [p2[0] + (690 - p2[0]) * w, p2[1] + (395 - p2[1]) * w - 7 * math.sin(2 * math.pi * u / HB_) * math.exp(-max(u - 1.3, 0) * 5) * min(u * 4, 1)]
def tobidasu(fr, t):
    x, y = tobi_me(t); sc = _q1 * (1 + 0.42 * smooth(seg(t, T_KE + 0.1, T_KE + 1.3)))
    h = seg(t, T_KE, T_KE + 0.45)
    if h < 1: b_ = _kb(t); MO.shadow(fr, x + 176 * sc, H / 2 + (FOOT[1] - H / 2) * b_[2] / 1.5 + (543 - b_[1]) * b_[2], 70 * sc * (1 - 0.3 * h), 10 * sc, 0.3 * (1 - h), col=(60, 110, 90))      # 影は鳥の真下を、地面といっしょに
    if t < T_FL:
        k = [i for a_, i in _koma if t >= a_][-1]; (n, d) = NEK8[k]; e = EYE8[k]
        if k == 0:                                                     # 足を地面につけたまま、すっと低くなる
            yy = 1.3 - 0.3 * smooth(seg(t, T_HI, T_HI + 0.07)); put(fr, MO.YARI, FOOT[0] + (n[0] - 228) * sc, FOOT[1] + (n[1] - 368) * sc * yy, MO.YK * sc, anchor=MO.YPIV, rot=yari_kaku(t)); put(fr, TB8[0], FOOT[0], FOOT[1], sc, anchor=(228, 368), sy=yy); return
        put(fr, MO.YARI, x + (n[0] - e[0]) * sc, y + (n[1] - e[1]) * sc, MO.YK * sc, anchor=MO.YPIV, rot=yari_kaku(t)); put(fr, TB8[k], x, y, sc, anchor=e); return
    u = t - T_FL; c = int(u / HB_ * 12 + 9) % 12 if u < HB_ * 5.5 else 3; ev = MO._eye(MO.FLP[c]); e = ev or (MO.FA[c][0] - MO._dv[0], MO.FA[c][1] - MO._dv[1])      # もう1回打って、あとは翼を広げてすべる
    ro = -4 + 3 * smooth(seg(u, 0, 1)); n, d = MO.FNECK[c]; r = math.radians(ro); ox, oy = (n[0] - e[0]) * sc, (n[1] - e[1]) * sc
    put(fr, MO.YARI, x + ox * math.cos(r) - oy * math.sin(r), y + ox * math.sin(r) + oy * math.cos(r), MO.YK * sc, anchor=MO.YPIV, rot=math.degrees(math.atan2(d[1], d[0])) + MO.YTURN + ro - 180); put(fr, MO.FLP[c], x, y, sc, anchor=e, rot=ro)
def frame(t):
    cx, cy, z, bo = _kb(t); fr = oku(cx, cy, z, bo)
    if t < T_HI: tatsu(fr, t)
    else: tobidasu(fr, t)
    return fr
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sj07_v.mp4'
    if '--stills' in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index('--stills') + 1].split(',')]
        ims = [cv2.resize(frame(t), (640, 360)) for t in ts]
        for im, t in zip(ims, ts): cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (255, 255, 255), 2); cv2.putText(im, '%.2f' % t, (8, 30), 0, 0.9, (60, 30, 60), 1)
        while len(ims) % 4: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 4]) for i in range(0, len(ims), 4)])); print(out)
    else: encode(frame, int(T_END * FPS), out); print(out, T_END, LEAD)
