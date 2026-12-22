# 歩く鳥の足を計算で描く（sj13.aruku_tori を、ほかの鳥でも使える形にしたもの。作り手・12月22日（夜）「この鳥歩き方が不自然」：歩く絵2枚を入れかえて横へすべらせていた）
#   立つ姿の絵から足を消し（cut 行より下）、腰 → かかと（後ろへ曲がる）→ 足先を描く。地面の足はその場から動かず体が進む。上げた足は弧をえがいて前へ。左右は半歩ずれ。
#   体の進みは、1回りで C＝S/D（絵の中の px）× 大きさ。呼ぶ側は「進んだ長さ ÷ (C×大きさ)」を ph に渡す（足がすべらない）
import math, numpy as np, cv2
from kumi import put
class Aruki:
    def __init__(self, sp, anc, hips, hip_y, foot_y, cut, L1, L2, S, D=0.6, age=0.2, yubi=20, futo=6.0):
        o, a = sp[:2]; cut = int(cut); foot_y = int(foot_y); ar = a.copy(); ar[cut:] = 0; self.kara = (o, ar); self.anc = anc; self.hips = hips; self.hy = hip_y; self.fy = foot_y; self.L1, self.L2, self.S, self.D = L1, L2, S, D; self.C = S / D
        self.age = age * (foot_y - hip_y); self.yubi = yubi; self.futo = futo; m = a[cut + 8:foot_y - 8] > 0.8; self.col = np.median(o[cut + 8:foot_y - 8][m], axis=0) if m.any() else np.array((90, 90, 90))
    def _ashi(self, ph, tatsu):
        ph %= 1.0; S, D = self.S, self.D
        if ph < D: return (-S / 2 + S * ph / D) * (1 - tatsu), 0.0, 0.0
        q = (ph - D) / (1 - D); return (S / 2 - S * (q * q * (3 - 2 * q))) * (1 - tatsu), -self.age * math.sin(math.pi * q) * (1 - tatsu), 0.9 * math.sin(math.pi * q) * (1 - tatsu)
    def draw(self, im, x, y, sc, ph, tatsu=0.0, gyaku=False, iro=None, kara=None, rot=0.0):
        """gyaku＝右向き。iro＝色を変える関数（もや）。kara＝体の絵を差しかえる（同じ形の、色だけ変えた絵）"""
        ax, ay = self.anc; g = -1 if gyaku else 1; bob = 0.035 * (self.fy - self.hy) * (1 - tatsu) * math.cos(4 * math.pi * ph)
        P = lambda px, py: (int(x + g * (px - ax) * sc), int(y + (py - ay) * sc)); col0 = self.col if iro is None else iro(self.col)
        for j, (hx, dark) in enumerate(((self.hips[0], 0.82), (self.hips[1], 1.0))):
            fx, fy, tw = self._ashi(ph + 0.5 * j, tatsu); hip = (hx, self.hy + bob); foot = (hx + fx - 4, self.fy + fy - 4)
            dx, dy = foot[0] - hip[0], foot[1] - hip[1]; d = min(math.hypot(dx, dy), self.L1 + self.L2 - 0.5); a0 = math.atan2(dy, dx); a1 = math.acos(min(max((self.L1 ** 2 + d * d - self.L2 ** 2) / (2 * self.L1 * d), -1), 1))
            knee = (hip[0] + self.L1 * math.cos(a0 - a1), hip[1] + self.L1 * math.sin(a0 - a1)); col = tuple(int(c * dark) for c in col0); th = max(2, int(round(self.futo * sc)))
            cv2.line(im, P(*hip), P(*knee), col, th + 1, cv2.LINE_AA); cv2.line(im, P(*knee), P(*foot), col, th, cv2.LINE_AA)
            for ang, ln in ((math.pi + 0.12, 1.0), (math.pi + 0.5, 0.85), (math.pi - 0.28, 0.85), (0.25, 0.45)):
                aa = ang - tw if abs(ang) > 1 else ang + tw; ln *= self.yubi; cv2.line(im, P(*foot), P(foot[0] + ln * math.cos(aa), foot[1] + 4 - ln * math.sin(aa) * 0.5 + 4 * tw), col, max(2, th - 2), cv2.LINE_AA)
        sp = self.kara if kara is None else kara
        if gyaku: sp = (sp[0][:, ::-1], sp[1][:, ::-1]); put(im, sp, x, y + bob * sc, sc, anchor=(sp[0].shape[1] - ax, ay), rot=rot - 1.0 * (1 - tatsu) * math.sin(4 * math.pi * ph))
        else: put(im, sp, x, y + bob * sc, sc, anchor=(ax, ay), rot=rot + 1.0 * (1 - tatsu) * math.sin(4 * math.pi * ph))
