# 場面のつなぎ（作り手・2026-12-22 夜「毎回画面の切り替え急だけどさ、その前の場面からつなげてほしいのよ。前にそれ言ったはずなんだけど」）
#   決まり：場面を替えるときは、いきなり切り替えない・ただ重ねて溶かさない。前の場面の中の動き（鳥が飛ぶ・降りる・歩く）をカメラが追って、その先に次の場面が見えてくる形にする。
#   tate：カメラが上へ（鳥を追って空へ）／下へ（降りる鳥を追って地面へ）。yoko：カメラが横へ流れる（2枚の絵のつぎ目は幅 haba でなじませる）
import numpy as np, cv2
def tate(a, b, k, ue=True, haba=240):
    """ue＝カメラが上へ：前の絵 a が下へ出ていき、その上に次の絵 b の同じ高さの所が見えてくる（b は動かさない）。ue=False＝カメラが下へ：a が上へ出ていき、下から b。
       2枚を縦に積んで流すと「空の上に海」のような並びになるので（12月22日）、b は置いたまま、a のふちを haba px かけてなじませる"""
    H = a.shape[0]; k = min(max(k, 0.0), 1.0); d = int(round((H + haba) * k))
    if d <= 0: return a
    if d >= H + haba: return b
    out = b.copy(); ys = np.arange(H, dtype=np.float32)
    if ue: sh = np.zeros_like(a); n = max(H - d, 0); sh[H - n:] = a[:n] if n else sh[H - n:]; w = np.clip((ys - (d - haba)) / haba, 0, 1) if True else None; w = np.where(ys < H - n, np.clip((ys - (d - haba)) / haba, 0, 1) * 0, w)   # a は d だけ下へ
    else: sh = np.zeros_like(a); n = max(H - d, 0); sh[:n] = a[d:d + n] if n else sh[:n]; w = np.clip(((H - d + haba) - ys) / haba, 0, 1); w = np.where(ys >= n, 0, w)
    if ue:
        # a の上のふち（画面では d の高さ）から下へ haba かけて a が濃くなる。ただし a の絵そのものは d から下にしかないので、ふちは a の中に取る
        w = np.clip((ys - d) / haba, 0, 1) if d < H else np.zeros(H, np.float32); sh = np.zeros_like(a); n = H - min(d, H)
        if n > 0: sh[H - n:] = a[:n]
    else:
        e = H - d; w = np.clip((e - ys) / haba, 0, 1) if e > 0 else np.zeros(H, np.float32); sh = np.zeros_like(a); n = max(e, 0)
        if n > 0: sh[:n] = a[H - n:] if False else a[d:d + n] if d + n <= H else a[H - n:]
    w = (w * w * (3 - 2 * w))[:, None, None]
    return (out * (1 - w) + sh * w).astype(np.uint8)
def yoko(a, b, k, hidari=True, haba=520):
    """hidari＝カメラが左へ（a が右へ出て、b が左から入る）。つぎ目は haba px かけて a と b がなじむ"""
    H, W = a.shape[:2]; k = min(max(k, 0.0), 1.0)
    if k <= 0: return a
    if k >= 1: return b
    if not hidari: return yoko(a[:, ::-1], b[:, ::-1], k, True, haba)[:, ::-1]
    pw = 2 * W - haba; pano = np.empty((H, pw, 3), np.uint8); pano[:, :W - haba] = b[:, :W - haba]; pano[:, W:] = a[:, haba:]
    r = np.linspace(0, 1, haba, dtype=np.float32)[None, :, None]; r = r * r * (3 - 2 * r)
    pano[:, W - haba:W] = (b[:, W - haba:] * (1 - r) + a[:, :haba] * r).astype(np.uint8)
    x0 = int(round((W - haba) * (1 - k))); return pano[:, x0:x0 + W]

