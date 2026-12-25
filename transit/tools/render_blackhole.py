"""Light bent by a Schwarzschild black hole. Every pixel's ray is integrated through curved space once
(d2x/dl2 = -3 M h^2 x / r^5); the disc then turns at Keplerian speed with Doppler beaming.

usage: python render_blackhole.py OUTDIR [frames]
"""
import sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from noise import fbm, ramp, smooth, vnoise

W, H, SS = 900, 460, 1.5
w, h = int(W * SS), int(H * SS)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 96
CAM, TILT, ROLL, HALF = 30.0, np.radians(8.5), np.radians(-7), .60
IN, OUT_R, T = 5.6, 15.5, 200.0
RAMP = [(0, "#000000"), (.10, "#1c0702"), (.28, "#6b2207"), (.48, "#c85f17"), (.68, "#f6a94a"), (.86, "#ffdda0"), (1.0, "#fff6e2"), (1.3, "#fffdf8")]


def trace(rows):
    y, x = np.mgrid[rows[0]:rows[1], 0:w].astype(np.float64)
    X, Y = ((x + .5) / w - .5) * 2 * HALF, (.5 - (y + .5) / h) * 2 * HALF * h / w
    X, Y = X * np.cos(ROLL) - Y * np.sin(ROLL), X * np.sin(ROLL) + Y * np.cos(ROLL)
    fwd, up = np.array([-np.cos(TILT), 0, -np.sin(TILT)]), np.array([-np.sin(TILT), 0, np.cos(TILT)])
    v = fwd + X[..., None] * np.array([0, 1., 0]) + (Y - .005)[..., None] * up
    v = (v / np.linalg.norm(v, axis=-1, keepdims=True)).reshape(-1, 3)
    p = np.zeros_like(v) - fwd * CAM
    hv = np.cross(p, v)
    h2 = (hv ** 2).sum(-1)
    n = len(p)
    hits = np.full((3, n, 2), np.nan)
    count, state = np.zeros(n, int), np.zeros(n, int)       # 1 escaped, 2 captured
    live = np.arange(n)
    for _ in range(520):
        P, V, H2 = p[live], v[live], h2[live]
        r = np.linalg.norm(P, axis=1)
        dl = np.clip(.075 * r, .03, 1.2)[:, None]
        acc = lambda q: -3 * H2[:, None] * q / (np.linalg.norm(q, axis=1)[:, None] ** 5)
        Vm = V + acc(P) * dl / 2
        P2 = P + Vm * dl
        V2 = Vm + acc(P2) * dl / 2
        cross = np.where(P[:, 2] * P2[:, 2] < 0)[0]
        if len(cross):
            s = (P[cross, 2] / (P[cross, 2] - P2[cross, 2]))[:, None]
            q = P[cross] + s * (P2[cross] - P[cross])
            rr = np.hypot(q[:, 0], q[:, 1])
            ok = (rr > IN * .95) & (rr < OUT_R) & (count[live[cross]] < 3)
            g = live[cross][ok]
            hits[count[g], g, 0], hits[count[g], g, 1] = rr[ok], np.arctan2(q[ok, 1], q[ok, 0])
            count[g] += 1
        p[live], v[live] = P2, V2
        r2 = np.linalg.norm(P2, axis=1)
        out, cap = (r2 > 34) & ((P2 * V2).sum(1) > 0), r2 < 2.02
        state[live[out]], state[live[cap]] = 1, 2
        live = live[~(out | cap)]
        if not len(live):
            break
    return hits, hv[:, 2], v, state


