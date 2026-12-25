"""Hero, Saturn and finale. usage: python scenes.py RENDER_DIR"""
import math, random, sys
from kit import *

R = pathlib.Path(sys.argv[1])


def boil(prefix, n, x, y, w, h, seg):
    """Cross-fade n Sun frames. Each new frame fades in over an opaque one, so brightness never dips."""
    T = n * seg
    css, body = "", ""
    for k in range(n):
        body += f'<image href="{data_uri(R / f"{prefix}_sun_{k}.webp")}" x="{x}" y="{y}" width="{w}" height="{h}" class="s{k}"/>'
        if k:
            a, b, c = (k - 1) / n * 100, k / n * 100, (k + 1) / n * 100
            last = k == n - 1
            css += (f"@keyframes s{k}{{0%,{a:.2f}%{{opacity:0}}{b:.2f}%{{opacity:1}}" +
                    ("100%{opacity:0}}" if last else f"{c:.2f}%{{opacity:1}}{c + .01:.2f}%,100%{{opacity:0}}}}") +
                    f".s{k}{{animation:s{k} {T}s linear infinite;opacity:0}}")
    return css, body


# ---------------------------------------------------------------- transit photometry
CX, CY, SR, PR = 1000, 540, 470, 34            # Sun and world, in hero units
DX, DY, LX, LY = .9, -.436, 530, 360           # the chord
TRAVEL = 712


def flux():
    """Real transit light curve for this geometry: limb-darkened disc minus the occulted patch."""
    I = lambda rr: 0 if rr >= 1 else 1 - .62 * (1 - math.sqrt(1 - rr * rr))
    pts, m = [], 90
    grid = [((i + .5) / 9 - 1, (j + .5) / 9 - 1) for i in range(18) for j in range(18)]
    grid = [(a, b) for a, b in grid if a * a + b * b < 1]
    for i in range(m + 1):
        s = TRAVEL * i / m
        x, y = LX + DX * s - CX, LY + DY * s - CY
        pts.append(sum(I(math.hypot(x + a * PR, y + b * PR) / SR) for a, b in grid) / len(grid))
    return pts


def curve(x, y, w, h, T, on):
    f = flux()
    top = max(f)
    P = [(x + w * i / (len(f) - 1), y + h * v / top) for i, v in enumerate(f)]
    r = random.Random(3)
    dots = "".join(f'<circle cx="{x + w * t:.1f}" cy="{y + h * f[int(t * 90)] / top + r.gauss(0, 4.2):.1f}" r="1.9"/>' for t in [i / 75 for i in range(76)])
    line = "M" + "L".join(f"{a:.1f} {b:.1f}" for a, b in P)
    a, b = on
    css = (f".rv{{animation:rv {T}s linear infinite}}@keyframes rv{{0%{{transform:translateX(-{w + 8}px)}}{b * 100:.1f}%,100%{{transform:none}}}}"
           f".cv{{animation:cv {T}s linear infinite}}@keyframes cv{{0%,94%{{opacity:1}}98%,100%{{opacity:0}}}}")
    defs = f'<clipPath id="rv"><rect class="rv" x="{x - 4}" y="{y - 30}" width="{w + 8}" height="{h + 60}"/></clipPath>'
    body = (f'<path d="M{x} {y}H{x + w}" stroke="{HAIR2}" stroke-width="1" stroke-dasharray="2 6"/>'
            f'<g class="cv"><g clip-path="url(#rv)"><g fill="{FAINT}">{dots}</g><path d="{line}" fill="none" stroke="{CHAMP}" stroke-width="2.4" stroke-linejoin="round"/></g></g>')
    return css, defs, body


def world(r):
    """Night side of a world with air: black disc, thin refracted ring that only shows against the dark."""
    return (f'<circle r="{r * 1.16}" fill="url(#air)"/><circle r="{r}" fill="url(#night)"/>'
            f'<circle r="{r - .3}" fill="none" stroke="#ffcf8f" stroke-opacity=".75" stroke-width=".9"/>')


WORLD_DEFS = ('<radialGradient id="air"><stop offset=".84" stop-color="#ff9d4d" stop-opacity=".6"/><stop offset="1" stop-color="#ff9d4d" stop-opacity="0"/></radialGradient>'
              '<radialGradient id="night" cx=".62" cy=".62" r=".7"><stop offset="0" stop-color="#1a0e0a"/><stop offset=".55" stop-color="#0a0707"/><stop offset="1" stop-color="#050406"/></radialGradient>')


