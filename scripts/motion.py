"""Smooth overlays for football edits. Same inputs give the same frame.

Positions are in source pixels; draw functions return RGBA overlays (float, premultiplied).
Compose with blurred() so only the graphics get motion blur, never the footage.
"""
import numpy as np, cv2

def ease(p):            # smooth start and stop
    p = min(max(p, 0.0), 1.0); return p*p*(3-2*p)

def back(p, s=1.6):     # small overshoot, for rings and tags popping in
    p = min(max(p, 0.0), 1.0) - 1; return 1 + p*p*((s+1)*p + s)

def track(keys, smooth=0.0):
    """keys {frame: (x, y)} checked by eye -> f(frame_float) -> (x, y).
    Catmull-Rom spline through every key (no corners). smooth>0 averages
    over +-smooth frames to remove hand jitter; keep 0 for the ball."""
    fs = sorted(keys); P = np.array([keys[f] for f in fs], float)
    M = np.gradient(P, np.array(fs, float), axis=0) if len(fs) > 1 else P*0
    def raw(t):
        if t <= fs[0]: return P[0]
        if t >= fs[-1]: return P[-1]
        i = np.searchsorted(fs, t, 'right') - 1
        h = fs[i+1]-fs[i]; u = (t-fs[i])/h; u2, u3 = u*u, u*u*u
        return (2*u3-3*u2+1)*P[i] + (u3-2*u2+u)*h*M[i] + (-2*u3+3*u2)*P[i+1] + (u3-u2)*h*M[i+1]
    if not smooth: return raw
    return lambda t: np.mean([raw(t+d) for d in np.linspace(-smooth, smooth, 7)], axis=0)

def camera(prev_gray, gray, people_mask=None):
    """3x3 homography prev->current from grass and line features (mask out players)."""
    p = cv2.goodFeaturesToTrack(prev_gray, 600, 0.01, 8, mask=people_mask)
    if p is None or len(p) < 8: return None
    q, st, _ = cv2.calcOpticalFlowPyrLK(prev_gray, gray, p, None)
    ok = st.ravel() == 1
    if ok.sum() < 8: return None
    return cv2.findHomography(p[ok], q[ok], cv2.RANSAC, 3)[0]

def move(pts, H):
    """Carry trail points into the current frame so they stay on the grass."""
    return cv2.perspectiveTransform(np.float32(pts).reshape(-1, 1, 2), H).reshape(-1, 2)

def blank(h, w): return np.zeros((h, w, 4), np.float32)

def _paint(l, mask, bgr, a):
    a = (mask.astype(np.float32)/255*a)[..., None]
    src = np.dstack([a*np.float32(bgr)/255, a])
    l *= 1 - a; l += src

def trail(l, pts, bgr, p=1.0, width=22, arrow=True):
    """THICK, solid, fully filled line in the TEAM COLOUR (bgr). No outline stroke, no dark edge, no white core.
    Slight taper, soft glow only; drawn to fraction p."""
    pts = np.float32(pts)
    if len(pts) < 2 or p <= 0: return l
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    if d[-1] < 1: return l
    s = np.linspace(0, d[-1]*min(p, 1), max(int(d[-1]*min(p, 1)/5), 2))
    q = np.c_[np.interp(s, d, pts[:, 0]), np.interp(s, d, pts[:, 1])]
    def stroke(extra, scale):
        m = np.zeros(l.shape[:2], np.uint8)
        for i in range(len(q)-1):
            w = max(int(round(width*scale*(0.35 + 0.65*i/(len(q)-1)) + extra)), 1)
            cv2.line(m, tuple(np.int32(q[i]*8)), tuple(np.int32(q[i+1]*8)), 255, w, cv2.LINE_AA, 3)
        if arrow:
            v = q[-1] - q[max(len(q)-5, 0)]; v /= np.linalg.norm(v) + 1e-6
            n = np.array([-v[1], v[0]]); k = width*1.7*scale + extra
            tri = np.array([q[-1]+v*k, q[-1]+n*k*0.7-v*k*0.4, q[-1]-n*k*0.7-v*k*0.4])
            cv2.fillConvexPoly(m, np.int32(tri*8), 255, cv2.LINE_AA, 3)
        return m
    _paint(l, cv2.GaussianBlur(stroke(width*0.6, 1), (0, 0), width*0.5), bgr, 0.35)
    _paint(l, stroke(0, 1), bgr, 1.0)
    return l

