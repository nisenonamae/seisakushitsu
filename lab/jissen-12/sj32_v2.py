# sj32「マナヅル」（4-20。結び）
# アムール川の湿地…灰色の大きなツル → 湿地（オーストラリアの湿地の絵の色ちがい）を歩くマナヅル／秋、ツルは南へ → 飛び立つ → 地図：アムール → 朝鮮半島のまん中（波紋）→ 海 → 出水
# 鹿児島県の出水に…1万羽をこえるツル → 冬の田んぼを埋めるツルの群れ／およそ100年前…鉄道は → 田んぼの奥を列車が走る（絵の中の列車が右へ動く）
# 要確認：湿地・休み場所の絵は使い回し。道すじはおおよそ
from dougu import *
M, T_END = narr('sj32')
TS = Tori('sj32_tsuru.png'); IZ = bg('sj32_izumi.png'); _w = bg('sj14_shicchi.png'); SHI = np.clip(_w.astype(np.float32) * (0.9, 0.92, 1.04) + (0, 6, 14), 0, 255).astype(np.uint8)
C = Chizu(105.0, 150.0, 24.0, 58.0, 56.0); R = C.michi([(128, 50), (127.5, 44), (127.2, 38.2), (128.5, 35), (130.3, 32.1)]); G_DMZ = 0.6
T_MAP, T_IZ = M['秋、'] + 0.9, M['鹿児島'] - 0.3
import tsuru as TU
from ryo_b import fuchi
TS.sp = [fuchi(s) for s in TS.sp]                                      # 緑のふちを消す
AR = TU.TsuruAruki(TS.sp[0]); SA, T_TOMARE, T_TATSU, V = 0.8, M['マナヅルです'] + 0.35, M['秋、'] + 0.2, 92.0      # 歩く速さ：背の高さ約1.25m＝約280px とすると、1秒に約40cm
def susumi(t): u = min(t, T_TOMARE); b = 0.7; v = max(u - (T_TOMARE - b), 0); return V * (u - v * v / (2 * b))          # 止まる前にゆるめる
def shicchi(t):
    im = SHI.copy(); d = susumi(t); x = 1330 - d
    if t < T_TATSU: AR.draw(im, x, 800, SA, d, tatsu=smooth(seg(t, T_TOMARE - 0.35, T_TOMARE)), atama=7 * math.sin(3 * (t - T_TOMARE)) * smooth(seg(t, T_TOMARE, T_TOMARE + 0.4)))
    else: TS.tatsu_tobu(im, t, T_TATSU, (x, 800), SA, v=0.7)
    return im
def chizu(t):
    g = G_DMZ * smooth(seg(t, T_MAP + 0.3, M['朝鮮半島'] + 1.0)) + (1 - G_DMZ) * smooth(seg(t, M['そこで'] + 0.5, T_IZ)); cx, cy = ou(R, g); im, P = C.view(cx, cy, 1.0)
    sen(im, P, R, g, hamon_u=seg(t, M['朝鮮半島'] + 1.0, M['そこで']) if M['朝鮮半島'] + 1.0 < t < M['そこで'] + 0.5 else None); return im
_r = np.random.RandomState(4); MURE = sorted([(_r.uniform(60, 1860), y, _r.uniform(0, 6), _r.choice([1, -1])) for y in np.linspace(600, 1040, 34)], key=lambda b: b[1])
def izumi(t):
    im = IZ.copy(); n = int(len(MURE) * smooth(seg(t, T_IZ + 0.2, M['1万羽'] + 0.8)))
    for i, (x, y, ph, mk) in enumerate(MURE):
        if (i * 7) % len(MURE) >= n: continue
        sc = 0.16 + 0.5 * ((y - 600) / 440.0) ** 1.4; c = (t * 0.4 + ph) % 3; TS.tatsu(im, x, y, sc, 3 if c > 2 else (1 + int(t * 3 + ph) % 2 if c > 1.5 else 0), mk)
    return im
def frame(t):
    if t < T_MAP + 0.35: return toke(shicchi(t), chizu(t), smooth(seg(t, T_MAP, T_MAP + 0.35)))
    return toke(chizu(t), izumi(t), smooth(seg(t, T_IZ, T_IZ + 0.4)))
if __name__ == '__main__': run(frame, T_END, 'sj32')