def hero(mobile):
    T, a, b = 30, 0, .84
    W, H = (640, 1010) if mobile else (1200, 600)
    sx, sy, k = (-505, 440, 1.0) if mobile else (0, 0, 1)
    scss, sun = boil("hero", 6, 510, 40, 690.4, 560, 1.7)
    tx, ty, cw = (40, 386, 330) if mobile else (56, 452, 372)
    ccss, cdefs, cbody = curve(tx, ty, cw, 74, T, (a, b))
    ex, ey = LX + DX * TRAVEL, LY + DY * TRAVEL
    css = STAR_CSS + scss + ccss + (
        f".w{{animation:w {T}s linear infinite}}@keyframes w{{0%{{transform:translate({LX}px,{LY}px);opacity:0}}2%{{opacity:1}}"
        f"{b * 100 - 1}%{{opacity:1}}{b * 100}%,100%{{transform:translate({ex:.0f}px,{ey:.0f}px);opacity:0}}}}"
        ".co{animation:co 11s ease-in-out infinite alternate}@keyframes co{from{opacity:.82}to{opacity:1}}"
        f".sh{{animation:sh {T}s linear infinite}}@keyframes sh{{0%,38%{{transform:translate({470 + sx}px,{690 + sy}px) rotate(-44deg) scale(.95);animation-timing-function:cubic-bezier(.2,.2,.5,1)}}"
        f"66%{{opacity:1}}72%,100%{{transform:translate({905 + sx}px,{-10 + sy}px) rotate(-52deg) scale(.22);opacity:0}}}}"
        ".w,.rv,.cv,.sh{animation-delay:-9s}")
    mid = TRAVEL * .47
    still = f".w{{transform:translate({LX + DX * mid:.0f}px,{LY + DY * mid:.0f}px)}}.sh{{opacity:0}}"
    if mobile:
        type_ = (text("Pratham", 36, 122, 104, "display") + text("Pednekar", 36, 222, 104, "display") +
                 lines(["Noise into signal.", "Signal into software."], 40, 290, 36, 45, cut="heading", fill=CHAMP))
    else:
        type_ = (text("Pratham", 52, 146, 108, "display") + text("Pednekar", 52, 250, 108, "display") +
                 lines(["Noise into signal.", "Signal into software."], 57, 318, 31, 41, cut="heading", fill=CHAMP))
    in_sun = lambda x, y: math.hypot(x - CX - sx, y - CY - sy) < SR + 26
    note = "" if mobile else text("a world crosses its star", tx, ty + 118, 19, "label", FAINT)
    body = (stars(W, H, 190, 5, in_sun) + f'<g transform="translate({sx} {sy})">'
            f'<image class="co" href="{data_uri(R / "hero_corona.webp")}" x="{510 - 60 * 4 / 1.35:.1f}" y="{40 - 60 * 4 / 1.35:.1f}" width="{(932 // 4 + 60) * 4 / 1.35:.1f}" height="{(756 // 4 + 60) * 4 / 1.35:.1f}"/>'
            f'{sun}<g class="w">{world(PR)}</g></g>'
            f'<g class="sh"><image href="{data_uri(R / "ship_side.webp")}" x="-75" y="-30" width="150" height="62"/></g>' + cbody + note + type_)
    save(f"hero{'-mobile' if mobile else ''}.svg", svg(W, H,
         "Pratham Pednekar. Noise into signal. Signal into software. A dark world crosses the face of the Sun while its light curve is recorded.",
         body, css, WORLD_DEFS + cdefs, still))


# ---------------------------------------------------------------- Saturn: five rings, five kinds of work
RINGS = [("D", "Analysis and BI", 1.18), ("C", "Machine learning", 1.38), ("B", "Generative AI", 1.74), ("A", "Software", 2.145), ("F", "Business judgement", 2.327)]