def ring(l, x, y, rx, bgr, age, alpha=0.8):
    """Filled ground ellipse. age = seconds since it appeared. Composite with under=player mask."""
    r = rx*max(back(age/0.35), 0.01)*(1 + 0.04*np.sin(age*5))
    m = np.zeros(l.shape[:2], np.uint8); c = (int(x*8), int(y*8)); ax = (int(r*8), int(r*0.36*8))
    cv2.ellipse(m, c, ax, 0, 0, 360, 255, -1, cv2.LINE_AA, 3)
    _paint(l, m, bgr, alpha*ease(age/0.2))
    m[:] = 0; cv2.ellipse(m, c, ax, 0, 0, 360, 255, 4, cv2.LINE_AA, 3)
    _paint(l, m, (255, 255, 255), ease(age/0.2))
    return l

def body(l, mask, bgr, age, fill=0.4):
    """Highlight a whole player from a 0/255 mask: tint, glow and outline."""
    a = ease(age/0.25); m = cv2.GaussianBlur(mask, (0, 0), 1.2)
    edge = cv2.dilate(mask, np.ones((7, 7), np.uint8)) - mask
    _paint(l, cv2.GaussianBlur(cv2.dilate(mask, np.ones((15, 15), np.uint8)) - mask, (0, 0), 6), bgr, 0.8*a)
    _paint(l, m, bgr, fill*a); _paint(l, edge, bgr, a)
    return l

def blurred(frame, draw, t, fps=30, samples=4, under=None):
    """frame BGR uint8; draw(time_seconds)->overlay. 180-degree shutter, averaged in linear light.
    under: 0/255 mask of players/ball to keep ABOVE the overlay (use for ground rings)."""
    acc = None
    for i in range(samples):
        o = draw(t + (i/samples)*0.5/fps)
        a = o[..., 3:4]
        c = np.divide(o[..., :3], a, out=np.zeros_like(o[..., :3]), where=a > 0)
        lin = np.dstack([c**2.2*a, a])
        acc = lin if acc is None else acc + lin
    acc /= samples
    if under is not None: acc *= (1 - under.astype(np.float32)/255)[..., None]
    base = (frame.astype(np.float32)/255)**2.2
    out = base*(1 - acc[..., 3:4]) + acc[..., :3]
    return (np.clip(out, 0, 1)**(1/2.2)*255 + 0.5).astype(np.uint8)

# ---- effects measured from the lemo-opuscar telestrator demo (own implementation) ----
def beam(l, x, y, r, bgr, k=1.0):
    """Soft light column rising from a ring. Draw before the ring."""
    m = np.zeros(l.shape[:2], np.uint8)
    cv2.fillConvexPoly(m, np.int32([[x-r*.55, y-r*3.2], [x+r*.55, y-r*3.2], [x+r, y], [x-r, y]]), 255, cv2.LINE_AA)
    ramp = np.clip((np.arange(l.shape[0]) - (y-r*3.2)) / (r*3.2), 0, 1)[:, None]
    _paint(l, (m*ramp).astype(np.uint8), bgr, 0.4*ease(k))
    return l

def dashed(l, pts, bgr, p=1.0, width=18, on=34, off=20):
    """Dashed path (intended pass or shot, or a runner's wake)."""
    pts = np.float32(pts)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    end, s = d[-1]*min(max(p, 0), 1), 0.0
    m = np.zeros(l.shape[:2], np.uint8); e = m.copy()
    while s < end:
        u = np.linspace(s, min(s+on, end), 6)
        q = np.int32(np.c_[np.interp(u, d, pts[:, 0]), np.interp(u, d, pts[:, 1])])
        cv2.polylines(m, [q], False, 255, width, cv2.LINE_AA)
        s += on + off
    _paint(l, m, bgr, 1.0)    # solid team colour, no outline
    return l

def comet(l, track_fn, f, bgr=(0, 212, 255), tail=6, width=26):
    """Short tapered tail behind the moving ball. track_fn from track()."""
    pts = [track_fn(f - tail + i*0.25) for i in range(int(tail*4)+1)]
    for i in range(1, len(pts)):
        u = i/len(pts); m = np.zeros(l.shape[:2], np.uint8)
        a, b = np.int32(pts[i-1]), np.int32(pts[i])
        x0, y0 = np.maximum(np.minimum(a, b) - 30, 0); x1, y1 = np.maximum(a, b) + 30
        cv2.line(m, tuple(a), tuple(b), 255, int(3 + width*u), cv2.LINE_AA)
        if m[y0:y1, x0:x1].size: _paint(l[y0:y1, x0:x1], m[y0:y1, x0:x1], bgr, u)
    return l

