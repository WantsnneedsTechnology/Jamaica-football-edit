"""Shared font + easing helpers for the football-edit drawing scripts.
Font: Barlow Condensed italic (npm i @fontsource/barlow-condensed). Falls back to DejaVu Bold."""
import os, glob
from PIL import ImageFont
_cache = {}
def font(size, weight=900):
    k = (size, weight)
    if k in _cache: return _cache[k]
    cands = glob.glob(f'**/barlow-condensed-latin-{weight}-italic.woff', recursive=True) + \
            glob.glob(f'/home/claude/**/barlow-condensed-latin-{weight}-italic.woff', recursive=True) + \
            ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']
    for c in cands:
        if os.path.exists(c):
            try: _cache[k] = ImageFont.truetype(c, size); return _cache[k]
            except Exception: pass
    _cache[k] = ImageFont.load_default(); return _cache[k]
def clamp(p): return min(max(p, 0.0), 1.0)
def ease(p): p = clamp(p); return 1 - (1 - p) ** 3
def back(p, s=1.6): p = clamp(p); return 1 + (s + 1) * (p - 1) ** 3 + s * (p - 1) ** 2
