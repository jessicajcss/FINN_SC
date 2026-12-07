"""TOC graphic 2 (ES&T, 7 Dec 2026): one highland scene of the Serrana plateau in late winter (grassland, araucarias,
a grass fire with its smoke, low sun) drawn twice with code: upper half in realistic colours, lower half as a misty
cream-and-gold watercolour of the same composition, joined by a cream mist. Horizontal 3.25 x 1.75 in at 600 dpi
(1950 x 1050 px). No text, frame or signature. Usage: python3 toc_aquarela.py out.png"""
import sys
import numpy as np
from scipy import ndimage as ndi
from PIL import Image

W, H = 1950, 1050
HH = H // 2
X = np.linspace(0, 1, W)


def ridge(base, amp, seed, octaves=6, rough=0.55):
    r = np.random.default_rng(seed)
    y = np.zeros(W)
    for k in range(octaves):
        f = 2 ** k * 1.1
        y += (rough ** k) * np.sin(2 * np.pi * (f * X + r.random()))
    return base + amp * y / np.abs(y).max()


def noise2(h, w, sigma, seed):
    n = ndi.gaussian_filter(np.random.default_rng(seed).standard_normal((h, w)), sigma)
    return (n - n.mean()) / (n.std() + 1e-9)


R1, R2, R3, RF = ridge(0.43, 0.04, 1), ridge(0.52, 0.045, 2), ridge(0.62, 0.065, 3, rough=0.5), ridge(0.84, 0.04, 4, rough=0.45)
FX0, FX1 = 0.37, 0.52
TREES = [(0.095, "R3", 0.20), (0.15, "R3", 0.15), (0.63, "R3", 0.17), (0.69, "R3", 0.22), (0.745, "R3", 0.14),
         (0.865, "R2", 0.075), (0.905, "R2", 0.06), (0.27, "R2", 0.065)]


def araucaria_mask(h, x0, ybase, height, soft):
    """Araucaria angustifolia: tall bare trunk; whorls of branches near the top rise and spread to dark tufts at
    their tips, outer tufts higher than inner ones, giving the cup-shaped (candelabra) crown"""
    m = np.zeros((h, W))
    px, top = x0 * W, ybase - height
    tw = max(1.0, height * h * 0.03)
    y0p, y1p = int((top + height * 0.10) * h), int(ybase * h)
    m[y0p:y1p, int(px - tw / 2): int(px + tw / 2) + 1] = 1
    rr = np.random.default_rng(int(x0 * 1e4))
    span = height * h * 0.55
    yy, xx = np.mgrid[0:h, 0:W]
    for whorl, wy in enumerate((0.13, 0.19, 0.25)):
        nb = (8, 7, 5)[whorl]
        for k in range(nb):
            s = (k + 0.5) / nb * 2 - 1                # -1 .. 1
            reach = span * (1.0 - 0.25 * whorl) * (0.85 + 0.2 * rr.random())
            tipx = px + s * reach
            tipy = (top + height * (0.01 + 0.06 * whorl + 0.10 * (1 - abs(s)) ** 1.3)) * h
            basey = (top + height * wy) * h
            for u in np.linspace(0, 1, 50):
                bx = px + (tipx - px) * u
                by = basey + (tipy - basey) * (u ** 0.55)
                r_ = max(1.0, tw * 0.3 * (1 - 0.5 * u))
                x_, y_ = int(bx), int(by)
                m[max(0, y_ - int(r_)):y_ + int(r_) + 1, max(0, x_ - int(r_)):x_ + int(r_) + 1] = 1
            cw, ch = span * 0.11, height * h * 0.035
            for j in range(6):
                cx = tipx + rr.normal(0, cw * 0.45); cy = tipy + rr.normal(0, ch * 0.35)
                e = ((xx - cx) / cw) ** 2 + ((yy - cy) / ch) ** 2 <= 1
                m[e] = 1
    return ndi.gaussian_filter(m, soft)


