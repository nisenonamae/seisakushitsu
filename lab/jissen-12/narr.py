# 語りの声（AivisSpeech・阿井田 茂）を作り、「この言葉が始まる時刻」を出す
# AivisSpeech は audio_query に音の長さを返さない（全部 0）ので、
# 「文の頭からその言葉の直前まで」を同じ声で読ませた長さで、言葉の始まる時刻を測る（前置き・後ろの無音を引く）
import json, urllib.request as U, urllib.parse as P, wave, io, numpy as np, sys, os
B = os.environ.get('SS_AIVIS', 'http://127.0.0.1:10101'); SID = 1310138976   # 阿井田 茂・ノーマル
SPEED = float(os.environ.get('SS_VSPEED', '1.2'))                              # 1秒に約8字（制作室の決まり）になる速さ
def synth(text):
    aq = json.load(U.urlopen(U.Request(f'{B}/audio_query?speaker={SID}&text=' + P.quote(text), method='POST')))
    aq['speedScale'] = SPEED; aq['prePhonemeLength'] = 0.0; aq['postPhonemeLength'] = 0.0
    w = U.urlopen(U.Request(f'{B}/synthesis?speaker={SID}', data=json.dumps(aq).encode(), headers={'Content-Type': 'application/json'}, method='POST')).read()
    with wave.open(io.BytesIO(w)) as f: sr = f.getframerate(); x = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
    return x, sr
def trim(x, sr, th=0.01):
    """前後の無音を除く（声の出始め〜出終わり）"""
    e = np.abs(x); idx = np.where(e > th)[0]
    return (idx[0] / sr, idx[-1] / sr) if len(idx) else (0, len(x) / sr)
def marks(sent, words):
    """sent の中の各 word が話され始める時刻（文の声の出始めを 0 とする）"""
    out = {}
    for w in words:
        i = sent.index(w)
        if i == 0: out[w] = 0.0; continue
        x, sr = synth(sent[:i]); a, b = trim(x, sr); out[w] = b - a + 0.03
    return out

# ---- 言葉の始まる時刻を、もっと正しく：文の頭からの部分の声を、文全体の声に重ねて合わせる（DTW） ----
# 部分だけを読ませると、最後の音が文末らしく伸びるので、長さをそのまま使うと遅れる（1回目で「ある朝」が約0.6秒遅れた）
def feats(x, sr, hop=0.01):
    n = int(sr * 0.025); h = int(sr * hop); win = np.hanning(n)
    fr = np.stack([x[i:i + n] * win for i in range(0, len(x) - n, h)])
    sp = np.abs(np.fft.rfft(fr, axis=1)) ** 2
    nb = 40; f = np.linspace(0, sr / 2, sp.shape[1]); mel = lambda v: 2595 * np.log10(1 + v / 700)
    edges = np.linspace(mel(60), mel(min(8000, sr / 2)), nb + 2); hz = 700 * (10 ** (edges / 2595) - 1)
    fb = np.zeros((nb, len(f)))
    for k in range(nb):
        l, c, r = hz[k], hz[k + 1], hz[k + 2]; fb[k] = np.clip(np.minimum((f - l) / (c - l), (r - f) / (r - c)), 0, None)
    m = np.log(sp @ fb.T + 1e-8); m -= m.mean(axis=1, keepdims=True); return m
def dtw_end(P, F):
    """P を F の頭に合わせ、P の終わりが F のどこに来るか（フレーム）"""
    C = np.sqrt(((P[:, None, :] - F[None, :, :]) ** 2).sum(-1)); n, m = C.shape; D = np.full((n, m), np.inf); D[0, 0] = C[0, 0]
    for i in range(n):
        for j in range(m):
            if i == 0 and j == 0: continue
            best = min(D[i - 1, j - 1] if i and j else np.inf, D[i - 1, j] if i else np.inf, D[i, j - 1] if j else np.inf)
            D[i, j] = C[i, j] + best
    return int(np.argmin(D[n - 1] / (n + np.arange(m))))
def marks_dtw(sent, words, full):
    x, sr = full; Ff = feats(x, sr); out = {}
    for w in words:
        i = sent.index(w)
        if i == 0: out[w] = 0.0; continue
        y, _ = synth(sent[:i]); a, b = trim(y, sr); y = y[int(a * sr):int(b * sr)]
        out[w] = dtw_end(feats(y, sr), Ff) * 0.01
    return out

def gaps(x, sr, th=0.008, minlen=0.08):
    h = int(sr * 0.01); e = np.array([np.sqrt((x[i:i + h] ** 2).mean()) for i in range(0, len(x) - h, h)]); q = e < th; out = []; i = 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if (j - i) * 0.01 >= minlen: out.append((i * 0.01, j * 0.01))
            i = j
        else: i += 1
    return out
def snap(marks, x, sr):
    """読点のあとの言葉：DTW は前の言葉の終わり（＝息つぎの前）を返すので、息つぎの無音のあとへ動かす"""
    g = gaps(x, sr); out = {}
    for w, t in marks.items():
        for a, b in g:
            if -0.1 <= a - t <= 0.15 and b < len(x) / sr - 0.05: t = b; break
        out[w] = t
    return out
