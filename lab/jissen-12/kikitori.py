# 聞き取りの点検：語りの声を音声認識（Whisper large-v3）で文字に起こし、台本と比べる
# 機械が聞き違えた所・自信の低い所＝初見の人も聞き取りにくい所の候補
import sys, numpy as np, soundfile as sf, difflib, re
from scipy.signal import resample_poly
_M = None
def model():
    global _M
    if _M is None:
        from faster_whisper import WhisperModel
        _M = WhisperModel('large-v3', device='cpu', compute_type='int8', cpu_threads=2)
    return _M
def load16(path):
    x, sr = sf.read(path, dtype='float32')
    if x.ndim > 1: x = x.mean(1)
    from math import gcd
    g = gcd(sr, 16000); return resample_poly(x, 16000 // g, sr // g).astype(np.float32)
try:
    import fugashi; _T = fugashi.Tagger()
except Exception: _T = None
def norm(s):
    """読み（カタカナ）にそろえて比べる：「ころ」と「頃」、「1羽」と「一羽」の書き方のちがいは数えない"""
    s = re.sub(r'[、。，．,.!?！？\s「」]', '', s).replace('1羽', '一羽').replace('１', '一')
    if _T is None: return s
    return ''.join((w.feature.kana if getattr(w.feature, 'kana', None) not in (None, '*') else w.surface) for w in _T(s))
def check(path, script):
    segs, _ = model().transcribe(load16(path), language='ja', beam_size=5, word_timestamps=True, temperature=0, condition_on_previous_text=False)
    words = [w for s in segs for w in s.words]; heard = ''.join(w.word for w in words)
    a, b = norm(script), norm(heard); sm = difflib.SequenceMatcher(None, a, b)
    cer = 1 - sm.ratio(); diffs = [(op, a[i1:i2], b[j1:j2]) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal']
    low = [(w.word, round(w.start, 2), round(w.probability, 2)) for w in words if w.probability < 0.6]
    return heard, cer, diffs, low
if __name__ == '__main__':
    script = open(sys.argv[2]).read() if len(sys.argv) > 2 else sys.argv[3]
    for p in sys.argv[1].split(','):
        h, cer, d, low = check(p, script)
        print('==', p, '\n 聞こえた：', h, '\n 文字のちがい %.1f%%' % (cer * 100), d, '\n 自信の低い所：', low)
