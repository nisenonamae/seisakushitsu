# VOICEVOX（チャンネルの声・青山龍星）で語りを作り、言葉が始まる時刻を出す
# 作り手（2026-12-16）「voicevox に戻し、その代わり音声の速度を早すぎないバージョンも用意。ぜんぶ終わった後にどっちがいいか最終判断」
#   速さ：'kimari'＝チャンネルの決まり（vr-global の 1.375・1秒に約8字）／'yukkuri'＝1.2（1秒に約7字）
# 作り方は tools/voice_render.py と同じ（voice.json の型・決まり・辞書）。時刻は AudioQuery のモーラの長さから正確に出す
# 使い方：python3 narr_vv.py <名前> <速さ kimari|yukkuri> "<文>" "<言葉1>,<言葉2>,..."
#   → /tmp/narr_vv/<名前>_<速さ>.wav（頭に 0.05 秒の無音）と .json（{'all': {'marks', 'dur', 'sr', 'pad'}}）
import sys, os, json, copy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools'))
import numpy as np, voice_render as VR

VOICE = '/home/claude/notion-daily/roadmap/apps/seisakushitsu/voice.json'
SPEEDS = {"kimari": 1.375, "yukkuri": None, "chuu": 1.25}   # 2026-12-16：決まりが 1.2 になった（yukkuri＝今の決まり）。kimari は前の 1.375
PAD = 0.05

def mora_starts(q):
    """各モーラの話し始めの時刻（文の頭から・速さ込み）と、文字の並び（かな）"""
    sp = q.get('speedScale', 1); t = q.get('prePhonemeLength', 0.1); st = []; kana = ''
    for ap in q['accent_phrases']:
        for m in ap['moras']:
            st.append((len(kana), t / sp)); kana += m['text']
            t += (m.get('consonant_length') or 0) + m['vowel_length']
        if ap.get('pause_mora'): t += ap['pause_mora']['vowel_length']
    return st, kana, t / sp

def make(name, speed, text, words):
    V = VR.load_voice(VOICE); VR.sync_dict(V); kata = VR.pick_kata(V); rules = copy.deepcopy(V.get('vrules', []))
    if SPEEDS[speed]:
        for r in rules:
            if r.get('id') == 'vr-global': r['p']['speedScale'] = SPEEDS[speed]
    qs = VR.queries_for(text, kata, rules)
    # 聞きまちがいの直し（作り手・12月22日「しよう が しょう に聞こえる」）：NV_HAKKIRI="シヨ" のように渡すと、その並びの1つめの母音を無声にせず、少し長くする
    for pair in filter(None, os.environ.get('NV_HAKKIRI', '').split(',')):
        for _, q in qs:
            ms = [m for ap in q['accent_phrases'] for m in ap['moras']]
            for m0, m1 in zip(ms, ms[1:]):
                if m0['text'] == pair[0] and m1['text'] == pair[1]: m0['vowel'] = m0['vowel'].lower(); m0['vowel_length'] = max(m0['vowel_length'] * 1.5, 0.085)
    # アクセント・区切りの直し（作り手・12月22日「アフリカのア」「今までの」「パプアニューギニア」「わわどり？」）：NV_KANA="前=>後;前=>後"。文のかな（アクセント記号つき）を書きかえて、エンジンに読み直させる
    for sub in filter(None, os.environ.get('NV_KANA', '').split(';')):
        old, new = sub.split('=>'); hit = False
        for _, q in qs:
            k = q.get('kana') or ''
            if old in k:
                q['kana'] = k.replace(old, new); q['accent_phrases'] = VR.eng('/accent_phrases', {'text': q['kana'], 'speaker': q.get('_speaker', 13), 'is_kana': 'true'}, {}); hit = True
        print('NV_KANA', old, '→', new, '当たり' if hit else '★見つからない')
    parts = []; marks = {}; off = 0.0; first_pre = None
    for s, q in qs:
        y = VR.synth_sent(q, kata); st, kana, _ = mora_starts(q)
        if first_pre is None: first_pre = q.get('prePhonemeLength', 0.1) / q.get('speedScale', 1)
        for w in words:
            if w in marks or w not in s: continue
            pre = s[:s.index(w)]
            if not pre: marks[w] = off + st[0][1]; continue
            # 言葉の前までの部分を読ませて、何モーラ目から始まるかを数える
            qp = VR.eng('/audio_query', {'text': pre, 'speaker': kata['speaker']}, {})
            n = sum(len(m['text']) for ap in qp['accent_phrases'] for m in ap['moras'])
            idx = [i for i, (pos, _) in enumerate(st) if pos >= n]
            marks[w] = off + (st[idx[0]][1] if idx else st[-1][1])
        parts.append(y); off += len(y) / VR.SR
    y = VR.finish(np.concatenate(parts), kata)
    # 頭の無音（prePhoneme）を切って、そろえた 0.05 秒にする（sj01 の作りに合わせる）
    cut = int(first_pre * VR.SR); y = y[cut:]; marks = {w: round(t - first_pre, 3) for w, t in marks.items()}
    e = np.abs(y); idx = np.where(e > 0.01)[0]; dur = idx[-1] / VR.SR if len(idx) else len(y) / VR.SR
    y = np.concatenate([np.zeros(int(PAD * VR.SR)), y])
    os.makedirs('/tmp/narr_vv', exist_ok=True); base = f'/tmp/narr_vv/{name}_{speed}'
    VR.write_wav(base + '.wav', y)
    json.dump({'all': {'marks': marks, 'dur': dur, 'sr': VR.SR, 'pad': PAD, 'speed': speed, 'text': text}}, open(base + '.json', 'w'), ensure_ascii=False)
    print(base, 'dur %.2f' % dur, '%.1f 字/秒' % (len(text.replace('、', '').replace('。', '').replace('「', '').replace('」', '')) / dur), marks)

if __name__ == '__main__':
    make(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(','))
