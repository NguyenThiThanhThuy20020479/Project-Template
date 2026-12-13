"""Dark slide backgrounds with a glow in the brand colour.

Usage: python3 make_backgrounds.py OUTDIR [--color RRGGBB] [--base RRGGBB]
Writes OUTDIR/bg_title.png (strong glow) and OUTDIR/bg_content.png (soft glow), 1920x1080.
"""
import argparse
import os

from PIL import Image


def hex_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def glow(path, base, color, cx, cy, radius, strength, w=1920, h=1080):
    try:
        import numpy as np
        y, x = np.mgrid[0:h, 0:w]
        t = (np.clip(1 - np.hypot(x - cx, y - cy) / radius, 0, 1) ** 2 * strength)[..., None]
        arr = np.array(base, float) * (1 - t) + np.array(color, float) * t
        Image.fromarray(arr.clip(0, 255).astype('uint8')).save(path)
    except ImportError:  # slower pure-Python fallback, computed at 1/4 size then scaled
        sw, sh = w // 4, h // 4
        im = Image.new('RGB', (sw, sh))
        px = im.load()
        for yy in range(sh):
            for xx in range(sw):
                d = ((xx * 4 - cx) ** 2 + (yy * 4 - cy) ** 2) ** 0.5 / radius
                t = max(0.0, 1 - d) ** 2 * strength
                px[xx, yy] = tuple(int(b * (1 - t) + c * t) for b, c in zip(base, color))
        im.resize((w, h), Image.BILINEAR).save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('outdir')
    ap.add_argument('--color', default='C8102E', help='glow colour (brand primary, slightly dark works best)')
    ap.add_argument('--base', default='060608', help='background colour')
    a = ap.parse_args()
    os.makedirs(a.outdir, exist_ok=True)
    base, color = hex_rgb(a.base), hex_rgb(a.color)
    glow(os.path.join(a.outdir, 'bg_title.png'), base, color, 1500, 900, 1300, 1.0)
    glow(os.path.join(a.outdir, 'bg_content.png'), base, color, 1900, 1080, 900, 0.45)
    print('wrote', a.outdir)


if __name__ == '__main__':
    main()
