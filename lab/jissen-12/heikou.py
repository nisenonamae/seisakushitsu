# 並行づくり（作り手・12月23日「複数のログで制作を同時に」）。ログ（チャット）ごとに担当の場面を作り、場面の動画と声を notion-daily 経由で持ち寄る。
#   どのログでも通しを組み立てて確かめる画面へ届けられる（自分の担当は手元の動画、ほかは持ち寄りの小さい版 960×540）。
# 使い方（くわしくは 引き継ぎ_並行.md）：
#   python3 heikou.py junbi B        … 新しいログの最初に1回。自分の名前を決め、声のファイルを手元に戻す
#   python3 heikou.py yomu           … 作り手のメモを読む（どのログの担当かを頭に付ける）
#   python3 heikou.py ima "4-14 の絵を頼んでいる" sj26  … 確かめる画面の「分担」に今の様子を出す（段が変わるたびに。短く）
#   python3 heikou.py dasu [場面…]   … 自分の担当の場面（動画＋声）を持ち寄りに出す
#   python3 heikou.py todokeru       … dasu → 通しを組み立て → 確かめる画面へ（途中でほかのログが出したら組み直す）
#   python3 heikou.py tantou C sj20 sj21 …  … 担当を付け替える
#   python3 heikou.py kagi toru|kaesu|miru  … iMac の ChatGPT を使う順番の札（同時に動かすと混線する）
import sys, os, json, subprocess, time, glob
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
NDR = '/home/claude/notion-daily'; ND = NDR + '/roadmap/apps/seisakushitsu/videos/pine6tf8zd9yt/'
BD, ND_N, HD, NV = ND + 'bamen/', ND + 'narr/', ND + 'heikou/', '/tmp/narr_vv/'
TAN, NAME = HERE + 'tantou.json', os.path.expanduser('~/.seisaku_log')
def watashi(): return open(NAME).read().strip() if os.path.exists(NAME) else 'A'
def git(d, *a, check=False): return subprocess.run(['git', '-C', d] + list(a), check=check, capture_output=True, text=True)
def pull(d): git(d, 'pull', '-q', '--rebase', '--autostash')
def push(d, paths, msg):
    for k in range(8):
        git(d, 'add', *paths); git(d, 'commit', '-qm', msg)
        if git(d, 'pull', '-q', '--rebase', '--autostash', '-X', 'theirs').returncode: git(d, 'rebase', '--abort'); time.sleep(4); continue   # ほかのログと同じファイルがぶつかったら、自分が今書いた方を採る（12月24日：通しの表に衝突の印が入って確かめる画面が壊れた）
        if git(d, 'push', '-q').returncode == 0: return True
        time.sleep(5)
    print('要確認：push できませんでした', d); return False
def stem(v):
    b = os.path.basename(v); return 'sj01' if b.startswith('sj01') else b[:-6] if b.endswith('_v.mp4') else b[:-4]
TANF = ND + 'kakunin/tantou.json'            # 担当表の本物（確かめる画面からも変えられる）。無ければリポジトリの tantou.json
def tan(): return json.load(open(TANF if os.path.exists(TANF) else TAN))
def nushi(st): return tan()['bamen'].get(st, 'A')
def bangou(SEG, KUGIRI):                      # 通しの番号（4-5 など）→ 場面の名前（sj17 など）
    out, n, dan, ban = {}, 0, 0, 0
    for v, w, lead, subs in SEG:
        for s in subs:
            n += 1; dan, ban = (KUGIRI[n], 1) if n in KUGIRI else (dan, ban + 1); out['%d-%d' % (dan, ban)] = stem(v)
    return out
_FU = {}
def furui(st, v):
    """担当が途中で入れかわったとき用：手元の動画が、ほかのログが最後に届けた物より古ければ True（古い手元の物で、新しい持ち寄りを上書きしない）"""
    if st in _FU: return _FU[st]
    m = BD + st + '.moto'; r = False
    if os.path.exists(m) and os.path.exists(v):
        p = open(m).read().split()
        if len(p) >= 3 and p[-1] != watashi():
            c = subprocess.run(['git', '-C', NDR, 'log', '-1', '--format=%ct', '--', m], capture_output=True, text=True).stdout.strip()
            r = bool(c) and os.path.getmtime(v) <= int(c)
    _FU[st] = r; return r
def seg(SEG):                                 # 通しに使うファイル：自分の担当で手元にあれば手元、ほかは持ち寄り
    me, out = watashi(), []
    for v, w, lead, subs in SEG:
        st = stem(v); bv = BD + st + '.mp4'; bw = ND_N + os.path.basename(w)[:-4] + '.flac' if w else None
        if (nushi(st) == me and os.path.exists(v) and not furui(st, v)) or not os.path.exists(bv): out.append((v, w, lead, subs))
        else: out.append((bv, bw if bw and os.path.exists(bw) else w, lead, subs))
    return out
