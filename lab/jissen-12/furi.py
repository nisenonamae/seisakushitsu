# カメラが空を見上げてから、下を向く（ログ F・12月25日。作り手のメモ「4-6（1秒）バグってる」「4-8（2秒）被ってるし動きも変」）
#   tsunagi.miage と同じ見え方（前の場面が下へ出ていく → 空だけ → 次の場面が下から見えてくる）で、次の2つを起こさない：
#     ① 絵の上の端に物（鳥・木・雲）がかかっていると、端の1行がのびて棒や四角になる ② 空だけになる所で、2枚が透けて重なる
#   作り：縦に続いた1枚（上から：次の場面の空の色・つなぎの空・前の場面）の中をカメラが上へ動いて止まり、そこから次の場面が下から上がってくる。絵はのばさない・透かさない
#   主役（カメラが追っている鳥）は、この絵の上に別に描く（場面と一緒に流さない）
import numpy as np, cv2
def _sm(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def _sora(im):                                                    # いちばん上の3行の、まん中の色（半分より多くが空なら、空の色になる）
    return np.median(im[0:3].reshape(-1, 3), axis=0).astype(np.float32)[None, None, :]
def miage(mae, tsugi, k, sukima=420, ue=90):
    """mae＝出ていく場面、tsugi＝入ってくる場面（どちらも上のほうが空）。k 0→1"""
    H, W = mae.shape[:2]; k = min(max(k, 0.0), 1.0)
    if k <= 0: return mae
    if k >= 1: return tsugi
    fill = np.repeat(_sora(tsugi), W, axis=1)                                                                              # 次の場面のいちばん上の空の色（1色。上の端に木や雲がかかっていても、空の色だけを取る）
    if k >= 0.52:
        n = int(round(H * (1 - _sm((k - 0.52) / 0.48))))
        if n <= 0: return tsugi
        g = np.linspace(0, 1, ue, dtype=np.float32)[:, None, None]; wb = min(n / 240.0, 1.0); b = tsugi.astype(np.float32); b[:ue] = b[:ue] * (1 - wb * (1 - g)) + fill * (wb * (1 - g))
        out = np.repeat(fill, H, axis=0); out[n:] = b[:H - n]; return out.astype(np.uint8)
    a = mae.astype(np.float32); top = np.repeat(_sora(mae), W, axis=1); g = np.linspace(0, 1, ue, dtype=np.float32)[:, None, None]; g = 1 - (1 - g) * min(k / 0.12, 1.0); a[:ue] = top * (1 - g) + a[:ue] * g   # 上の端にかかった物は、動きだしてから、すっと空の色へ
    gg = np.linspace(0, 1, sukima, dtype=np.float32)[:, None, None]; gg = gg * gg * (3 - 2 * gg); mid = fill * (1 - gg) + top * gg
    y = int(round((H + sukima) * (1 - _sm(k / 0.52)))); return np.vstack([np.repeat(fill, H, axis=0), mid, a]).astype(np.uint8)[y:y + H]
