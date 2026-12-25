"""Jupiter turning once per loop, with five moons on closed orbits that cast real shadows on the clouds.
Texture: Solar System Scope (CC BY 4.0). usage: python render_jupiter.py JUPITER_2K.jpg OUTDIR [frames]
"""
import sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
from noise import smooth

W, H, SS, R = 900, 380, 2, 168.0
CX, CY = 590.0, 190.0
N = int(sys.argv[3]) if len(sys.argv) > 3 else 216
B = np.radians(4.0)
sun = np.array([-.70, .16, .70]); sun /= np.linalg.norm(sun)
# orbit radius (Jupiter radii), turns per loop, phase, size px, colour
MOONS = [(1.62, 2, .10, 5.2, (232, 206, 140)), (2.05, 1, .60, 4.6, (222, 214, 200)), (2.50, 1, .22, 7.4, (176, 160, 142)),
         (2.95, 1, .86, 6.6, (128, 118, 108)), (3.38, 1, .43, 4.0, (205, 190, 172))]


def moon_pos(m, f):
    a = 2 * np.pi * (m[1] * f + m[2])
    x, z = m[0] * np.sin(a), m[0] * np.cos(a)
    return np.array([x, -z * np.sin(B), z * np.cos(B)])


def init():
    global tex, base, geo
    t = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float) / 255
    tex = t ** 1.8
    rng = np.random.default_rng(4)
    base = np.zeros((H * SS, W * SS, 3)) + (np.array([6, 8, 14]) / 255) ** 2.2
    for _ in range(230):
        x, y, b = rng.integers(2, W * SS - 3), rng.integers(2, H * SS - 3), rng.uniform(.08, 1) ** 3
        base[y:y + 2, x:x + 2] += b * .75 * np.array([1, .95, .88])
    y, x = np.mgrid[0:H * SS, 0:W * SS]
    X, Y = ((x + .5) / SS - CX) / R, (CY - (y + .5) / SS) / R / .935
    rr = X * X + Y * Y
    disc = rr < 1
    Z = np.sqrt(np.clip(1 - rr, 0, 1))
    n = np.stack([X, Y, Z], -1)[disc]
    y2, z2 = np.cos(B) * n[:, 1] + np.sin(B) * n[:, 2], -np.sin(B) * n[:, 1] + np.cos(B) * n[:, 2]
    geo = disc, n, np.arcsin(np.clip(y2, -1, 1)), np.arctan2(n[:, 0], z2), np.sqrt(rr)


def sample(lat, lon):
    h, w = tex.shape[:2]
    v = np.clip((.5 - lat / np.pi) * h - .5, 0, h - 1.001)
    u = (lon / (2 * np.pi) % 1) * w
    i, j = v.astype(int), u.astype(int)
    fv, fu = (v - i)[:, None], (u - j)[:, None]
    j0, j1 = j % w, (j + 1) % w
    return (tex[i, j0] * (1 - fu) + tex[i, j1] * fu) * (1 - fv) + (tex[i + 1, j0] * (1 - fu) + tex[i + 1, j1] * fu) * fv


def frame(k):
    f = k / N
    disc, n, lat, lon, rho = geo
    img = base.copy()
    pos = [moon_pos(m, f) for m in MOONS]
    y, x = np.mgrid[0:H * SS, 0:W * SS]
    px, py = (x + .5) / SS, (y + .5) / SS

    def draw(m, p):
        mx, my = CX + p[0] * R, CY - p[1] * R
        x0, x1 = int(max(0, (mx - 14) * SS)), int(min(W * SS, (mx + 14) * SS))
        y0, y1 = int(max(0, (my - 14) * SS)), int(min(H * SS, (my + 14) * SS))
        if x0 >= x1 or y0 >= y1:
            return
        dx, dy = (px[y0:y1, x0:x1] - mx) / m[3], (my - py[y0:y1, x0:x1]) / m[3]
        q = dx * dx + dy * dy
        nz = np.sqrt(np.clip(1 - q, 0, 1))
        l = np.clip(dx * sun[0] + dy * sun[1] + nz * sun[2], 0, 1)
        # eclipse: a moon behind Jupiter, inside its shadow, goes dark
        s = p - sun * (p @ sun)
        ecl = 1 - smooth(1.04, .96, np.linalg.norm(s)) * (p @ sun < 0)
        a = np.clip((1 - np.sqrt(q)) * m[3] * SS / 2 + .5, 0, 1)[..., None]
        col = (np.array(m[4]) / 255) ** 2.2 * (l * 1.15 * ecl + .012)[..., None]
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - a) + col * a

    for m, p in zip(MOONS, pos):
        if p[2] < 0:
            draw(m, p)
    ndl = n @ sun
    lit = smooth(-.12, .42, ndl) * np.clip(ndl + .10, 0, 1) ** .7
    for m, p in zip(MOONS, pos):              # moon shadow: distance from the sun-moon axis
        if p @ sun > 0:
            v = n - p
            c = v - (v @ sun)[:, None] * sun
            dd = np.linalg.norm(c, axis=1) * R / m[3]
            lit = lit * (1 - .93 * smooth(1.25, .70, dd))
    c = sample(lat, lon - 2 * np.pi * f)
    mu = n[:, 2]
    c = c * (lit * 1.42 * (.42 + .58 * mu ** .55))[:, None] * np.array([1.06, .95, .80])
    c += np.array([.30, .24, .17]) * ((1 - mu) ** 3 * smooth(0, .6, ndl) * .30)[:, None]
    a = np.clip((1 - rho[disc]) * R * SS / 1.2, 0, 1)[:, None]
    img[disc] = img[disc] * (1 - a) + c * a
    for m, p in zip(MOONS, pos):
        if p[2] >= 0:
            draw(m, p)
    img = np.clip(img, 0, 1) ** (1 / 2.2)
    img = img.reshape(H, SS, W, SS, 3).mean((1, 3))
    return (img * 255 + .5).astype(np.uint8)


if __name__ == "__main__":
    out = sys.argv[2]
    with Pool(4, init) as p:
        fr = [Image.fromarray(a) for a in p.imap(frame, range(N), chunksize=6)]
    fr[N // 5].save(f"{out}/jupiter.png")
    fr[N // 5].save(f"{out}/jupiter-still.webp", quality=80, method=6)
    ms = [round((i + 1) * 80) - round(i * 80) for i in range(N)]
    fr[0].save(f"{out}/jupiter.webp", save_all=True, append_images=fr[1:], duration=ms, loop=0, quality=48, method=4, minimize_size=False, kmax=60, kmin=30)
