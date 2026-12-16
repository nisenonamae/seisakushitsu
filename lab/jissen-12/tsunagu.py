# sj01 の最後の数秒と sj02 をつないで1本にする（場面のつなぎ目を見比べるため）
# 使い方：python3 tsunagu.py <sj01の動画> <sj02の映像だけの動画> <sj02の声.wav> <声の頭の秒> <出力> [前の場面を何秒見せるか]
import sys, subprocess, json
a, v2, w2, lead, out = sys.argv[1:6]; tail = float(sys.argv[6]) if len(sys.argv) > 6 else 2.5
dur = float(json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', a]))['format']['duration'])
d2 = float(json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'json', v2]))['format']['duration'])
ms = int(float(lead) * 1000); s0 = max(dur - tail, 0)
fc = (f"[0:v]trim=start={s0},setpts=PTS-STARTPTS[v0];[0:a]atrim=start={s0},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo[a0];"
      f"[1:v]setpts=PTS-STARTPTS[v1];[2:a]adelay={ms}|{ms},aresample=44100,aformat=channel_layouts=stereo,apad,atrim=0:{d2}[a1];"
      f"[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', a, '-i', v2, '-i', w2, '-filter_complex', fc, '-map', '[v]', '-map', '[a]',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', out], check=True)
print(out)
