import numpy as np


def vnoise(p, seed=0):
    """Smooth 3D value noise in [0,1]; p has shape (..., 3)."""
    i = np.floor(p).astype(np.int64)
    f = p - i
    u = f * f * f * (f * (f * 6 - 15) + 10)
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = ((i[..., 0] + dx) * 374761393 + (i[..., 1] + dy) * 668265263 + (i[..., 2] + dz) * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
                h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
                h = ((h ^ (h >> 16)) & 0xFFFFFF) / 0xFFFFFF
                w = (u[..., 0] if dx else 1 - u[..., 0]) * (u[..., 1] if dy else 1 - u[..., 1]) * (u[..., 2] if dz else 1 - u[..., 2])
                out = out + w * h
    return out


def fbm(p, octaves=4, seed=0):
    a, s, t = 0.5, 0.0, 0.0
    for o in range(octaves):
        s, t = s + a * vnoise(p, seed + o), t + a
        p, a = p * 2.03 + 11.7, a / 2
    return s / t


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ramp(x, stops):
    xs = [s[0] for s in stops]
    c = np.array([[int(s[1][i:i + 2], 16) for i in (1, 3, 5)] for s in stops], float)
    return np.stack([np.interp(x, xs, c[:, k]) for k in range(3)], -1)


def save_loop(frames, path, fps, quality):
    """Animated WebP with rounded corners. Every frame is encoded whole: partial frames leave blocky ghosts."""
    from PIL import Image, ImageDraw
    w, h = frames[0].size
    m = Image.new("L", (w * 4, h * 4), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), 30, fill=255)
    m = m.resize((w, h), Image.LANCZOS)
    out = [f.convert("RGBA") for f in frames]
    for f in out:
        f.putalpha(m)
    ms = [round((i + 1) * 1000 / fps) - round(i * 1000 / fps) for i in range(len(out))]
    out[0].save(path, save_all=True, append_images=out[1:], duration=ms, loop=0, quality=quality, alpha_quality=100, method=4, kmin=0, kmax=1)
    return out