def _narr_out(wavs, jsons):
    os.makedirs(ND_N, exist_ok=True); ch = []
    for w in wavs:
        o = ND_N + os.path.basename(w)[:-4] + '.flac'
        if os.path.exists(w) and (not os.path.exists(o) or os.path.getmtime(o) < os.path.getmtime(w)):
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', w, '-c:a', 'flac', o], check=True); ch.append(o)
    for j in jsons:
        o = ND_N + os.path.basename(j)
        if os.path.exists(j) and (not os.path.exists(o) or open(o).read() != open(j).read()): open(o, 'w').write(open(j).read()); ch.append(o)
    return ch
def dasu(names=None, zenbu=False):
    import tooshi; me = watashi(); pull(NDR); os.makedirs(BD, exist_ok=True); ch, done = [], []
    for v, w, lead, subs in tooshi.SEG:
        st = stem(v)
        if names and st not in names: continue
        if not names and not zenbu and nushi(st) != me: continue
        if nushi(st) != me and not zenbu: print('担当ではありません（出さない）', st, nushi(st)); continue
        if not os.path.exists(v): continue
        if furui(st, v): print('手元の動画が、ほかのログの届けた物より古い（出さない。直すなら描き出し直す）', st); continue
        o = BD + st + '.mp4'; m = BD + st + '.moto'; key = '%d %d' % (os.path.getsize(v), int(os.path.getmtime(v)))   # 元の動画が変わったときだけ作り直す
        if not (os.path.exists(o) and os.path.exists(m) and open(m).read() == key + ' ' + me):
            au = ['-an'] if w else ['-c:a', 'aac', '-b:a', '128k']
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', v, '-vf', 'scale=960:540', '-c:v', 'libx264', '-preset', 'medium', '-crf', '25', '-pix_fmt', 'yuv420p'] + au + [o], check=True)
            open(m, 'w').write(key + ' ' + me); ch += [o, m]; done.append(st)
        if w: ch += _narr_out([w], [w[:-4] + '.json', NV + st + '_yukkuri.json'])
    if zenbu: ch += _narr_out(glob.glob(NV + '*_yukkuri.wav'), glob.glob(NV + '*.json'))
    if ch: push(NDR, ch, '制作室: 並行づくりの持ち寄り %s %s' % (me, ' '.join(done)[:60]))
    if done and not zenbu: ima('場面を出した', todoketa=done)
    print('dasu', me, done or '変わりなし')
def junbi(name):
    open(NAME, 'w').write(name); pull(NDR); pull(HERE); os.makedirs(NV, exist_ok=True); n = 0
    for f in glob.glob(ND_N + '*.json'):
        o = NV + os.path.basename(f)
        if not os.path.exists(o): open(o, 'w').write(open(f).read())
    for f in glob.glob(ND_N + '*.flac'):
        o = NV + os.path.basename(f)[:-5] + '.wav'
        if not os.path.exists(o): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', f, o], check=True); n += 1
    mine = [k for k, v in tan()['bamen'].items() if v == name]; ima('準備中'); print('このログは', name, '／声を戻した数', n, '／担当', ' '.join(mine) or '（まだなし。tantou で付ける）')
def _hash(): pull(NDR); return git(NDR, 'log', '-1', '--format=%H', '--', ND + 'bamen', ND + 'narr').stdout.strip()
def todokeru():
    import miru; dasu()
    for k in range(3):
        h = _hash(); pull(HERE)
        r = subprocess.run([sys.executable, HERE + 'tooshi.py', '/home/claude/out/jo_tooshi'], env=dict(os.environ, TS_SHOU='1'), cwd=HERE)
        if r.returncode: print('要確認：通しが作れませんでした'); return
        e = subprocess.run(['ffmpeg', '-v', 'error', '-i', '/home/claude/out/jo_tooshi_bangou.mp4', '-f', 'null', '-'], capture_output=True, text=True).stderr.strip()
        if e: print('要確認：通しが壊れています'); return
        if _hash() == h: miru.okuru(); ima('通しを届けた'); return
        print('組み立て中にほかのログが場面を出したので、組み直します')
    miru.okuru()
