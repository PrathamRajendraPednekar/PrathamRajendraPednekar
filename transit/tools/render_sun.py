"""Procedural Sun. Convection cells live on a sphere, so they foreshorten properly at the limb.
Each frame moves every cell a little around a closed path: cross-fading them boils without a seam.

usage: python render_sun.py hero|finale OUTDIR
"""
import sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from noise import fbm, ramp, smooth, vnoise

SHOTS = {  # canvas px, disc centre and radius px, cell size px, frames, spots (px x, y, umbra px), prominences (angle deg, half width, height)
    "hero": dict(w=932, h=756, c=(661.5, 675), R=634.5, cell=5.4, n=6,
                 spots=[(510, 470, 15), (545, 492, 8), (740, 560, 11)], proms=[(147, 6.0, .075), (103, 3.6, .045)]),
    "finale": dict(w=1500, h=440, c=(750, 2070), R=1950, cell=7.2, n=4,
                   spots=[(1010, 300, 19), (1062, 318, 10)], proms=[(104, 2.3, .030), (79, 1.5, .018)]),
}
RAMP = [(0, "#0c0201"), (.16, "#4a1002"), (.34, "#a43406"), (.52, "#e06a14"), (.70, "#fba63c"), (.88, "#ffd486"), (1.05, "#fff1cf"), (1.3, "#fffaf0")]


def frame(a):
    shot, k, out = a
    s = SHOTS[shot]
    w, h, (cx, cy), R = s["w"], s["h"], s["c"], s["R"]
    ph = 2 * np.pi * k / s["n"]
    y, x = np.mgrid[0:h, 0:w].astype(float)
    X, Y = (x + .5 - cx) / R, (cy - y - .5) / R
    rho = np.hypot(X, Y)
    disc = rho < 1
    mu = np.sqrt(np.clip(1 - rho ** 2, 0, 1))
    P = np.stack([X, Y, mu], -1)[disc]

    rng = np.random.default_rng(7)
    n = int(4 * np.pi * (R / s["cell"]) ** 2)
    i = np.arange(n) + .5
    phi, z = np.pi * (1 + 5 ** .5) * i, 1 - 2 * i / n
    q = np.stack([np.cos(phi) * np.sqrt(1 - z * z), z, np.sin(phi) * np.sqrt(1 - z * z)], -1)
    q += rng.normal(0, .42 * s["cell"] / R, q.shape)
    pa, br, wob = rng.uniform(0, 6.283, n), rng.uniform(0, 1, n), rng.normal(0, 1, (n, 3))
    q += .20 * s["cell"] / R * wob * np.cos(ph + pa)[:, None]
    pad = 4 * s["cell"] / R
    keep = (q[:, 2] > -.08) & (q[:, 0] > X.min() - pad) & (q[:, 0] < X.max() + pad) & (q[:, 1] > Y.min() - pad) & (q[:, 1] < Y.max() + pad)
    q, pa, br = q[keep], pa[keep], br[keep]

    turn = np.array([np.cos(ph), np.sin(ph), 0])
    f = R / s["cell"]
    warp = np.stack([vnoise(P * f * .55 + 3.1 * j + .25 * turn, j) for j in range(3)], -1) - .5
    d, idx = cKDTree(q).query(P + warp * 1.1 / f, k=2)
    lane = smooth(-.10, .80, (d[:, 1] - d[:, 0]) * f)
    life = .5 + .5 * np.sin(ph + pa[idx[:, 0]])
    gran = .66 + .36 * lane + .20 * lane * (br[idx[:, 0]] - .5) + .07 * lane * life
    meso = fbm(P * f * .16 + .2 * turn, 3, 90)

    big = fbm(P * 7 + .12 * turn, 5, 20)
    w2 = np.stack([fbm(P * 9 + 5 * j, 3, 30 + j) for j in range(3)], -1)
    thread = 1 - np.abs(2 * fbm(P * 13 + 2.6 * w2 + .10 * turn, 4, 40) - 1)
    I = gran * (.60 + .95 * (big - .5) + .55 * (meso - .5) + .26 * smooth(.80, 1, thread)) + .05
    I -= .22 * smooth(.50, .36, big) * smooth(.84, .98, thread)
    m = mu[disc]
    I *= .26 + .90 * m ** .60

    for sx, sy, ru in s["spots"]:
        a_, b_ = (sx - cx) / R, (cy - sy) / R
        c = np.array([a_, b_, np.sqrt(1 - a_ * a_ - b_ * b_)])
        v = P - c
        dist = np.linalg.norm(v, axis=1) * R / ru
        near = dist < 7
        vn, dn = v[near], dist[near]
        rr = dn * (1 + .75 * (vnoise(vn * R / ru * .9 + sx) - .5))
        fil = vnoise(vn / (np.linalg.norm(vn, axis=1, keepdims=True) + 1e-9) * 13 + dn[:, None] * .25, 3)
        pen, umb = 1 - smooth(1.7, 2.4, rr), 1 - smooth(.72, 1.08, rr)
        J = I[near]
        J = J * (1 + .16 * smooth(1.9, 2.8, rr) * (1 - smooth(3, 7, rr)))
        J = J * (1 - pen) + pen * (.26 + .34 * fil) * (.4 + .6 * m[near])
        I[near] = J * (1 - umb) + umb * .055

    rgb, alpha = np.zeros((h, w, 3)), np.zeros((h, w))
    rgb[disc] = ramp(I * 1.10, RAMP)
    alpha[disc] = 1

    # above the limb: spicule fringe and prominences, both emission (warm, never white)
    off = ~disc
    ang, ht = np.arctan2(Y, X)[off], (rho - 1)[off]
    pa_ = np.stack([ang * R / 5.5, ht * R / 26 + .3 * np.cos(ph), np.full_like(ht, .3 * np.sin(ph))], -1)
    fringe = np.exp(-ht * R / (2.2 + 6.5 * vnoise(pa_, 5) ** 2)) * .85
    glow = np.zeros_like(ht)
    for deg, hw, top in s["proms"]:
        u, v = (np.degrees(ang) - deg) / hw, ht / top
        # a hanging curtain: flat-topped arch, torn by turbulence, thinning with height
        q_ = np.stack([u * 2.2 + deg, v * 1.5, 0 * u], -1)
        bu, bv = (fbm(q_ + .16 * turn, 4, 60) - .5) * 1.1, (fbm(q_ + 9 + .16 * turn, 4, 64) - .5) * .8
        shape = np.abs(np.abs(u + bu) ** 2.4 + np.clip(v + bv, 0, None) ** 1.6 - .62)
        fila = fbm(np.stack([(u + .5 * bu) * 9 + deg, v * 2.2, 0 * u + .3], -1) + .16 * turn, 4, 70)
        glow += np.exp(-(shape / .26) ** 2) * (.10 + 1.0 * smooth(.38, .74, fila)) * smooth(1.5, .5, v) * smooth(1.5, 1.0, np.abs(u))
    e = np.clip(fringe + glow, 0, 1)
    rgb[off] = ramp(e * .72, RAMP) * .4 + np.array([255, 116, 34]) * .6 + 60 * e[:, None] * np.array([0, .9, .6])
    alpha[off] = e
    aa = np.clip((1 - rho) * R + .5, 0, 1)
    edge = np.abs((rho - 1) * R) < 1
    alpha[edge] = np.maximum(alpha[edge], aa[edge])
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8), "RGBA")
    im.save(f"{out}/{shot}_sun_{k}.webp", quality=58, alpha_quality=80, method=6)
    if k == 0:
        im.save(f"{out}/{shot}_sun_0.png")


