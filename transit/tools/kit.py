"""Shared vocabulary for every Transit graphic: colour, outlined type, stars, SVG shell. Stdlib only."""
import base64, json, math, pathlib, random, re

HERE = pathlib.Path(__file__).parent
ASSETS = HERE.parent / "assets"
G = json.loads((HERE / "glyphs.json").read_text(encoding="utf-8"))

# sRGB equivalents of the Beyond Myself OKLCH tokens
VOID, DEEP, RAISED = "#06080e", "#030408", "#0f121a"
HAIR, HAIR2 = "#2b2f38", "#4a4e59"
INK, MUTED, FAINT = "#f2ebdf", "#b6b0a6", "#8a8f9a"
CHAMP, CHAMP2, ION, SILVER = "#e6c792", "#b98d58", "#7bb8dd", "#c3c7ce"
TRACK = {"display": -30, "heading": -18, "label": 4, "body": 0}


def width(s, size, cut="body"):
    return sum(G[cut][c][0] + TRACK[cut] for c in s) * size / 1000


def text(s, x, y, size, cut="body", fill=INK, anchor="start", extra=""):
    """One <path> per string. y is the baseline."""
    k = size / 1000
    if anchor != "start":
        x -= width(s, size, cut) * (0.5 if anchor == "middle" else 1)
    d, pen = [], 0
    for c in s:
        adv, p = G[cut][c]
        if p:
            d.append(_shift(p, pen, k))
        pen += adv + TRACK[cut]
    return f'<path transform="translate({x:.1f} {y:.1f})" fill="{fill}" d="{"".join(d)}" {extra}/>'


def _n(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def _shift(p, dx, k):
    """Scale and offset an absolute M/L/H/V/Q/C/Z path, flipping y."""
    out, i, n = [], 0, len(p)
    while i < n:
        c = p[i]; i += 1
        j = i
        while j < n and not p[j].isalpha():
            j += 1
        nums = [float(v) for v in p[i:j].replace("-", " -").replace(",", " ").split()]
        i = j
        if c == "Z":
            out.append("Z")
        elif c == "H":
            out.append("H" + _n((nums[0] + dx) * k))
        elif c == "V":
            out.append("V" + _n(-nums[0] * k))
        else:
            out.append(c + " ".join(_n((v + dx) * k) if q % 2 == 0 else _n(-v * k) for q, v in enumerate(nums)))
    return "".join(out)


def lines(rows, x, y, size, lead, **kw):
    return "".join(text(r, x, y + i * lead, size, **kw) for i, r in enumerate(rows))


def data_uri(path):
    p = pathlib.Path(path)
    return f"data:image/{p.suffix[1:]};base64," + base64.b64encode(p.read_bytes()).decode()


def stars(w, h, n, seed, avoid=None):
    """Three depths: far dust is still, nearer stars drift further. A few twinkle."""
    r = random.Random(seed)
    out = []
    for depth, (share, lo, hi, op) in enumerate([(0.62, .35, .6, .45), (0.28, .55, .9, .7), (0.10, .9, 1.35, .95)]):
        g = []
        for i in range(int(n * share)):
            x, y = r.uniform(-20, w + 20), r.uniform(-14, h + 14)
            if avoid and avoid(x, y):
                continue
            col = r.choice([INK, INK, "#cfdcf2", "#f3d9b4"])
            tw = f' class="tw" style="animation-delay:-{r.uniform(0, 7):.1f}s"' if depth and r.random() < .35 else ""
            g.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r.uniform(lo, hi):.2f}" fill="{col}" opacity="{op * r.uniform(.5, 1):.2f}"{tw}/>')
        out.append(f'<g class="d{depth}">{"".join(g)}</g>')
    return "".join(out)


STAR_CSS = """
.d1{animation:dr1 40s ease-in-out infinite alternate}.d2{animation:dr2 40s ease-in-out infinite alternate}
@keyframes dr1{from{transform:translate(-3px,1px)}to{transform:translate(3px,-1px)}}
@keyframes dr2{from{transform:translate(-9px,3px)}to{transform:translate(9px,-3px)}}
.tw{animation:tw 7s ease-in-out infinite}@keyframes tw{0%,100%{fill-opacity:1}50%{fill-opacity:.35}}
"""
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}%s}"


def svg(w, h, label, body, css="", defs="", still="", bg=VOID, radius=10):
    style = f"<style>{css}{STILL % still}</style>"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">'
            f'<title>{label}</title>{style}<defs><clipPath id="frame"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>{defs}</defs>'
            f'<g clip-path="url(#frame)">' + (f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else "") + body + "</g></svg>")


def freeze(s):
    """A motionless twin. Browsers may not pass the reduced-motion setting into an SVG used as an image."""
    s = re.sub(r"@media \(prefers-reduced-motion:reduce\)\{(.*?)\}</style>", r"\1</style>", s, flags=re.S)
    s = re.sub(r'<image [^>]*class="s[1-9]"/>', "", s)              # one Sun frame is enough
    return re.sub(r"<animateMotion[^>]*/>", "", s)


def save(name, s):
    ASSETS.mkdir(exist_ok=True)
    for n, t in ((name, s), (name.replace(".svg", "-still.svg"), freeze(s))):
        (ASSETS / n).write_text(t, encoding="utf-8", newline="\n")
    print(f"{name}: {len(s) / 1024:.0f} KB")