def saturn(mobile):
    W, H = (640, 760) if mobile else (1200, 520)
    k = .56 if mobile else .56                       # scale of the 1600x860 render
    cx, cy = (330, 235) if mobile else (822, 262)
    S, B, roll = 292 * k, math.sin(math.radians(17.5)), 13
    T = 25
    x0, y0 = cx - 800 * k, cy - 430 * k
    img = f'<image href="{data_uri(R / "saturn.webp")}" x="{x0:.1f}" y="{y0:.1f}" width="{1600 * k:.0f}" height="{860 * k:.0f}"/>'
    # everything in ring space: ellipse coordinates, rolled; the globe hides the far half
    css, late, rings, key = STAR_CSS, "", "", ""
    for i, (id_, name, r) in enumerate(RINGS):
        rx, ry = r * S, r * S * B
        d = f"M{-rx:.1f} 0A{rx:.1f} {ry:.1f} 0 0 1 {rx:.1f} 0A{rx:.1f} {ry:.1f} 0 0 1 {-rx:.1f} 0"
        rings += f'<path class="r r{i}" d="{d}" fill="none" stroke="{CHAMP}" stroke-width="{[7, 15, 30, 17, 3][i] * k / .7:.1f}"/>'
        late += f".r{i},.k{i}{{animation-delay:{i * T / 5 - T:.1f}s}}"
        if mobile:
            tx, ty = 40, 500 + i * 50
            key += f'<g class="k k{i}">{text(id_, tx, ty, 34, "display", CHAMP)}{text(name, tx + 52, ty, 28, "heading", INK)}</g>'
        else:
            tx, ty = 56, 224 + i * 48
            key += f'<g class="k k{i}">{text(id_, tx, ty, 32, "display", CHAMP)}{text(name, tx + 46, ty, 23, "heading", INK)}</g>'
    css += (f".r{{opacity:0;animation:r {T}s ease-in-out infinite}}@keyframes r{{0%{{opacity:0}}5%,16%{{opacity:.42}}22%,100%{{opacity:0}}}}"
            f".k{{opacity:.62;animation:k {T}s ease-in-out infinite}}@keyframes k{{0%{{opacity:.62}}5%,16%{{opacity:1}}22%,100%{{opacity:.62}}}}")
    css += late
    # ring grains and two shepherding moons: CSS keyframes sampled from Kepler ellipses
    rnd, grains = random.Random(8), ""
    for i in range(34):
        r = rnd.choice([rnd.uniform(1.55, 1.93), rnd.uniform(2.05, 2.25)])
        rx, ry = r * S, r * S * B
        dur = 34 * (r / 1.24) ** 1.5
        grains += (f'<circle r="{rnd.uniform(.7, 1.5):.1f}" fill="#fff3dc" class="gr" opacity="{rnd.uniform(.35, .9):.2f}"><animateMotion dur="{dur:.0f}s" begin="-{rnd.uniform(0, dur):.0f}s" repeatCount="indefinite" '
                   f'path="M{-rx:.0f} 0A{rx:.0f} {ry:.0f} 0 0 0 {rx:.0f} 0A{rx:.0f} {ry:.0f} 0 0 0 {-rx:.0f} 0"/></circle>')
    # mask: hide far-side marks behind the globe, and everything inside the globe's shadow on the rings
    globe = f'<g transform="rotate({roll})"><ellipse rx="{S:.1f}" ry="{S * .915:.1f}" fill="#000"/><rect x="{-3 * S:.0f}" y="0" width="{6 * S:.0f}" height="{2 * S:.0f}" fill="#fff"/></g>'
    shade = f'<path d="M{S * .55:.0f} {-S * .62:.0f}L{S * 2.6:.0f} {-S * .30:.0f}L{S * 2.6:.0f} {S * .42:.0f}L{S * .9:.0f} {S * .40:.0f}Z" fill="#000"/>'
    defs = f'<mask id="far" maskUnits="userSpaceOnUse" x="{-3 * S:.0f}" y="{-3 * S:.0f}" width="{6 * S:.0f}" height="{6 * S:.0f}"><rect x="{-3 * S:.0f}" y="{-3 * S:.0f}" width="{6 * S:.0f}" height="{6 * S:.0f}" fill="#fff"/>{globe}{shade}</mask>'
    marks = f'<g transform="translate({cx} {cy})"><g mask="url(#far)"><g transform="rotate({roll})" style="mix-blend-mode:screen">{rings}{grains}</g></g></g>'
    # a small moon crossing in front, on a wider, slightly inclined orbit
    mr = 2.62 * S
    moon = lambda path, cls: f'<g transform="translate({cx} {cy}) rotate({roll - 2})"><circle class="mo" r="{5.2 * k / .7:.1f}" fill="url(#mn)"><animateMotion dur="60s" begin="-6s" repeatCount="indefinite" path="{path}"/></circle></g>'
    orbit = f"M{-mr:.0f} 0A{mr:.0f} {mr * B:.0f} 0 0 0 {mr:.0f} 0A{mr:.0f} {mr * B:.0f} 0 0 0 {-mr:.0f} 0"
    defs += f'<radialGradient id="mn" cx=".25" cy=".35" r=".8"><stop offset="0" stop-color="#e9dfcd"/><stop offset=".5" stop-color="#8d8374"/><stop offset="1" stop-color="#0b0a0b"/></radialGradient>'
    defs += f'<clipPath id="near"><rect x="{-3 * S:.0f}" y="0" width="{6 * S:.0f}" height="{2 * S:.0f}"/></clipPath>'
    behind, infront = moon(orbit, ""), f'<g transform="translate({cx} {cy}) rotate({roll - 2})"><g clip-path="url(#near)"><circle class="mo" r="{5.2 * k / .7:.1f}" fill="url(#mn)"><animateMotion dur="60s" begin="-6s" repeatCount="indefinite" path="{orbit}"/></circle></g></g>'
    if mobile:
        head = text("Five rings,", 36, 62, 44, "display") + text("five kinds of work", 36, 110, 44, "display")
        body = stars(W, H, 130, 21) + f'<g transform="translate(0 70)">{behind}{img}{marks}{infront}</g>' + head + key
    else:
        head = text("Five rings,", 54, 100, 42, "display") + text("five kinds of work", 54, 148, 42, "display")
        body = stars(W, H, 170, 21) + behind + img + marks + infront + head + key
    save(f"saturn{'-mobile' if mobile else ''}.svg", svg(W, H, "Saturn, each ring a kind of work: D analysis and BI, C machine learning, B generative AI, A software, F business judgement.", body, css, defs, ".r{opacity:0}.k{opacity:1}.gr,.mo{display:none}"))


