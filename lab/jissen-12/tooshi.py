# 序の通しを1回で作る（場面ごとの映像＋声 → まとめて1本）。場面の番号つきの版も作る（作り手が「序-7 の3秒のところ」と指せるように）
# 使い方：python3 tooshi.py [出力の名前の頭]   → <頭>.mp4（そのまま）と <頭>_bangou.mp4（左上に 場面の番号・名前・場面の中の秒）
import sys, subprocess, json, os
NV = '/tmp/narr_vv/'
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
_a = json.load(open(NV + 'sj05b_yukkuri.json'))['all']; _b = json.load(open(NV + 'sj06_yukkuri.json'))['all']
T_WIN = 0.5 + _a['dur'] + 0.45 + _b['marks']['学者では'] + 0.25          # modoru.py：窓を抜ける時刻
# （映像, 声, 声の頭の秒, [(場面の中の始まり, 名前), …]）
SEG = [('/home/claude/out/sj01_vv_yukkuri.mp4', None, 0, [(0, '空になった巣')]),
       ('/tmp/sj02_v3_v.mp4', NV + 'sj02_yukkuri.wav', 0.30, [(0, '今の子ども・昔の村人')]),
       ('/tmp/zenza3_v.mp4', NV + 'zenza2_yukkuri.wav', 0.30, [(0, '窓の外・幻灯機の部屋')]),
       ('/tmp/hairu1_v.mp4', NV + 'sj03_yukkuri.wav', 0.75, [(0, '説① 湖の底')]),
       ('/tmp/setsu2_v.mp4', NV + 'sj04_yukkuri.wav', 1.10, [(0, '説② 月')]),
       ('/tmp/setsu3_v.mp4', NV + 'sj05_yukkuri.wav', 1.10, [(0, '説③ ネズミ')]),
       ('/tmp/modoru_v.mp4', NV + 'modoru_all.wav', 0.25, [(0, '光が消える・窓へ'), (T_WIN, 'コウノトリが降りる')]),
       ('/tmp/sj07_v.mp4', NV + 'sj07_yukkuri.wav', 0.30, [(0, '首の槍')]),
       ('/tmp/sj08_v.mp4', NV + 'sj08g.wav', 0.35, [(0, '穂先と地図')]),
       ('/tmp/sj09_v.mp4', NV + 'sj09_yukkuri.wav', 0.25, [(0, '帰ってきた線')]),
       ('/tmp/sj09b_v.mp4', NV + 'sj09b_yukkuri.wav', 0.30, [(0, '分かったこと・はく製')]),
       ('/tmp/sj10_v.mp4', NV + 'sj10_yukkuri.wav', 0.55, [(0, '200年後・記録計')]),
       ('/tmp/sj11_v.mp4', NV + 'sj11_yukkuri.wav', 0.40, [(0, '記録が集まる・鳥の一覧')]),
       ('/tmp/sj12_v.mp4', NV + 'sj12_yukkuri.wav', 0.25, [(0, '頭の上・1羽について行く')]),
       ('/tmp/sj13_v.mp4', NV + 'sj13_mix.wav', 0.30, [(0, 'オオジシギ・牧草地の鳥')]),
       ('/tmp/sj14_v.mp4', NV + 'sj14_yukkuri.wav', 0.30, [(0, '南の海へ')]),
       ('/tmp/sj15_v.mp4', NV + 'sj15_yukkuri.wav', 0.30, [(0, '干潟・バトンを受け取る鳥')]),
       ('/tmp/sj16_v.mp4', NV + 'sj16_yukkuri.wav', 0.30, [(0, '黄海で食べてアラスカへ')]),
       ('/tmp/sj17_v.mp4', NV + 'sj17_yukkuri.wav', 0.30, [(0, '体を作り変える')]),
       ('/tmp/sj18_v.mp4', NV + 'sj18_yukkuri.wav', 0.30, [(0, 'どうやって分かったか')]),
       ('/tmp/sj19_v.mp4', NV + 'sj19_yukkuri.wav', 0.30, [(0, 'ズグロアメリカムシクイ')]),
       ('/tmp/sj20_v.mp4', NV + 'sj20_yukkuri.wav', 0.30, [(0, 'コオバシギ・着いても食べられない')]),
       ('/tmp/sj21_v.mp4', NV + 'sj21_yukkuri.wav', 0.30, [(0, 'カブトガニの浜')]),
       ('/tmp/sj22_v.mp4', NV + 'sj22_yukkuri.wav', 0.30, [(0, '浜がこわれかけた')]),
       ('/tmp/sj23_v.mp4', NV + 'sj23_yukkuri.wav', 0.30, [(0, '北極へ')]),
       ('/tmp/sj24_v.mp4', NV + 'sj24_yukkuri.wav', 0.30, [(0, 'ハシグロヒタキ')]),
       ('/tmp/sj25_v.mp4', NV + 'sj25_yukkuri.wav', 0.30, [(0, 'コウノトリ・帰らない鳥')]),
       ('/tmp/sj26_v.mp4', NV + 'sj26_yukkuri.wav', 0.30, [(0, '夜空のコウモリ')]),
       ('/tmp/sj27_v.mp4', NV + 'sj27_yukkuri.wav', 0.30, [(0, 'アマツバメ・降りない鳥')]),
       ('/tmp/sj28_v.mp4', NV + 'sj28_yukkuri.wav', 0.30, [(0, '道が2つ')]),
       ('/tmp/sj29_v.mp4', NV + 'sj29_yukkuri.wav', 0.30, [(0, '道は生まれつきか')]),
       ('/tmp/sj30_v.mp4', NV + 'sj30_yukkuri.wav', 0.30, [(0, 'アカアシチョウゲンボウ・インド洋')]),
       ('/tmp/sj31_v.mp4', NV + 'sj31_yukkuri.wav', 0.30, [(0, '100万羽のねぐら')]),
       ('/tmp/sj32_v.mp4', NV + 'sj32_yukkuri.wav', 0.30, [(0, 'マナヅル')]),
       ('/tmp/sj33_v.mp4', NV + 'sj33_yukkuri.wav', 0.30, [(0, '旅のふり返り')]),
       ('/tmp/sj34_v.mp4', NV + 'sj34_yukkuri.wav', 0.30, [(0, 'キョクアジサシ・月へ行く鳥')]),
       ('/tmp/sj35_v.mp4', NV + 'sj35_yukkuri.wav', 0.90, [(0, '頭の上')])]
