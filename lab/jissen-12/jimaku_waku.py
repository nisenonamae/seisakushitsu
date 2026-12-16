# 字幕専用の場所の見本（作り手・2026-12-16「字幕つけるが、映像のなかにいれると見づらいから文字専用のスペースが必要かな」）
# 字幕なしの完成版（sj01_v6_aivis_jimakunashi.mp4）に、字幕の場所を3通りつけて見比べる
#   1 黒い帯   ：絵の上下を少し切って上に寄せ、下に黒い帯。字幕は帯の中
#   2 額縁     ：絵は切らずに少し縮め、まわりを暗い色の余白に。字幕は下の余白
#   3 ぼかし帯 ：1 と同じ並びで、帯を「絵をぼかして暗くした色」にする（黒より絵とつながって見える）
# 見本なので絵は切って並べただけ。本番は、帯を前提にカメラの寄り方（どこを映すか）を決め直す
import sys, os, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../tools/vis')); import sspaths

W, H, FPS = 1920, 1080, 30
SRC = '/home/claude/out/sj01_v6_aivis_jimakunashi.mp4'
os.environ['SS_NOSUB'] = '1'
import sj01_v6 as V          # 字幕の文と時刻（SUBS）をそのまま使う
SUBS = V.SUBS
FONT = ImageFont.truetype(sspaths.FONTS + '/BIZ_UDPGothic_wght_700.ttf', 62)

BAND = 216                    # 帯の高さ（画面の 1/5）
_cache = {}
def text_img(tx):
    if tx in _cache: return _cache[tx]
    im = Image.new('L', (W, 120), 0); ImageDraw.Draw(im).text((W / 2, 60), tx, font=FONT, fill=255, anchor='mm')
    _cache[tx] = np.array(im).astype(np.float32)[..., None] / 255; return _cache[tx]
def put_text(fr, t, cy, color=(245, 245, 245)):
    for tx, a, b in SUBS:
        if a <= t < b:
            al = text_img(tx); y0 = int(cy - 60); reg = fr[y0:y0 + 120].astype(np.float32)
            fr[y0:y0 + 120] = (reg * (1 - al) + np.array(color, np.float32) * al).astype(np.uint8)
    return fr

def lay1(src, t):            # 黒い帯
    fr = np.empty_like(src); fr[:] = (18, 17, 16)
    fr[:H - BAND] = src[BAND // 2:H - BAND // 2]
    return put_text(fr, t, H - BAND / 2)
def lay2(src, t):            # 額縁
    fr = np.empty_like(src); fr[:] = (22, 20, 19)
    s = 0.84; w, h = int(W * s), int(H * s); x0 = (W - w) // 2; y0 = 28
    fr[y0:y0 + h, x0:x0 + w] = cv2.resize(src, (w, h), interpolation=cv2.INTER_AREA)
    return put_text(fr, t, (y0 + h + H) / 2)
def lay3(src, t):            # ぼかし帯
    small = cv2.resize(src, (W // 16, H // 16), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 3)
    bg = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    bg = cv2.convertScaleAbs(bg, alpha=0.30)
    fr = bg.copy(); fr[:H - BAND] = src[BAND // 2:H - BAND // 2]
    return put_text(fr, t, H - BAND / 2)

def run(fn, out):
    cap = cv2.VideoCapture(SRC)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS),
                          '-i', '-', '-i', SRC, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20',
                          '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-shortest', out], stdin=subprocess.PIPE)
    i = 0; stills = []
    while True:
        ok, src = cap.read()
        if not ok: break
        fr = fn(src, i / FPS); p.stdin.write(fr.tobytes())
        if i in (60, 200): stills.append(fr)
        i += 1
    p.stdin.close(); p.wait(); return stills

if __name__ == '__main__':
    names = [('1_kuroi_obi', lay1, '1 黒い帯'), ('2_gakubuchi', lay2, '2 額縁'), ('3_bokashi_obi', lay3, '3 ぼかし帯')]
    rows = []
    for key, fn, label in names:
        st = run(fn, f'/home/claude/out/sj01_jimaku_{key}.mp4')
        row = np.hstack([cv2.resize(s, (800, 450), interpolation=cv2.INTER_AREA) for s in st])
        lab = Image.new('RGB', (1600, 56), (255, 255, 255)); ImageDraw.Draw(lab).text((16, 28), label, font=ImageFont.truetype(sspaths.FONTS + '/BIZ_UDPGothic_wght_700.ttf', 34), fill=(0, 0, 0), anchor='lm')
        rows += [np.array(lab)[..., ::-1], row]
    cv2.imwrite('/home/claude/out/sj01_jimaku_hikaku.jpg', np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print('ok')