# ---------------------------------------------------------------- last contact
def finale(mobile):
    T = 24
    W, H = (640, 760) if mobile else (1200, 560)
    # Sun render is 1500x440 with the limb crest at y=120
    k = .8
    ox, oy = (320 - 750 * k, 430) if mobile else (0, 226)
    scss, sun = boil("finale", 4, ox, oy, 1500 * k, 440 * k, 2.2)
    cw, ch = (1500 // 4 + 60) * 4 * k, (440 // 4 + 60) * 4 * k
    crest = oy + 120 * k
    x1, y1, x2, y2 = (150, crest + 96, 660, crest - 190) if mobile else (400, crest + 128, 1236, crest - 158)
    css = STAR_CSS + scss + (
        f".w{{animation:w {T}s linear infinite}}@keyframes w{{0%{{transform:translate({x1}px,{y1}px);opacity:0}}5%{{opacity:1}}72%{{opacity:1}}76%,100%{{transform:translate({x2}px,{y2:.0f}px);opacity:0}}}}"
        f".li{{animation:li {T}s cubic-bezier(.4,0,.2,1) infinite}}@keyframes li{{0%,40%{{opacity:.55}}66%,90%{{opacity:1}}100%{{opacity:.55}}}}"
        f".sg{{animation:sg {T}s cubic-bezier(.4,0,.2,1) infinite}}@keyframes sg{{0%,40%{{opacity:.78}}62%,92%{{opacity:1}}100%{{opacity:.78}}}}"
        f".sh{{animation:sh {T}s cubic-bezier(.3,0,.5,1) infinite}}@keyframes sh{{0%{{transform:translate({-160 if not mobile else -130}px,{crest + 40:.0f}px) scale(1.1);opacity:1}}"
        f"88%{{opacity:1}}94%,100%{{transform:translate({1010 if not mobile else 560}px,{crest - 26:.0f}px) scale(.16);opacity:0}}}}.w,.li,.sg,.sh{{animation-delay:-5s}}")
    q = ["My greatest competition", "is the person I was yesterday."]
    if mobile:
        type_ = text(q[0], 320, 86, 33, "heading", MUTED, "middle") + text("is the person I was", 320, 130, 33, "heading", MUTED, "middle") + text("yesterday.", 320, 174, 33, "heading", MUTED, "middle") + f'<g class="sg">{text("Beyond Myself.", 320, 282, 68, "display", INK, "middle")}</g>'
    else:
        type_ = text(q[0] + " " + q[1], 600, 84, 27, "heading", MUTED, "middle") + f'<g class="sg">{text("Beyond Myself.", 600, 186, 92, "display", INK, "middle")}</g>'
    cor = f'<image class="li" href="{data_uri(R / "finale_corona.webp")}" x="{ox - 240 * k}" y="{oy - 240 * k}" width="{cw}" height="{ch}"/>'
    avoid = lambda x, y: y > crest - 20
    body = stars(W, H, 150, 33, avoid) + cor + sun + f'<g class="w">{world(27)}</g><g class="sh"><image href="{data_uri(R / "ship_rear.webp")}" x="-105" y="-58" width="210" height="112"/></g>' + type_
    save(f"finale{'-mobile' if mobile else ''}.svg", svg(W, H, "My greatest competition is the person I was yesterday. Beyond Myself. The dark world leaves the Sun and full light returns.",
         body, css, WORLD_DEFS, f".w{{transform:translate({x2 - 180}px,{y2 + 62:.0f}px)}}.sh{{transform:translate({230 if not mobile else 130}px,{crest + 20:.0f}px) scale(.8)}}"))


if __name__ == "__main__":
    for m in (0, 1):
        hero(m); saturn(m); finale(m)
