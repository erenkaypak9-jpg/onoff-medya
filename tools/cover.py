"""Havada süzülen ürün kapağı (1080x1350).
Kullanım: python3 tools/cover.py <cutout.png> <çıktı.jpg> "<ÜRÜN ADI>" <c1> <c2> <glow> [genişlik_oranı] [açı] [cy]
renkler: 'r,g,b'
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

W, H = 1080, 1350

def rgb(s): return tuple(int(v) for v in s.split(","))

def cover(cut, out, name, c1, c2, glow, wr=0.78, ang=-8.0, cy=0.44, seed=7):
    bg = grad_bg(W, H, c1, c2, glow=glow, glow_pos=(0.5, cy), glow_r=0.6)
    p = Image.open(cut).convert("RGBA")
    if ang: p = p.rotate(ang, resample=Image.BICUBIC, expand=True)
    p = p.crop(p.getchannel("A").point(lambda v: 255 if v > 10 else 0).getbbox())
    tw = int(W * wr)
    th = int(p.height * tw / p.width)
    if th > H * 0.58:
        th = int(H * 0.58); tw = int(p.width * th / p.height)
    p = p.resize((tw, th), Image.LANCZOS)
    px, py = (W - tw) // 2, int(H * cy - th / 2)
    # yumuşak hale (tam tuvalde, kırpılmadan)
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hl = Image.new("RGBA", p.size, tuple(min(255, int(c * 1.6) + 40) for c in glow) + (0,))
    hl.putalpha(p.getchannel("A").point(lambda v: int(v * 0.55)))
    halo.alpha_composite(hl, (px, py))
    halo = halo.filter(ImageFilter.GaussianBlur(70))
    bg.alpha_composite(halo)
    # yerde yumuşak gölge (ürün havada)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    sw = tw * 0.62; sy = py + th + int(H * 0.075)
    d.ellipse([W / 2 - sw / 2, sy - 14, W / 2 + sw / 2, sy + 14], fill=(0, 0, 0, 120))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(28)))
    bg.alpha_composite(p, (px, py))
    # alt yazı + logo
    t = text_img(name.upper(), FI("Light", 30), (236, 232, 226, 255), tracking=7)
    bg.alpha_composite(t, ((W - t.width) // 2, H - 205))
    lg = logo_white(118)
    bg.alpha_composite(lg, ((W - lg.width) // 2, H - 128))
    img = apply_grain(bg, grain(W, H, seed, 4.5))
    img.convert("RGB").save(out, quality=94)

if __name__ == "__main__":
    a = sys.argv
    cover(a[1], a[2], a[3], rgb(a[4]), rgb(a[5]), rgb(a[6]),
          float(a[7]) if len(a) > 7 else 0.78, float(a[8]) if len(a) > 8 else -8.0,
          float(a[9]) if len(a) > 9 else 0.44)
