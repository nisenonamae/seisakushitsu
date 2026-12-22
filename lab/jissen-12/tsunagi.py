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