KUGIRI = {1: 1, 7: 2, 13: 3, 16: 4}
if __name__ == '__main__':
    import fcntl; _lk = open('/tmp/tooshi.lock', 'w'); fcntl.flock(_lk, fcntl.LOCK_EX)      # 2つ同時に動くと出力が壊れる（12月22日）ので、前のが終わるまで待つ
    import heikou; SEG = heikou.seg(SEG); SHOU = os.environ.get('TS_SHOU') == '1'; Z = 0.5 if SHOU else 1.0   # TS_SHOU=1：確かめる用の小さい通し（960×540・番号つきだけ。並行づくり用）
    head = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/out/jo_tooshi'
    ins, fc, lab, t0, k, n = [], [], [], 0.0, 0, 0
    dan, ban = 0, 0                       # 通し番号 → 段（1＝つかみ・2＝証拠・3＝予告）。番号は「段-その中の順」
    for i, (v, w, lead, subs) in enumerate(SEG):
        d = dur(v); vi = len(ins) // 2; ins += ['-i', v]
        fc.append(f'[{vi}:v]fps=30,scale={int(1920 * Z)}:{int(1080 * Z)},setsar=1,setpts=PTS-STARTPTS,trim=0:{d}[v{i}]')
        if w: ai = len(ins) // 2; ins += ['-i', w]; ms = int(lead * 1000); fc.append(f'[{ai}:a]adelay={ms}|{ms},aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:{d}[a{i}]')
        else: fc.append(f'[{vi}:a]aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:{d}[a{i}]')
        for j, (s, name) in enumerate(subs):
            n += 1; dan, ban = (KUGIRI[n], 1) if n in KUGIRI else (dan, ban + 1); e = subs[j + 1][0] if j + 1 < len(subs) else d; lab.append(('%d-%d' % (dan, ban), name, t0 + s, t0 + e))
        t0 += d
    fc.append(''.join(f'[v{i}][a{i}]' for i in range(len(SEG))) + f'concat=n={len(SEG)}:v=1:a=1[v][a]')
    FONT = subprocess.check_output(['fc-match', '-f', '%{file}', 'Noto Sans CJK JP:bold'], text=True)
    dt = ','.join(f"drawtext=fontfile='{FONT}':text='{n}  %{{eif\\:t-{a:.3f}\\:d}}秒':x={int(28 * Z)}:y={int(24 * Z)}:fontsize={int(54 * Z)}:fontcolor=white:box=1:boxcolor=0x2A1026@0.78:boxborderw={int(14 * Z)}:enable='between(t,{a:.3f},{b:.3f})'" for n, name, a, b in lab)
    if SHOU:
        fc.append(f'[v]{dt}[vb]')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[vb]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', head + '_bangou.mp4'], check=True)
    else:
        fc.append(f'[v]split[vc][vb0];[vb0]{dt}[vb];[a]asplit[a1x][a2x]')
        enc = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p']
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[vc]', '-map', '[a1x]'] + enc + ['-c:a', 'aac', '-b:a', '192k', head + '.mp4',
                        '-map', '[vb]', '-map', '[a2x]'] + enc + ['-c:a', 'aac', '-b:a', '192k', head + '_bangou.mp4'], check=True)
    for n, name, a, b in lab: print('%s %s %d:%02d' % (n, name, a // 60, a % 60))
    json.dump([[n, name, round(a, 2), round(b, 2)] for n, name, a, b in lab], open(head + '_bangou.json', 'w'), ensure_ascii=False)   # 確かめる画面（miru.py）用の場面の表
    import miru; miru.make(head + '_bangou.json', os.path.dirname(head) + '/kakunin.html')