def sky(d, state):
    """Star field and a faint dust band, looked up along each bent ray."""
    d = d / np.linalg.norm(d, axis=1, keepdims=True)
    rng = np.random.default_rng(12)
    mw, mh = 4096, 2048
    m = np.zeros((mh, mw, 3))
    z, a, b = rng.uniform(-1, 1, 9000), rng.uniform(0, mw, 9000), rng.uniform(.12, 1, 9000) ** 5
    r = np.clip((np.arccos(z) / np.pi * mh).astype(int), 0, mh - 1)
    tint = np.where(rng.random((9000, 1)) < .3, [[1, .82, .62]], [[.84, .92, 1]])
    np.add.at(m, (r, a.astype(int)), b[:, None] * tint * 6)
    m = gaussian_filter(m, (.55, .55, 0))
    v = np.clip(np.arccos(np.clip(d[:, 2], -1, 1)) / np.pi * mh, 0, mh - 1).astype(int)
    u = ((np.arctan2(d[:, 1], d[:, 0]) / (2 * np.pi) + 1) % 1 * mw).astype(int) % mw
    band = np.exp(-((d @ np.array([.12, .42, .9]) - .02) / .17) ** 2) * smooth(.40, .75, fbm(d * 4.5, 4, 5))
    c = m[v, u] + band[:, None] * np.array([.013, .011, .013])
    return c * (state == 1)[:, None] + np.array([.0011, .0015, .0030]) * (state == 1)[:, None]


def init(path):
    global D
    D = np.load(path)


def disc(k):
    f = k / N
    hits, hz = D["hits"], D["hz"]
    img, trans = np.zeros((w * h, 3)), np.ones(w * h)
    for o in range(3):
        idx = np.where(~np.isnan(hits[o, :, 0]))[0]
        r, ph = hits[o, idx, 0], hits[o, idx, 1]
        om = r ** -1.5
        tex = 0
        for q, wt in ((f, 1 - abs(2 * f - 1)), ((f + .5) % 1, abs(2 * f - 1))):
            a = ph - om * T * (q - .5)
            c, s = np.cos(a), np.sin(a)
            fine = vnoise(np.stack([r * 7.5, c * 3.2, s * 3.2], -1), 1) * .55 + vnoise(np.stack([r * 15, c * 6, s * 6], -1), 2) * .3
            clump = fbm(np.stack([r * 1.5, c * 2.2, s * 2.2], -1), 3, 3)
            tex = tex + wt * (fine + 1.15 * (clump - .28))
        tex = tex / np.sqrt((1 - abs(2 * f - 1)) ** 2 + (2 * f - 1) ** 2) * .82
        g = np.sqrt(1 - 3 / np.maximum(r, 3.4)) / (1 + om * hz[idx])
        edge = smooth(IN, IN + .7, r) * smooth(OUT_R, 8.5, r)
        e = np.clip(tex, 0, 2) * (r / 6) ** -1.35 * edge * (g / .80) ** 3.0
        img[idx] += (e * trans[idx])[:, None] * np.array([1, 1, 1])
        trans[idx] *= 1 - .86 * np.clip(edge * (.35 + tex), 0, 1)
    e = img[:, 0].reshape(h, w)
    glow = gaussian_filter(e, 5) * .16 + gaussian_filter(e, 26) * .20 + gaussian_filter(e, 80) * .12
    v = 1 - np.exp(-1.15 * (e + glow))
    rgb = ramp(v * 1.14, RAMP) / 255
    rgb = rgb + (np.clip(D["sky"] * trans[:, None], 0, 1) ** (1 / 2.2)).reshape(h, w, 3) * (1 - v[..., None])
    im = Image.fromarray((np.clip(rgb, 0, 1) * 255 + .5).astype(np.uint8))
    return np.asarray(im.resize((W, H), Image.LANCZOS))


if __name__ == "__main__":
    out = sys.argv[1]
    step = h // 24 + 1
    with Pool(4) as p:
        parts = p.map(trace, [(a, min(a + step, h)) for a in range(0, h, step)], chunksize=1)
    hits = np.concatenate([a[0] for a in parts], 1)
    state = np.concatenate([a[3] for a in parts])
    tmp = f"{out}/_bh.npz"
    np.savez(tmp, hits=hits, hz=np.concatenate([a[1] for a in parts]), sky=sky(np.concatenate([a[2] for a in parts]), state))
    with Pool(4, init, (tmp,)) as p:
        fr = [Image.fromarray(a) for a in p.imap(disc, range(N))]
    fr[0].save(f"{out}/blackhole.png")
    fr[0].save(f"{out}/blackhole-still.webp", quality=82, method=6)
    ms = [round((i + 1) * 1000 / 12) - round(i * 1000 / 12) for i in range(N)]
    fr[0].save(f"{out}/blackhole.webp", save_all=True, append_images=fr[1:], duration=ms, loop=0, quality=50, method=4, kmin=30, kmax=60)