def scene(h, real):
    yy = np.linspace(0, 1, h)[:, None] * np.ones((1, W))
    xx = np.ones((h, 1)) * X[None, :]
    P = dict(  # palettes: realistic / watercolour (cream, pale gold, low-saturation warm tones)
        top=([0.47, 0.64, 0.84], [0.90, 0.86, 0.76]), hor=([0.98, 0.88, 0.72], [0.99, 0.94, 0.82]),
        r1=([0.60, 0.67, 0.76], [0.84, 0.82, 0.76]), r2=([0.43, 0.52, 0.49], [0.76, 0.73, 0.62]),
        r3=([0.63, 0.58, 0.36], [0.86, 0.75, 0.52]), rf=([0.52, 0.46, 0.27], [0.78, 0.66, 0.44]),
        tree_near=([0.12, 0.18, 0.12], [0.40, 0.35, 0.25]), tree_far=([0.32, 0.39, 0.37], [0.68, 0.64, 0.53]),
        burn=([0.27, 0.22, 0.17], [0.70, 0.60, 0.46]), fire=([1.0, 0.45, 0.10], [0.95, 0.58, 0.32]),
        smoke=([0.62, 0.60, 0.58], [0.82, 0.77, 0.68]), mist=([0.96, 0.94, 0.88], [0.98, 0.95, 0.88]))
    c = {k: np.array(v[0] if real else v[1]) for k, v in P.items()}
    soft = 0.7 if real else 2.2
    img = np.zeros((h, W, 3))
    t = np.clip(yy / 0.56, 0, 1)[..., None]
    img[:] = c["top"] * (1 - t) + c["hor"] * t
    sun = (0.19, 0.25)
    d = np.sqrt(((xx - sun[0]) * W / h) ** 2 + (yy - sun[1]) ** 2)
    glow = np.exp(-(d / (0.18 if real else 0.24)) ** 2)[..., None]
    img = img * (1 - 0.6 * glow) + np.array([1.0, 0.95, 0.80]) * 0.6 * glow
    disc = ndi.gaussian_filter((d < 0.034).astype(float), 1.0 if real else 3.5)[..., None]
    img = img * (1 - disc) + np.array([1.0, 0.98, 0.90]) * disc

    def lay(mask, col, alpha=1.0):
        nonlocal img
        m = np.clip(mask, 0, 1)[..., None] * alpha
        img = img * (1 - m) + col * m

    def land(r):
        return ndi.gaussian_filter((yy > r[None, :]).astype(float), soft)

    lay(land(R1), c["r1"], 0.95 if real else 0.85)
    lay(np.exp(-((yy - 0.49) / 0.03) ** 2), c["mist"], 0.45 if real else 0.7)
    lay(land(R2), c["r2"], 0.97 if real else 0.9)
    lay(np.exp(-((yy - 0.585) / 0.028) ** 2), c["mist"], 0.35 if real else 0.6)
    # mid hill: winter grassland, greener in hollows
    tex = noise2(h, W, (h * 0.025, W * 0.02), 5)[..., None]
    col3 = c["r3"] * (1 + (0.07 if real else 0.05) * tex)
    if real:
        green = np.clip(noise2(h, W, (h * 0.05, W * 0.06), 6) - 0.4, 0, 1)[..., None]
        col3 = col3 * (1 - 0.45 * green) + np.array([0.43, 0.50, 0.29]) * 0.45 * green
        col3 = col3 * (1 + 0.03 * noise2(h, W, (0.5, 4), 7)[..., None])
    lay(land(R3), col3)
    # burned band behind (below) an irregular fire front, flames with a yellow core, glow
    fy = R3 + 0.045 + 0.010 * np.sin(2 * np.pi * X * 9 + 1.0)
    inside = (xx > FX0) & (xx < FX1)
    taper = np.clip((xx - FX0) / 0.025, 0, 1) * np.clip((FX1 - xx) / 0.03, 0, 1)
    depth = 0.055 + 0.012 * noise2(1, W, 25, 8)[0][None, :]
    burned = (yy > fy[None, :]) & (yy < fy[None, :] + depth)
    burned = ndi.gaussian_filter(burned.astype(float), 3 if real else 6) * taper
    lay(burned, c["burn"], 0.70 if real else 0.40)
    tongues = np.clip(noise2(h, W, (0.7, 1.6), 13), 0, None) ** 1.3
    flames = (np.exp(-((yy - fy[None, :]) / 0.0045) ** 2) +
              0.8 * np.exp(-((yy - (fy[None, :] - 0.010)) / 0.010) ** 2) * tongues) * taper
    flames = ndi.gaussian_filter(np.clip(flames, 0, 1), 0.6 if real else 2.5)
    glowf = ndi.gaussian_filter(flames, 14)
    lay(glowf / (glowf.max() + 1e-9), np.array([1.0, 0.70, 0.38]), 0.40 if real else 0.35)
    lay(flames, c["fire"], 1.0 if real else 0.9)
    core = ndi.gaussian_filter(np.exp(-((yy - fy[None, :]) / 0.0025) ** 2) * taper, 0.5)
    lay(core, np.array([1.0, 0.85, 0.45]) if real else np.array([0.99, 0.86, 0.62]), 0.8)
    # smoke: from the whole front, rising and drifting right with the wind, widening and thinning
    plume = np.zeros((h, W))
    for k, sx_ in enumerate(np.linspace(FX0 + 0.02, FX1 - 0.02, 7)):
        sy_ = float(np.interp(sx_, X, fy))
        dx = xx - sx_
        hgt = 0.17 * (1 - np.exp(-np.clip(dx, 0, None) / 0.05)) + 0.13 * np.clip(dx, 0, None)
        width = 0.018 + 0.11 * np.clip(dx, 0, None)
        p = np.exp(-((yy - (sy_ - 0.01 - hgt)) / width) ** 2) * (dx > -0.005) * np.clip(1 - dx / 0.7, 0, 1)
        plume = np.maximum(plume, p)
    plume *= np.clip(0.7 + 0.45 * noise2(h, W, (h * 0.018, W * 0.012), 9), 0, 1.3)
    plume = ndi.gaussian_filter(np.clip(plume, 0, 1), 2 if real else 6)
    lay(plume, c["smoke"], 0.80 if real else 0.7)
    for x0, rn, ht in TREES:
        rr_ = R3 if rn == "R3" else R2
        yb = float(np.interp(x0, X, rr_)) + 0.012
        m = araucaria_mask(h, x0, yb, ht, 0.6 if real else 2.0)
        lay(m, c["tree_far"] if rn == "R2" else c["tree_near"], 1.0 if real else 0.85)
    # foreground slope with grass
    texf = noise2(h, W, (h * 0.012, W * 0.006), 10)[..., None]
    colf = c["rf"] * (1 + (0.10 if real else 0.05) * texf)
    colf = colf * (1 + (0.06 if real else 0.05) * noise2(h, W, (2.0, 0.5) if real else (4.0, 1.2), 11)[..., None])
    lay(land(RF), colf)
    lay(np.exp(-((yy - 0.79) / 0.035) ** 2) * np.clip(0.7 + 0.4 * noise2(h, W, (h * 0.03, W * 0.05), 12), 0, 1),
        c["mist"], 0.35 if real else 0.6)
    return np.clip(img, 0, 1)


