# 語りを「一続きで」読ませ、声を仕上げる（5版）
# 4版で不自然だったかもしれない所：①2つの文を別々に読ませて、あいだを機械的に 0.37 秒あけていた
# ②前後の無音を 0 にして切っていた（息を吸う前の間がない）③速さ 1.2 ④録ったままの声（こもり・きつさ・部屋の響きなし）
import json, urllib.request as U, urllib.parse as P, wave, io, numpy as np, os
from scipy.signal import lfilter, fftconvolve
B = os.environ.get('SS_AIVIS', 'http://127.0.0.1:10101')
TEXT = '秋が深まるころ、ツバメはいなくなります。昨日まで軒先を出たり入ったりしていたのに、ある朝見上げると巣は空っぽで、次の春まで1羽も姿を見せません。'
def synth(text, sid, speed=1.0, inton=1.0, tempo=1.0, pause=1.0, pre=0.05, post=0.1):
    aq = json.load(U.urlopen(U.Request(f'{B}/audio_query?speaker={sid}&text=' + P.quote(text), method='POST')))
    aq.update(speedScale=speed, intonationScale=inton, tempoDynamicsScale=tempo, pauseLengthScale=pause, prePhonemeLength=pre, postPhonemeLength=post)
    w = U.urlopen(U.Request(f'{B}/synthesis?speaker={sid}', data=json.dumps(aq).encode(), headers={'Content-Type': 'application/json'}, method='POST')).read()
    with wave.open(io.BytesIO(w)) as f: sr = f.getframerate(); x = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
    return x, sr
# ---- 声の仕上げ（ラジオやナレーションの録音でふつうにやること） ----
def biquad(kind, f0, sr, q=0.707, gain=0):
    A = 10 ** (gain / 40); w = 2 * np.pi * f0 / sr; c, s = np.cos(w), np.sin(w); al = s / (2 * q)
    if kind == 'hp': b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]; a = [1 + al, -2 * c, 1 - al]
    elif kind == 'peak': b = [1 + al * A, -2 * c, 1 - al * A]; a = [1 + al / A, -2 * c, 1 - al / A]
    elif kind == 'lowshelf':
        sq = 2 * np.sqrt(A) * al; b = [A * ((A + 1) - (A - 1) * c + sq), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - sq)]
        a = [(A + 1) + (A - 1) * c + sq, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - sq]
    elif kind == 'highshelf':
        sq = 2 * np.sqrt(A) * al; b = [A * ((A + 1) + (A - 1) * c + sq), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - sq)]
        a = [(A + 1) - (A - 1) * c + sq, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - sq]
    return np.array(b) / a[0], np.array(a) / a[0]
def eq(x, sr, kind, f0, q=0.707, gain=0): b, a = biquad(kind, f0, sr, q, gain); return lfilter(b, a, x)
def env(x, sr, att=0.005, rel=0.08):
    e = np.abs(x); out = np.empty_like(e); v = 0; ka, kr = np.exp(-1 / (att * sr)), np.exp(-1 / (rel * sr))
    for i, s in enumerate(e): v = ka * v + (1 - ka) * s if s > v else kr * v + (1 - kr) * s; out[i] = v
    return out
def comp(x, sr, th=-20, ratio=2.5):
    e = env(x, sr); db = 20 * np.log10(e + 1e-9); g = np.where(db > th, (th + (db - th) / ratio) - db, 0); return x * 10 ** (g / 20)
def deess(x, sr, th=-30):
    hi = eq(x, sr, 'hp', 5500, 0.7); e = env(hi, sr, 0.002, 0.04); db = 20 * np.log10(e + 1e-9)
    g = np.clip(-(db - th) * 0.5, -6, 0); return x - hi + hi * 10 ** (g / 20)
def room(x, sr, wet=0.06, rt=0.25):
    rng = np.random.RandomState(7); n = int(sr * rt * 1.5); t = np.arange(n) / sr
    ir = rng.randn(n) * np.exp(-6.9 * t / rt); ir[:int(0.012 * sr)] = 0; ir = eq(ir, sr, 'highshelf', 4000, gain=-6); ir /= np.sqrt((ir ** 2).sum())
    return x + wet * fftconvolve(x, ir)[:len(x)]
def finish(x, sr):
    x = eq(x, sr, 'hp', 75)                       # 低いゴロゴロを切る
    x = eq(x, sr, 'peak', 250, 1.0, -1.5)         # こもりを少し減らす
    x = eq(x, sr, 'lowshelf', 140, gain=1.5)      # 胸の厚み
    x = eq(x, sr, 'peak', 3200, 1.0, 1.5)         # 言葉の通り
    x = deess(x, sr)                              # サ行の刺さりを抑える
    x = comp(x, sr)                               # 大きさのむらをならす
    x = room(x, sr)                               # ごく小さい部屋の響き（耳元の「合成っぽさ」を消す）
    return (x / np.abs(x).max() * 0.89).astype(np.float32)
