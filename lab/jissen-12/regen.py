# 語りの作り直し：前の文と印を json から読み、文の書きかえ（--rep 前=>後）と NV_KANA・NV_HAKKIRI を付けて narr_vv を呼ぶ。使い方：python3 regen.py sj09 [--rep A=>B] [--text 全文] [--marks a,b,c]
import json, sys, subprocess, shutil, os
n = sys.argv[1]; a = sys.argv[2:]; d = json.load(open('/tmp/narr_vv/%s_yukkuri.json' % n))['all']; text = d['text']; marks = ','.join(d['marks'])
i = 0
while i < len(a):
    if a[i] == '--rep': o, w = a[i + 1].split('=>'); assert o in text, o; text = text.replace(o, w)
    if a[i] == '--text': text = a[i + 1]
    if a[i] == '--marks': marks = a[i + 1]
    i += 2
os.makedirs('/tmp/narr_vv/bak1222b', exist_ok=True)
for e in ('wav', 'json'):
    if not os.path.exists('/tmp/narr_vv/bak1222b/%s_yukkuri.%s' % (n, e)): shutil.copy('/tmp/narr_vv/%s_yukkuri.%s' % (n, e), '/tmp/narr_vv/bak1222b/')
r = subprocess.run(['python3', 'narr_vv.py', n, 'chuu', text, marks], capture_output=True, text=True); print(r.stdout[-700:], r.stderr[-300:])
for e in ('wav', 'json'): shutil.copy('/tmp/narr_vv/%s_chuu.%s' % (n, e), '/tmp/narr_vv/%s_yukkuri.%s' % (n, e))
d2 = json.load(open('/tmp/narr_vv/%s_yukkuri.json' % n))['all']; print(n, 'dur', d['dur'], '→', d2['dur'], '印の数', len(d['marks']), '→', len(d2['marks']))
