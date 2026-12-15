"""Mini-map pop-in -> full-screen overhead mock-up -> back to the footage.

Shawon's rule: the overhead is used only on SOME goals (see SKILL.md), not every one.  When it is used:
  1. ~2 s before it goes full screen, a small preview of the mock-up appears at the BOTTOM CENTRE of the video (slides up, stays only this long).
  2. At t_full it grows smoothly (0.8 s, eased) from that spot to full screen and covers everything.
  3. The mock-up plays for its duration, then shrinks back (0.6 s) or cuts to the next footage.
The footage underneath keeps its own time, so the commentary stays in sync (the overhead only covers it).

    from minimap_transition import compose
    out = compose(footage_frame, scene, t, t_preview=10.0, t_full=12.0)   # t = seconds on the film timeline
    # scene = dict for overhead_mockup.frame(); scene['duration'] seconds of mock-up play after t_full
"""
import numpy as np, cv2
from ui_common import ease, clamp
from overhead_mockup import frame as overhead, View, pitch

PREVIEW_LEAD, GROW, SHRINK = 2.0, 0.8, 0.6
_cache = {}
def _base(W, H, xmin=26):
    if (W, H, xmin) not in _cache:
        v = View(W, H, x_range=(xmin, 54)); _cache[(W, H, xmin)] = (v, pitch(v))
    return _cache[(W, H, xmin)]

def _round_paste(dst, src, x0, y0, x1, y1, r, border=(255, 214, 0), bw=5, alpha=1.0):
    w, h = max(int(x1 - x0), 8), max(int(y1 - y0), 8); x0, y0 = int(x0), int(y0)
    s = cv2.resize(src, (w, h), interpolation=cv2.INTER_AREA)
    m = np.zeros((h, w), np.uint8); cv2.rectangle(m, (r, 0), (w - r, h), 255, -1); cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
    for cx, cy in ((r, r), (w - r, r), (r, h - r), (w - r, h - r)): cv2.circle(m, (cx, cy), r, 255, -1)
    X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + w, dst.shape[1]), min(y0 + h, dst.shape[0])
    if X1 <= X0 or Y1 <= Y0: return
    mm = (m[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None] / 255.0) * alpha
    dst[Y0:Y1, X0:X1] = (dst[Y0:Y1, X0:X1] * (1 - mm) + s[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * mm).astype(np.uint8)
    if bw and alpha > .5:
        cv2.rectangle(dst, (x0, y0), (x0 + w, y0 + h), border, bw, cv2.LINE_AA)

def compose(footage, scene, t, t_preview, t_full, W=1920, H=1080):
    """Return the film frame at time t. footage = the normal frame at t, RGB."""
    dur = scene['duration']; t_end = t_full + dur; v, base = _base(W, H, scene.get('x_min', 26))
    out = footage.copy()
    tw, th = 520, 292; tx0, ty_rest = (W - tw) / 2, H - th - 28          # small preview, bottom centre
    if t < t_preview or t > t_end + SHRINK: return out
    if t < t_full:                                                       # preview slides up and waits
        p = ease((t - t_preview) / 0.5); y0 = ty_rest + (1 - p) * (th + 60)
        thumb = overhead(scene, min(0.6, 0.0 + (t - t_preview) * 0.3), W, H, base, v)
        _round_paste(out, thumb, tx0, y0, tx0 + tw, y0 + th, 14, alpha=p)
        pulse = 0.5 + 0.5 * np.sin((t - t_preview) * 7)
        cv2.rectangle(out, (int(tx0), int(y0) - 40), (int(tx0 + 250), int(y0)), (255, 214, 0), -1)
        cv2.putText(out, 'OVERHEAD NEXT', (int(tx0) + 12, int(y0) - 11), cv2.FONT_HERSHEY_DUPLEX, 0.8, (10, 10, 10), 2, cv2.LINE_AA)
        return out
    tl = t - t_full
    if t < t_full + GROW:                                                # grow from the preview spot to full screen
        k = ease(tl / GROW); k = k * k * (3 - 2 * k)
        x0, y0, x1, y1 = tx0 * (1 - k), ty_rest * (1 - k), tx0 + tw + (W - tx0 - tw) * k, ty_rest + th + (H - ty_rest - th) * k
        _round_paste(out, overhead(scene, 0.0, W, H, base, v), x0, y0, x1, y1, int(14 * (1 - k)) + 2, bw=int(5 * (1 - k)))
        return out
    if t <= t_end: return overhead(scene, tl, W, H, base, v)
    k = 1 - ease((t - t_end) / SHRINK)                                   # shrink away to the bottom centre, revealing the footage
    x0, y0, x1, y1 = tx0 * (1 - k), ty_rest * (1 - k), tx0 + tw + (W - tx0 - tw) * k, ty_rest + th + (H - ty_rest - th) * k
    _round_paste(out, overhead(scene, dur, W, H, base, v), x0, y0, x1, y1, int(14 * (1 - k)) + 2, bw=int(5 * (1 - k)), alpha=1 - (1 - k) * 0 if k > .05 else k / .05)
    return out

if __name__ == '__main__':
    from overhead_mockup import __doc__ as _d
    sc = {'title': "GOAL  MARKS  4'", 'duration': 6.5, 'goal_at': 5.0, 'assist': 'BENN',
          'actors': [{'id': 'm', 'name': 'MARKS', 'team': 'att', 'path': [(0, 30, 50), (2, 36, 44), (3.5, 41, 36), (4.1, 41.5, 34)]},
                     {'id': 'b', 'name': 'BENN', 'team': 'att', 'path': [(0, 28, 18), (2.4, 36, 24), (3, 38, 26)]},
                     {'id': 'd1', 'name': '#7', 'team': 'def', 'path': [(0, 36, 50), (2, 38, 44), (3.6, 40, 41)]},
                     {'id': 'd2', 'name': '#4', 'team': 'def', 'path': [(0, 36, 28), (3, 44, 28)]}],
          'ball': [(0, 30, 50, 0), (2, 36, 44, 0), (3.5, 41, 36, 0), (4.1, 41.5, 34, 0), (4.6, 52.5, 33, .8)],
          'events': [(0.3, 'DRIBBLE'), (3.0, 'DEFENDERS BACK OFF'), (4.1, 'SHOT FROM 12 M')]}
    foot = np.full((1080, 1920, 3), (70, 140, 70), np.uint8); cv2.putText(foot, 'FOOTAGE', (700, 540), cv2.FONT_HERSHEY_DUPLEX, 4, (255, 255, 255), 6)
    ts = (9.0, 10.6, 12.2, 12.5, 12.9, 16.0, 19.0, 19.3)
    A = [cv2.resize(compose(foot, sc, t, 10.0, 12.0)[..., ::-1], (640, 360)) for t in ts]
    cv2.imwrite('/tmp/mm.jpg', np.vstack([np.hstack(A[i:i + 4]) for i in (0, 4)]))
