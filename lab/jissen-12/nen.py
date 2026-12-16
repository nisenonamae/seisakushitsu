# 年の札（作り手・2026-12-16「kurzgesagt みたいに 1822 って表示してすぐに閉じる」「200年後は、また 1822 と出て、200年たった表示をして、また閉じる」）
#   角の丸い札が、まん中から左右へ開く → 数字が下からすっと上がる → 閉じるときは逆。数字は場所を固定（数えているあいだ、字がゆれない）
import subprocess, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
_F = subprocess.run(['fc-match', '-f', '%{file}', 'Poppins:bold'], capture_output=True, text=True).stdout.strip()
SZ = 104; _f = ImageFont.truetype(_F, SZ); SW = int(max(_f.getlength(str(d)) for d in range(10)) + 10); GH = int(SZ * 1.25)
DIG = []
for d in range(10):
    im = Image.new('L', (SW, GH), 0); ImageDraw.Draw(im).text((SW / 2, GH / 2 + 4), str(d), font=_f, fill=255, anchor='mm'); DIG.append(np.asarray(im, np.float32) / 255)
PADX, PH, SH = 54, 156, 12; PW = SW * 4 + PADX * 2
def _rr(w, h, r):
    im = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(im).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255); return np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255
PILL = _rr(PW, PH, 46)
C_BG, C_SH, C_FG = np.array((92, 46, 80), np.float32), np.array((58, 27, 50), np.float32), np.array((214, 240, 250), np.float32)
def ease(u): u = min(max(u, 0.0), 1.0); return u * u * u * (u * (6 * u - 15) + 10)
def draw(fr, value, cx, cy, op):
    """op：0＝閉じている、1＝開ききった"""
    if op <= 0.01: return fr
    w = PW; h = PH + SH; lay = np.zeros((h, w, 3), np.float32); al = np.zeros((h, w), np.float32)
    al[SH:SH + PH] = PILL; lay[:] = C_SH                                # 下にずらした濃い段（ぼかさない影）
    a2 = np.zeros((h, w), np.float32); a2[:PH] = PILL; lay = lay * (1 - a2[..., None]) + C_BG * a2[..., None]; al = np.maximum(al, a2)
    k = ease((op - 0.45) / 0.55); dy = int((1 - k) * 46); s = '%04d' % int(round(value))
    for i, ch in enumerate(s):
        g = DIG[int(ch)]; x0 = PADX + i * SW; y0 = (PH - GH) // 2 + dy; ya, yb = max(y0, 0), min(y0 + GH, PH)
        m = (g[ya - y0:yb - y0] * k * a2[ya:yb, x0:x0 + SW])[..., None]; lay[ya:yb, x0:x0 + SW] = lay[ya:yb, x0:x0 + SW] * (1 - m) + C_FG * m
    ow = ease(op / 0.6); ow = ow * (1 + 0.06 * math.sin(min(op / 0.6, 1) * math.pi)); half = int(w / 2 * min(ow, 1.03))
    xs0, xs1 = max(w // 2 - half, 0), min(w // 2 + half, w)
    if xs1 - xs0 < 60: return fr
    sub = lay[:, xs0:xs1].copy(); sa = al[:, xs0:xs1].copy()
    r = 46; cw = xs1 - xs0                                              # 開きかけの両はしも丸くする
    if cw < w: ends = _rr(cw, PH, min(r, cw // 2)); e2 = np.zeros((h, cw), np.float32); e2[SH:SH + PH] = ends; e3 = np.zeros((h, cw), np.float32); e3[:PH] = ends; sa = np.minimum(sa, np.maximum(e2, e3))
    X0 = int(cx - cw / 2); Y0 = int(cy - PH / 2); H_, W_ = fr.shape[:2]
    if X0 < 0 or Y0 < 0 or X0 + cw > W_ or Y0 + h > H_: return fr
    reg = fr[Y0:Y0 + h, X0:X0 + cw]; reg[:] = (sub * sa[..., None] + reg * (1 - sa[..., None])).astype(np.uint8); return fr
def op(t, t0, t1, din=0.45, dout=0.35):
    return min(max((t - t0) / din, 0), 1) * (1 - min(max((t - t1) / dout, 0), 1))