def watercolour(img):
    h = img.shape[0]
    lum = img.mean(axis=2)
    edges = np.clip(lum - ndi.gaussian_filter(lum, 4), -1, 0)          # pigment pools on the darker side of edges
    img = ndi.gaussian_filter(img, (1.0, 1.0, 0))
    img = img + 0.9 * edges[..., None] * np.array([0.9, 0.85, 0.75])
    wash = noise2(h, W, (h * 0.06, W * 0.05), 21)[..., None]           # wet-in-wet blooms
    img = img * (1 + 0.02 * wash)
    paper = noise2(h, W, 0.9, 22)[..., None]
    fibres = noise2(h, W, (0.5, 7), 23)[..., None]
    img = img * (1 + 0.006 * paper + 0.006 * fibres)
    bloom = ndi.gaussian_filter(np.clip(img - 0.88, 0, 1), (20, 20, 0))  # soft backlight halation
    img = img + 0.7 * bloom
    return np.clip(0.9 * img + 0.1 * np.array([0.98, 0.94, 0.85]), 0, 1)


def realistic(img):
    h = img.shape[0]
    img = img * (1 + 0.005 * noise2(h, W, 0.5, 31)[..., None])
    vign = 1 - 0.08 * ((np.linspace(-1, 1, W)[None, :]) ** 2)[..., None]
    return np.clip(img * vign, 0, 1)


top = realistic(scene(HH, True))
bot = watercolour(scene(H - HH, False))
img = np.concatenate([top, bot], axis=0)
yy = np.arange(H)[:, None]
wisps = noise2(H, W, (10, 140), 41)
mist = np.clip(1.25 * np.exp(-((yy - HH) / 95.0) ** 2) * (0.9 + 0.12 * wisps), 0, 1)[..., None]
img = img * (1 - mist) + np.array([0.97, 0.94, 0.86]) * mist
Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(sys.argv[1], dpi=(600, 600))
print("saved", sys.argv[1], img.shape)