def corona(shot, out):
    """Soft streamers, rendered small: the browser's upscaling is the blur we want."""
    s = SHOTS[shot]
    q = 4
    w, h, cx, cy, R = s["w"] // q + 60, s["h"] // q + 60, s["c"][0] / q + 60, s["c"][1] / q + 60, s["R"] / q
    y, x = np.mgrid[0:h, 0:w].astype(float)
    dx, dy = x - cx, cy - y
    ht, ang = np.clip(np.hypot(dx, dy) / R - 1, 0, None), np.arctan2(dy, dx)
    k = 1 if shot == "hero" else 3
    rays = fbm(np.stack([np.cos(ang) * 6 * k + 1.6 * ht * k, np.sin(ang) * 6 * k, ht * 3.5 * k], -1), 4, 80)
    a = .60 * np.exp(-ht * k / .045) + (.12 + .30 * smooth(.30, .85, rays)) * np.exp(-ht * k / .17)
    a = a * smooth(0, 52, x) * smooth(0, 40, y)
    a += np.random.default_rng(1).normal(0, .006, a.shape)
    col = np.array([255, 176, 96]) * np.ones((h, w, 1)) + np.clip(1 - ht * 9, 0, 1)[..., None] * np.array([0, 30, 60])
    Image.fromarray(np.dstack([np.clip(col, 0, 255), np.clip(a, 0, 1) * 255]).astype(np.uint8), "RGBA").save(f"{out}/{shot}_corona.webp", quality=82, method=6)


if __name__ == "__main__":
    shot, out = sys.argv[1:]
    corona(shot, out)
    with Pool(6) as p:
        p.map(frame, [(shot, k, out) for k in range(SHOTS[shot]["n"])])