# ---- 12月22日（夜・その3）：作り手「場面転換はこういう安っぽいきりかえじゃない。つながる余地がある場面は、カメラの移動は自然じゃなきゃいけない。横とかからでてくるのは手抜き感がすごいし、受け入れるのにエネルギーが要る」----
#   制作室に前からあった決まり（docs/refs/tehon.md の 切2、docs/notes/videos.md のカバの序 5〜7版、指摘帳 M8、tools/vis/README.md「カメラ」）を読み直した。守ること：
#   1. 場面が切り替わる感じにしない。**主役の動きにカメラがついていく**（主役は画面の同じ所に置いたまま）
#   2. つながる場所は **1枚の続いた景色** にして、その中をカメラが動く（別々の2枚を横や縦から押し出さない・透かして重ねない＝幽霊に見える）
#   3. 地面から空へ・空から地面へは、本物のカメラと同じ見え方にする：上がるとき、手前の地面と草は下へ速く出ていき、遠くの景色と空はほとんど動かない。降りるときはその逆（tsuri）
#   4. 速さは一定にしない（ゆっくり始めて加速／着く前にゆるめる）。板や札は横からすべらせず、その場でふくらんで出す（pon）
#   上の tate・yoko は「押し出し」なので、空だけの絵どうし（つぎ目に物がない）のとき以外は使わない
def tsuri(a, b, k, ya, oku=0.22):
    """カメラが上がる：a＝地面の場面（ya 行より下が手前）、b＝上がった先の場面。k 0→1。降りるときは tsuri(着く場面, 飛んでいる場面, 1 - k, ya)"""
    H, W = a.shape[:2]; k = min(max(k, 0.0), 1.0)
    if k <= 0: return a
    if k >= 1: return b
    acc = k ** 1.8; e = k * k * (3 - 2 * k); d = int((H - ya + 120) * acc); ds = int(d * oku); out = b.astype(np.float32); af = a.astype(np.float32)
    n = min(ya + 60, H - ds)                                             # 奥（空・遠くの山や木）：少しだけ下がりながら、次の場面の空に替わる
    if n > 0:
        w = np.full(n, 1 - e, np.float32); w[max(n - 60, 0):] *= np.linspace(1, 0, min(60, n), dtype=np.float32); w = w[:, None, None]
        out[ds:ds + n] = out[ds:ds + n] * (1 - w) + af[:n] * w
    # 手前（地面・草）：カメラが上がるほど、地面は縦にのびて見え、近い物ほど速く下へ出ていく（すき間を作らない）。のびきる頃に、次の場面の地面へ替わる
    sc = 1 + 3.2 * acc; hh = int((H - ya) * sc); top = ya + ds; n = min(hh, H - top)
    if n > 0:
        st = cv2.resize(af[ya:], (W, hh), interpolation=cv2.INTER_LINEAR)[:n]; al = 1 - min(max((k - 0.4) / 0.55, 0.0), 1.0) ** 2
        w = np.full(n, al, np.float32); w[:min(40, n)] *= np.linspace(0, 1, min(40, n)); w = w[:, None, None]
        out[top:top + n] = out[top:top + n] * (1 - w) + st * w
    return out.astype(np.uint8)
def pon(im, lay, rect, a):
    """板（lay の rect の所）を、まん中からふくらませて出す。a 0→1（少し行きすぎて戻る）。横からすべらせない"""
    if a <= 0.02: return im
    x0, y0, x1, y1 = rect; s = a * (1 + 0.1 * np.sin(np.pi * a)) if a < 1 else 1.0; cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    if s >= 0.999: out = im.copy(); out[y0:y1, x0:x1] = lay[y0:y1, x0:x1]; return out
    M = np.float32([[s, 0, cx * (1 - s)], [0, s, cy * (1 - s)]]); m = np.zeros(im.shape[:2], np.uint8); m[y0:y1, x0:x1] = 255
    wl = cv2.warpAffine(lay, M, (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR); wm = cv2.warpAffine(m, M, (im.shape[1], im.shape[0]), flags=cv2.INTER_LINEAR)[..., None].astype(np.float32) / 255
    return (im * (1 - wm) + wl * wm).astype(np.uint8)

def miage(a, b, k, ya, yb=720):
    """カメラが上を向く → 空だけ → 下を向く（作り手・2026-12-25「画面が上下に引き伸ばされるのをやめて」「全部同じ形で作り直して」。tsuri の代わり）。
    a＝地面の場面（ya 行が地平線）、b＝上がった先の場面（yb 行が水平線）。k 0→1。降りるときは miage(着く場面, 飛んでいる場面, 1 - k, ya)。絵は引きのばさない・2枚を透かして重ねない（重なるのは空だけの一瞬）"""
    H, W = a.shape[:2]; k = min(max(k, 0.0), 1.0)
    if k <= 0: return a
    if k >= 1: return b
    def sm(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
    d1 = int((H - ya + 70) * min(k / 0.5, 1.0) ** 1.6); w = sm((k - 0.47) / 0.13)
    if w < 1:
        sky = np.median(a[0:8].reshape(-1, 3), axis=0).astype(np.float32)[None, None, :]; o1 = np.empty_like(a); n = min(d1, H); o1[:n] = np.clip(sky, 0, 255).astype(np.uint8)
        if 0 < n < H: g_ = min(n, 90); o1[n - g_:n] = (a[0:1].astype(np.float32) * np.linspace(0, 1, g_, dtype=np.float32)[:, None, None] + sky * np.linspace(1, 0, g_, dtype=np.float32)[:, None, None]).astype(np.uint8)   # つぎ目をなじませる
        if n < H: o1[n:] = a[:H - n]
        if w <= 0: return o1
    d2 = int((H - yb + 90) * (1 - sm((k - 0.55) / 0.45) ** 0.8)); o2 = cv2.warpAffine(b, np.float32([[1, 0, 0], [0, 1, d2]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return o2 if w >= 1 else cv2.addWeighted(o1, 1 - w, o2, w, 0)