def freeze(frame, age, focus, axes):
    """Freeze treatment: punch, desaturate, flash, optional spotlight. Apply to the frame, then draw overlays.
    Pass focus=None for NO circular spotlight (always do this on goal-card freezes: Shawon does not want a circle around the scorer)."""
    h, w = frame.shape[:2]
    z = 1.035 - 0.035*(1-(1-min(age/0.35, 1))**3) + 0.006*age
    out = cv2.warpAffine(frame, cv2.getRotationMatrix2D((w/2, h/2), 0, z), (w, h), flags=cv2.INTER_LINEAR).astype(np.float32)
    g = out @ np.float32([0.114, 0.587, 0.299])
    out += (g[..., None] - out) * 0.42*ease(age/0.25)
    if focus is None:
        if age < 0.1: out += (255-out)*0.35*(1-age/0.1)
        return np.clip(out, 0, 255).astype(np.uint8)
    m = np.zeros((h, w), np.uint8); cv2.ellipse(m, (int(focus[0]), int(focus[1])), (int(axes[0]), int(axes[1])), 0, 0, 360, 255, -1)
    m = cv2.GaussianBlur(m, (0, 0), 6).astype(np.float32)/255
    out *= (1 - 0.42*ease(age/0.3)*(1-m))[..., None]
    if age < 0.1: out += (255-out)*0.55*(1-age/0.1)
    return np.clip(out, 0, 255).astype(np.uint8)


def glow(l, mask, bgr, age, strength=1.0, pulse=True):
    """Glow highlight for a player: soft coloured aura hugging the body shape (from a 0/255 mask), light inner tint,
    slow pulse. NO circle, NO ring. Use this instead of rings to mark a player. Green = playing, red = deflection/mistake."""
    a = ease(age/0.3)*strength
    k = 0.85 + 0.15*np.sin(age*5.0) if pulse else 1.0
    m = mask.astype(np.uint8)
    for r, s, w in ((31, 18, .45), (15, 9, .6), (7, 4, .85)):
        halo = cv2.GaussianBlur(cv2.dilate(m, np.ones((r, r), np.uint8)), (0, 0), s)
        _paint(l, halo, bgr, min(1, w*a*k))
    _paint(l, cv2.GaussianBlur(m, (0, 0), 1.5), bgr, 0.22*a)
    return l


def glow_zone(l, poly, bgr, age, strength=1.0):
    """Glowing area (empty space, danger zone): soft-edged filled polygon, no hard outline. poly = Nx2 int points."""
    a = ease(age/0.4)*strength
    m = np.zeros(l.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(poly)], 255)
    _paint(l, cv2.GaussianBlur(m, (0, 0), 14), bgr, 0.55*a)
    return l


def zoom_in_out(frame, centre, age, t_in=0.5, t_hold=1.2, t_out=0.5, zmax=1.9):
    """Zoom into centre (x, y), hold, zoom back to the normal frame. age in seconds since the pause started.
    Draw glow and name AFTER this, in zoomed coordinates (use zoom_point to map), or draw them before and let them zoom with the frame."""
    h, w = frame.shape[:2]
    if age < t_in: z = 1 + (zmax-1)*ease(age/t_in)
    elif age < t_in+t_hold: z = zmax
    else: z = zmax - (zmax-1)*ease(min(1, (age-t_in-t_hold)/t_out))
    cx = w/2 + (centre[0]-w/2)*(z-1)/z*1.0; cy = h/2 + (centre[1]-h/2)*(z-1)/z*1.0
    x0 = min(max(cx - w/(2*z), 0), w - w/z); y0 = min(max(cy - h/(2*z), 0), h - h/z)
    M = np.float32([[z, 0, -x0*z], [0, z, -y0*z]])
    return cv2.warpAffine(frame, M, (w, h), flags=cv2.INTER_CUBIC), M


def zoom_point(M, p):
    return (M[0, 0]*p[0] + M[0, 2], M[1, 1]*p[1] + M[1, 2])
