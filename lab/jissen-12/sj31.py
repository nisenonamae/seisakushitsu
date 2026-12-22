# sj31「100万羽のねぐら」（4-19）
# ナガランド。10月、夕暮れの空が鳥で埋まります → 山あいのダム湖の夕空に、鳥の点がどんどん増えて渦をまく／1つのねぐらに100万羽以上 → 手前の枝と電線にびっしり並ぶ
# シロアリを食べて… → 空の点の間を、数羽が大きく横切る／2012年の秋…網で捕られていた → 画面が暗く沈み、空に網の線／村の人たちは網をたたみ → 網がたたまれて消える（人の手は描かない・作り手の決まり）
# 翌年…1羽もいませんでした → 明るさが戻り、鳥の渦／マラソン大会 → そのまま（走る人は描いていない）
# 要確認：ねぐらの絵は想像
from dougu import *
M, T_END = narr('sj31')
HY = Tori('sj30_hayabusa.png'); DAM = bg('sj31_dam.png')
_r = np.random.RandomState(12); N = 2600; PA = _r.uniform(0, 6.28, N); PR = _r.uniform(0.05, 1.0, N) ** 0.6; PW = _r.uniform(0.25, 0.7, N); PS = _r.choice([2, 2, 3, 3, 4], N)
EDA = [(x, 0.0) for x in ()]
SEN1 = [(40 + 46 * i, 792 + 0.055 * (40 + 46 * i) - 6) for i in range(40)]; SEN2 = [(60 + 46 * i, 842 + 0.04 * (60 + 46 * i) - 6) for i in range(40)]
T_AMI, T_TATAMU, T_YOKU = M['2012年'] - 0.2, M['村の人たち'] - 0.2, M['翌年'] - 0.2
def dam(t):
    im = DAM.copy(); n = int(N * smooth(seg(t, M['10月'] - 0.3, M['100万羽以上'] + 0.6))); kurai = smooth(seg(t, T_AMI, T_AMI + 0.8)) * (1 - smooth(seg(t, T_YOKU, T_YOKU + 0.8)))
    th = PA[:n] + t * PW[:n]; x = 960 + (760 * PR[:n]) * np.cos(th) + 120 * np.sin(th * 0.5 + t * 0.2); y = 330 + (250 * PR[:n]) * np.sin(th) * (0.6 + 0.4 * np.sin(PA[:n] * 3))
    for xi, yi, si in zip(x.astype(int), y.astype(int), PS[:n]):
        if 0 <= xi < W - 8 and 20 <= yi < 660: cv2.line(im, (xi - si * 2, yi), (xi + si * 2, yi - 1), (50, 36, 48), si, cv2.LINE_AA)
    m = int(len(SEN1) * smooth(seg(t, M['1つのねぐら'] - 0.2, M['100万羽以上'] + 1.2)))
    for (xa, ya), (xb, yb) in zip(SEN1[:m], SEN2[:m]): HY.tatsu(im, xa, ya, 0.14, 0); HY.tatsu(im, xb, yb, 0.16, 1 if (int(xb) // 46) % 3 else 0)
    if M['シロアリを'] - 0.3 < t < T_AMI:
        for j in range(4): u = ((t - M['シロアリを']) * 0.35 + j * 0.27) % 1.0; HY.tobu(im, 2100 - 2400 * u, 250 + 110 * j + 80 * math.sin(u * 9 + j), 0.34 + 0.05 * j, t, ph=j * 0.3, hz=6)
    if kurai > 0:
        im = cv2.addWeighted(im, 1 - 0.45 * kurai, np.zeros_like(im), 0.45 * kurai, 0); op = 1 - smooth(seg(t, T_TATAMU + 0.5, T_TATAMU + 2.2)); wd = int(1500 * op)   # 網：谷に張られ、たたまれていく
        if wd > 20:
            lay = im.copy(); x0 = 210
            for i in range(0, wd, 46): cv2.line(lay, (x0 + i, 150), (x0 + i, 640), (210, 210, 220), 2, cv2.LINE_AA)
            for j in range(150, 641, 46): cv2.line(lay, (x0, j), (x0 + wd, j), (210, 210, 220), 2, cv2.LINE_AA)
            cv2.line(lay, (x0, 150), (x0, 700), (60, 50, 60), 10, cv2.LINE_AA); cv2.line(lay, (x0 + wd, 150), (x0 + wd, 700), (60, 50, 60), 10, cv2.LINE_AA); im = cv2.addWeighted(im, 1 - 0.8 * kurai, lay, 0.8 * kurai, 0)
    return im
frame = dam
if __name__ == '__main__': run(frame, T_END, 'sj31')
