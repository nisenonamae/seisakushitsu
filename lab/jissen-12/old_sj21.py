# sj21「カブトガニの浜」（4-9）
# 5月、満月と新月の夜…無数の甲羅が → 満月の浜を埋めるカブトガニ（月の光の道がゆれる）／メスは砂を掘って緑色の小さな卵 → 砂の断面と緑の卵
# コオバシギはこれを食べる → 朝の浜でついばむ群れ／2週間で体重はほぼ2倍 → 手前の1羽が太っていく／人なら… → 横に、2倍にのびる棒／地球を半周する旅を… → 群れ
# 要確認：砂の断面の卵の深さ・数は説明のための形
from dougu import *
from kooba import *
M, T_END = narr('sj21')
YORU, HAMA = bg('sj21_hama_yoru.png'), bg('sj21_hama_asa.png')
T_SUNA, T_ASA, T_FUTO = M['メスは'] - 0.2, M['内臓を'] - 0.2, M['2週間で体重'] - 0.3
def yoru(t):
    z = 1.0 + 0.05 * seg(t, 0, T_SUNA); im = cv2.warpAffine(YORU, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * 0.6 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR)
    a = 0.10 + 0.08 * math.sin(t * 2.3); lay = im.copy(); cv2.ellipse(lay, (int(350 * 1920 / 1672), 350), (150, 120), 0, 0, 360, (200, 240, 255), -1, cv2.LINE_AA); return cv2.addWeighted(im, 1 - a, lay, a, 0)   # 月の光の道がゆれる
_r = np.random.RandomState(2); TAMAGO = [(960 + _r.normal(0, 150), 760 + abs(_r.normal(0, 70)), _r.uniform(7, 11)) for _ in range(140)]
def suna(t):
    im = np.zeros((H, W, 3), np.uint8); im[:] = (70, 30, 24); im[430:] = (150, 172, 200); im[470:] = (128, 152, 184)                # 夜空／砂の断面
    cv2.ellipse(im, (960, 800), (330, 200), 0, 0, 360, (112, 134, 166), -1, cv2.LINE_AA)                                              # 掘ったくぼみ
    cv2.ellipse(im, (960, 432), (250, 120), 0, 180, 360, (70, 96, 130), -1, cv2.LINE_AA); cv2.line(im, (1200, 420), (1420, 400), (70, 96, 130), 12, cv2.LINE_AA)   # 上にいるメス（甲羅と尾）
    n = int(len(TAMAGO) * smooth(seg(t, M['緑色'] - 0.2, M['4千個'] + 0.6)))
    for x, y, r in TAMAGO[:n]: cv2.circle(im, (int(x), int(y)), int(r), (110, 190, 120), -1, cv2.LINE_AA); cv2.circle(im, (int(x - r * 0.3), int(y - r * 0.3)), int(r * 0.35), (170, 226, 176), -1, cv2.LINE_AA)
    return im
def asa(t):
    im = HAMA.copy(); f = smooth(seg(t, T_FUTO, M['人なら'] - 0.2)); mure(im, t, futo=f)
    if t > T_FUTO - 0.4:                                              # 手前の1羽：やせた姿 → 丸い姿へ
        sp, an = (YASE, FT[0]) if f < 0.33 else ((TATSU, FT[1]) if f < 0.72 else (FUTO, FT[3])); put(im, sp, 1560, 1000, 1.05, anchor=an, sx=1 + 0.1 * ((f * 3) % 1) * (f < 0.95), sy=1 + 0.015 * math.sin(t * 5))
    a = smooth(seg(t, M['人なら'], M['人なら'] + 0.4)) * (1 - seg(t, M['地球を'] - 0.4, M['地球を']))
    if a > 0:                                                         # 人なら：棒が2倍にのびる
        g = smooth(seg(t, M['人なら'] + 0.4, M['120キロ'] + 0.3)); lay = im.copy(); cv2.rectangle(lay, (300, 150), (300 + int(450 * (1 + g)), 210), (140, 214, 250), -1, cv2.LINE_AA); cv2.rectangle(lay, (300, 150), (750, 210), (150, 170, 200), -1, cv2.LINE_AA); im = cv2.addWeighted(im, 1 - a, lay, a, 0)
    return im
def frame(t):
    if t < T_SUNA + 0.4: return toke(yoru(t), suna(t), smooth(seg(t, T_SUNA, T_SUNA + 0.4)))
    return toke(suna(t), asa(t), smooth(seg(t, T_ASA, T_ASA + 0.4)))
if __name__ == '__main__': run(frame, T_END, 'sj21')
