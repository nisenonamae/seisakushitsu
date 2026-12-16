# 画面の上に出す札（説の名前など）。作り手（2026-12-16）「kurzgesagt の文字はどこか高級感・マッチを感じる。今のはまだ感じない」
# 直したこと：①丸みのある太い書体（M PLUS Rounded 1c 800）②字の間をあける ③札の形にひと工夫（左に番号の丸・右は斜めに切る）
#   ④色は場面の色から取る（地の色＝場面の反対側の暖色、番号の丸＝濃い色）⑤下に、ずらした濃い色の「段」（ぼかさない影）⑥出るときに少しはずむ
import os, sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../../tools/vis')); import sspaths
def _font(sz): return ImageFont.truetype(sspaths.FONTS + '/M_PLUS_Rounded_1c_wght_800.ttf', sz)
def _spaced(d, x, y, text, font, fill, sp):
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill, anchor='lm'); x += font.getlength(ch) + sp
    return x
def _width(text, font, sp): return sum(font.getlength(c) + sp for c in text) - sp
STYLES = {  # 地の色, 段（影）の色, 字の色, 番号の丸の色, 番号の字の色
    'mizu': ((238, 190, 92), (150, 104, 44), (58, 44, 40), (62, 52, 86), (255, 246, 228)),    # 水の中（青緑）に合う、あたたかい黄土色
    'yoru': ((250, 240, 222), (128, 110, 120), (62, 52, 86), (196, 92, 84), (255, 246, 232)),  # 紙の白＋番号だけ赤茶
    'aka':  ((208, 98, 86), (120, 50, 52), (255, 248, 240), (70, 40, 48), (255, 240, 225)),
}
def make(text, num=None, style='mizu', size=60, S=2):
    """札の絵（BGR の float, 不透明度）。S 倍で描いて縮める（ふちをなめらかに）"""
    bg, sh, fg, nb, nf = STYLES[style]; f = _font(size * S); sp = int(size * 0.09 * S)
    tw = _width(text, f, sp); h = int(size * 1.85) * S; pad = int(size * 0.75) * S; cut = int(h * 0.34)
    w = int((h * 0.78 + pad * 0.55 if num else pad) + tw + pad + cut); d0 = int(size * 0.14) * S
    im = Image.new('RGBA', (w + d0 + 4 * S, h + d0 + 4 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = h // 2
    def body(ox, oy, col):
        d.polygon([(ox + r, oy), (ox + w, oy), (ox + w - cut, oy + h), (ox + r, oy + h)], fill=col)
        d.ellipse((ox, oy, ox + h, oy + h), fill=col)
    body(d0, d0, sh + (255,)); body(0, 0, bg + (255,))
    x = pad
    if num:
        m = int(h * 0.13); d.ellipse((m, m, h - m, h - m), fill=nb + (255,))
        fn = _font(int(size * 1.02) * S); d.text((h / 2, h / 2 - size * 0.03 * S), str(num), font=fn, fill=nf + (255,), anchor='mm')
        x = int(h * 0.78 + pad * 0.55)
    _spaced(d, x, h / 2 - size * 0.04 * S, text, f, fg + (255,), sp)
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    a = np.array(im).astype(np.float32); return a[..., [2, 1, 0]], a[..., 3:] / 255
def put(fr, tag, t, t0=0.05, y=48, cx=None):
    """t0 から上からはずんで出る。fr に重ねる"""
    rgb, al = tag; h, w = rgb.shape[:2]; H, W = fr.shape[:2]; u = (t - t0) / 0.5
    if u <= 0: return fr
    u = min(u, 1); e = 1 - (1 - u) ** 3; b = math.sin(u * math.pi) * 14 * (1 - u)
    yy = int(-h + (h + y) * e + b); x = int((cx or W / 2) - w / 2); y0 = max(yy, 0); c = y0 - yy
    if yy + h <= 0: return fr
    reg = fr[y0:yy + h, x:x + w].astype(np.float32); fr[y0:yy + h, x:x + w] = (reg * (1 - al[c:]) + rgb[c:] * al[c:]).astype(np.uint8)
    return fr
