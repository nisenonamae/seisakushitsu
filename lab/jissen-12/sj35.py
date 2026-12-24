# sj35「頭の上」（4-23）— 12月24日に作り直し（作り手「ここ使い回し」→ 冒頭の町の絵をやめて、新しい絵に）
#   4-22 の最後の図の「月」へカメラが寄る → その月が、町の夜空の満月になる（大きさと場所が合った所で替える）→ カメラが引くと屋根の連なり。月の前を群れの影が横切る
from dougu import *
import sj34 as S34, kooba as KB
M, T_END = narr('sj35')
MC = cv2.imread(AI + 'sj35_machi.png')[:, :-10]; SB = max(W / MC.shape[1], H / MC.shape[0]); TM = (1098.0, 367.0, 99.0)     # 町の絵の月（まん中と半径）
F0 = S34.frame(S34.T_END - 0.04); _g = cv2.cvtColor(F0, cv2.COLOR_BGR2GRAY); _m = (_g > 170).astype(np.uint8); _m[:, :1200] = 0; _n, _l, _st, _c = cv2.connectedComponentsWithStats(_m); _i = 1 + int(np.argmax(_st[1:, 4])); ZM = (float(_c[_i][0]), float(_c[_i][1]), math.sqrt(_st[_i][4] / math.pi))
Z1 = 2.2; ZA = TM[2] * SB * Z1 / ZM[2]; T_KAE = 1.15                # 図の月を ZA 倍にすると、町の絵（Z1 倍）の月と同じ大きさ
def machi(t):
    e = smooth(seg(t, T_KAE, T_END - 0.5)); z = Z1 + (1.0 - Z1) * e; s = SB * z; w, h = W / s, H / s; cx = min(max(TM[0] + (MC.shape[1] / 2 - TM[0]) * e, w / 2), MC.shape[1] - w / 2); cy = min(max(TM[1] + (MC.shape[0] - TM[1]) * e, h / 2), MC.shape[0] - h / 2)
    im = cv2.warpAffine(MC, np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); P = lambda x, y: (W / 2 + (x - cx) * s, H / 2 + (y - cy) * s)
    for i in range(9):                                              # 群れの影：月の前を右から左へ
        d = abs(i - 4); x = TM[0] + 520 - 300 * (t - 0.9) + d * 46 - (i - 4) * 6; y = TM[1] - 10 + (i - 4) * 30 + 5 * math.sin(t * 2 + i); X, Y = P(x, y); p = (t * 6.5 + i * 0.37) % 1.0; k = KB.HORD[int(p * 6)]
        sp = (np.full_like(KB.TOBU[k][0], (38, 22, 26)), KB.TOBU[k][1]); put(im, sp, X, Y, 0.17 * s / SB, anchor=KB.HB[k])
    return im
def zu(t):
    e = smooth(seg(t, 0.15, T_KAE)); z = math.exp(math.log(ZA) * e); px, py = ZM[0] + (W / 2 - ZM[0]) * e, ZM[1] + (H / 2 - ZM[1]) * e
    return cv2.warpAffine(F0, np.float32([[z, 0, px - ZM[0] * z], [0, z, py - ZM[1] * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def frame(t):
    if t < T_KAE - 0.25: return zu(t)
    if t < T_KAE: return cv2.addWeighted(zu(t), 1 - seg(t, T_KAE - 0.25, T_KAE), machi(T_KAE), seg(t, T_KAE - 0.25, T_KAE), 0)   # 同じ大きさ・同じ場所の月どうしで替える
    return machi(t)
if __name__ == '__main__': run(frame, T_END, 'sj35')
