"""Ray-traced Saturn: oblate globe, measured ring profile, ring shadow on the globe and globe shadow on the rings.
Textures: Solar System Scope (CC BY 4.0). usage: python render_saturn.py SATURN_4K.jpg RING_PROFILE.png OUTDIR
"""
import sys
import numpy as np
from PIL import Image
from noise import smooth

tex = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float) / 255
prof = np.asarray(Image.open(sys.argv[2]).convert("RGBA"))[0].astype(float) / 255
OUT = sys.argv[3]
EQ, F = 60268.0, .902
R0, R1 = 74500 / EQ, 140220 / EQ
W, H, S, SS = 1600, 860, 292, 3            # px, px per equatorial radius, supersampling
B, ROLL = np.radians(17.5), np.radians(-13)
sun = np.array([-.80, .36, .52]); sun /= np.linalg.norm(sun)   # view space: x right, y up, z to viewer


def rot(v):  # view -> Saturn frame (z = spin axis)
    x, y, z = v[..., 0], v[..., 1], v[..., 2]
    x, y = np.cos(ROLL) * x + np.sin(ROLL) * y, -np.sin(ROLL) * x + np.cos(ROLL) * y
    return np.stack([x, np.sin(B) * y - np.cos(B) * z, np.cos(B) * y + np.sin(B) * z], -1)


def ring(r):
    u = (r - R0) / (R1 - R0)
    i = np.clip(u * (len(prof) - 1), 0, len(prof) - 1).astype(int)
    inside = (u >= 0) & (u <= 1)
    return prof[i, :3], prof[i, 3] * inside


L = rot(sun)
y, x = np.mgrid[0:H * SS, 0:W * SS].astype(np.float32)
o = rot(np.stack([(x + .5 - W * SS / 2) / (S * SS), (H * SS / 2 - y - .5) / (S * SS), np.full_like(x, 10)], -1).astype(np.float32))
d = rot(np.array([0, 0, -1.]))
k = np.array([1, 1, 1 / F])


def sphere(o, d):
    a, b = o * k, d * k
    A, Bq, C = (b * b).sum(-1), (a * b).sum(-1), (a * a).sum(-1) - 1
    disc = Bq * Bq - A * C
    return disc > 0, (-Bq - np.sqrt(np.clip(disc, 0, None))) / A, (-Bq + np.sqrt(np.clip(disc, 0, None))) / A


hit, t, _ = sphere(o, d)
p = o + t[..., None] * d
n = p * k * k
n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
lat = np.arcsin(np.clip(p[..., 2] / F, -1, 1))
lon = np.arctan2(p[..., 1], p[..., 0])
v = np.clip((.5 - lat / np.pi) * tex.shape[0], 0, tex.shape[0] - 1).astype(int)
u = ((lon / (2 * np.pi) + .5) * tex.shape[1]).astype(int) % tex.shape[1]
c = tex[v, u] ** 2.7 * np.array([1.10, .95, .74])
ndl = (n * L).sum(-1)
lit = smooth(-.05, .30, ndl) * np.clip(ndl + .12, 0, 1) ** .75
# ring shadow on globe: follow the sunward ray to the ring plane
ts = -p[..., 2] / L[2]
sh = p + ts[..., None] * L
_, op = ring(np.hypot(sh[..., 0], sh[..., 1]))
lit = lit * (1 - .90 * op * (ts > 0))
mu = np.clip(-(n * d).sum(-1), 0, 1)
globe = c * lit[..., None] * 1.75 * (.35 + .65 * mu[..., None] ** .5)
globe += np.array([.55, .47, .34]) * (1 - mu[..., None]) ** 3.2 * smooth(-.15, .5, ndl)[..., None] * .55     # limb haze
globe += c * .012

tr = -o[..., 2] / d[2]
q = o + tr[..., None] * d
r = np.hypot(q[..., 0], q[..., 1])
rc, ra = ring(r)
hs, _, far = sphere(q, L)
soft = np.zeros_like(r)                       # penumbra: three slightly different suns
for e in (-.006, 0, .006):
    h2, _, f2 = sphere(q, L + np.array([e, -e, e]))
    soft += (h2 & (f2 > 0)) / 3
phase = .80 + .20 * np.clip((q * L).sum(-1) / (r + 1e-6), -1, 1)
ringc = rc ** 1.5 * np.array([1.06, .97, .83]) * (1.28 * phase * (1 - .975 * soft))[..., None]
a = np.clip(ra * 1.05, 0, 1)
front = tr < np.where(hit, t, 1e9)
rgb, al = np.where(hit[..., None], globe, 0), hit.astype(float)
f = (a * front)[..., None]
rgb = np.where(front[..., None], ringc * f + rgb * (1 - f), rgb)
back = (~front) | (~hit)
al = np.where(hit, 1, a)
rgb = np.clip(rgb, 0, None)
rgb = 1 - np.exp(-1.55 * rgb)
rgb = rgb ** (1 / 2.2)
img = np.dstack([rgb * np.where(al > 0, 1, 0)[..., None], al])
pm = img.copy(); pm[..., :3] *= pm[..., 3:]                # premultiplied downsample
pm[..., :3] = np.where(hit[..., None], rgb, rgb * 1)       # ring colour is already weighted by opacity
pm = pm.reshape(H, SS, W, SS, 4).mean((1, 3))
A = pm[..., 3:]
flat = pm[..., :3] / np.maximum(A, 1e-3)
Image.fromarray((np.clip(np.dstack([flat, A]), 0, 1) * 255).astype(np.uint8), "RGBA").save(f"{OUT}/saturn.png")
Image.open(f"{OUT}/saturn.png").save(f"{OUT}/saturn.webp", quality=80, alpha_quality=90, method=6)