def yomu():
    import tooshi; pull(NDR); pull(HERE); p = ND + 'kakunin/memo.json'; me = watashi()
    if not os.path.exists(p): print('メモはまだありません'); return
    d = json.load(open(p)); v = json.load(open(ND + 'kakunin/tooshi.json'))['ver']; b = bangou(tooshi.SEG, tooshi.KUGIRI)
    print('このログ', me, '／メモの版', d['ver'], '／今の通し', v, '／', d['updatedAt'])
    sp = ND + 'kakunin/shiagari.json'; sh = json.load(open(sp)).get('bamen', {}) if os.path.exists(sp) else {}; inv_ = {v_: k_ for k_, v_ in b.items()}
    for lv, na in ((3, '完璧'), (2, '今のところ完成'), (1, 'ほぼ完成')):
        ls = [inv_.get(st_, st_) for st_, x in sh.items() if x == lv]
        if ls: print('仕上がり「%s」：' % na, '・'.join(sorted(ls)), '（頼まれた所のほかは、さわらない）' if lv >= 2 else '')
    for n in d['notes']:
        st = b.get(n['tag'].split('（')[0], '?'); o = nushi(st) if st != '?' else '?'; print('★' if o == me else '　', '[%s %s]' % (o, st), n['tag'], n['m'])
        for f in n.get('files', []): print('      📎 参考（%s）：%s' % (f.get('kind'), ND + 'kakunin/' + f['p']))      # 画像は Read で見る。動画は ffmpeg でコマを抜いて見る
    print('★＝このログの担当。ほかのログの分は直さない（そのログで作り手が「見たよ」と言う）')
    # 読んだ印：確かめる画面は、新しい通しが届いて版が変わるとき、担当のログがまだ読んでいないメモだけを次の版へ持ちこす（書いたメモが消えないように・2026-12-25）
    yf = ND + 'kakunin/yonda_%s.json' % me; old = json.load(open(yf)).get('ids', []) if os.path.exists(yf) else []
    mine = [n['id'] for n in d['notes'] if 'id' in n and b.get(n['tag'].split('（')[0], '?') != '?' and nushi(b.get(n['tag'].split('（')[0])) == me]
    new = (old + [i for i in mine if i not in old])[-600:]
    if new != old: json.dump({'log': me, 'ids': new}, open(yf, 'w')); push(NDR, [yf], '制作室: 読んだ印 %s' % me)
def tantou(name, sts):
    pull(NDR); t = tan()
    for s in sts: t['bamen'][s] = name
    t['updatedAt'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()); json.dump(t, open(TANF, 'w'), ensure_ascii=False, indent=1); push(NDR, [TANF], '制作室: 担当の付け替え %s %s' % (name, ' '.join(sts)))
    print(name, '←', ' '.join(sts))
def ima(text, sts=(), todoketa=()):             # 確かめる画面の「分担」に出す、このログの今の様子。text は短く（20字まで）。sts＝いま作業中の場面（sj17 など）
    import tooshi; me = watashi(); f = ND + 'kakunin/joutai_%s.json' % me; inv = {}
    for k, v in bangou(tooshi.SEG, tooshi.KUGIRI).items(): inv.setdefault(v, []).append(k)
    old = json.load(open(f)) if os.path.exists(f) else {}; done = [x for x in old.get('todoketa', [])]
    for s in todoketa: done += [k for k in inv.get(s, []) if k not in done]
    w = [k for s in sts for k in inv.get(s, [])]; done = [k for k in done if k not in w]
    json.dump({'log': me, 'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'ima': text[:40], 'saigyou': w, 'todoketa': done}, open(f, 'w'), ensure_ascii=False)
    push(NDR, [f], '制作室: 今の様子 %s %s' % (me, text[:30])); print('ima', me, text, w)
def kagi(what):
    os.makedirs(HD, exist_ok=True); p = HD + 'chatgpt.json'; me = watashi(); pull(NDR)
    d = json.load(open(p)) if os.path.exists(p) else {'log': '', 'at': 0}; busy = d['log'] not in ('', me) and time.time() - d['at'] < 25 * 60
    if what == 'miru': print('使用中：' + d['log'] if busy else '空いています'); return not busy
    if what == 'toru' and busy: print('使用中：%s（%d 分前から）。待つか、絵の要らない作業を先に' % (d['log'], (time.time() - d['at']) / 60)); sys.exit(1)
    if what == 'kaesu' and d['log'] != me: print('持っていません'); return
    json.dump({'log': me if what == 'toru' else '', 'at': time.time()}, open(p, 'w'))
    ok = push(NDR, [p], '制作室: ChatGPT の札 %s %s' % (me, what)); d = json.load(open(p))
    if what == 'toru' and (not ok or d['log'] != me): print('取れませんでした（ほかのログが先）'); sys.exit(1)
    print('札', what, me)
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(open(__file__).read().split('import sys')[0])
    elif a[0] == 'junbi': junbi(a[1])
    elif a[0] == 'dasu': dasu([x for x in a[1:] if x != '--zenbu'] or None, '--zenbu' in a)
    elif a[0] == 'todokeru': todokeru()
    elif a[0] == 'yomu': yomu()
    elif a[0] == 'ima': ima(a[1], a[2:])
    elif a[0] == 'tantou': tantou(a[1], a[2:])
    elif a[0] == 'kagi': kagi(a[1])
