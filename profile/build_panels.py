"""Draws the static parts of the README: identity line, contact pills, section icons and text panels.
Run once after editing the words below. usage: python build_panels.py <simple-icons folder> <HankenGrotesk variable ttf>
Brand marks: Simple Icons (CC0). Display type: Hanken Grotesk (OFL), outlined, the same face as the header."""
import math, re, sys, pathlib, random
from PIL import ImageFont
from ty import Face

SRC, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).parent / "panels"
OUT.mkdir(exist_ok=True)
H5, H6 = Face(sys.argv[2], wght=500), Face(sys.argv[2], wght=600)
SYS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
# midnight, ember and dusk, taken from the header
DARK = dict(ink="#ECE9E4", body="#B4BAC4", mut="#8B93A0", amber="#E9A35B", blue="#7FA6EE", violet="#AE97E6", line="#262C36", card="#11161E", pill="#141A23", edge="#343C49", on="#1A1207")
LIGHT = dict(ink="#1B1F26", body="#454C57", mut="#626A76", amber="#A85B12", blue="#2C5CC5", violet="#6F4FC0", line="#DDE1E7", card="#F8F9FB", pill="#FFFFFF", edge="#CBD1DA", on="#FFFFFF")
RG, BD = (ImageFont.truetype(f, 140) for f in ("segoeui.ttf", "segoeuib.ttf"))
wid = lambda t, z, b=0: (BD if b else RG).getlength(t) * z / 140 * 1.045
esc = lambda t: t.replace("&", "&amp;").replace("<", "&lt;")
mark = lambda n: re.search(r'<path d="([^"]+)"', (SRC / f"{n}.svg").read_text())[1]


def wrap(t, z, w):
    L = [""]
    for k in t.split():
        if wid((L[-1] + " " + k).strip(), z) > w: L.append(k)
        else: L[-1] = (L[-1] + " " + k).strip()
    return L


def T(x, y, t, z, c, w=400): return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{z}" font-weight="{w}" fill="{c}">{esc(t)}</text>'
def para(x, y, t, z, c, w, lh): L = wrap(t, z, w); return "".join(T(x, y + i * lh, l, z, c) for i, l in enumerate(L)), y + (len(L) - 1) * lh
def stroke(d, c, w=1.8): return f'<path fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" d="{d}"/>'
def at(x, y, s, g): return f'<g transform="translate({x:.1f} {y:.1f}) scale({s})">{g}</g>'
def svg(w, h, label, g): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}" role="img" aria-label="{esc(label)}" font-family="{SYS}">{g}</svg>\n'
def save(name, fn):
    for m in (False, True):
        for c, tail in ((DARK, ""), (LIGHT, "-light")):
            (OUT / f"{name}{'-mobile' if m else ''}{tail}.svg").write_text(fn(c, m), encoding="utf-8", newline="\n")


# ------------------------------------------------------------------ identity: the header's last grains settle into a line
def identity(c, m):
    W, H = (340, 156) if m else (846, 128); r = random.Random(11); o = ""; cx = W / 2; ly = 42; span = 120 if m else 250
    for _ in range(80 if m else 190):
        u = r.random() ** 1.7; x = cx + r.gauss(0, 1) * span * (.42 + .75 * u); y = ly - 2 - u * 38
        if 0 < x < W: o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r.uniform(.5, 1.15):.2f}" fill="{c["blue"] if x < cx - span * .25 else c["amber"] if x > cx + span * .25 else c["mut"]}" opacity="{(1 - u) * .75 + .08:.2f}"/>'
    o = f'<defs><linearGradient id="g"><stop offset="0" stop-color="{c["blue"]}" stop-opacity="0"/><stop offset=".3" stop-color="{c["blue"]}"/><stop offset=".7" stop-color="{c["amber"]}"/><stop offset="1" stop-color="{c["amber"]}" stop-opacity="0"/></linearGradient></defs>{o}<rect x="{cx - span}" y="{ly}" width="{span * 2}" height="1.2" fill="url(#g)"/>'
    say = ["When Curiosity Meets Intelligence,", "Then Imagination Becomes Reality."]; lines = say if m else [" ".join(say)]; z = 17.5 if m else 24; y = 74 if m else 82
    for i, l in enumerate(lines): o += f'<path fill="{c["ink"]}" d="{H6.d(l, cx - H6.w(l, z, -.01) / 2, y + i * 26, z, -.01)}"/>'
    F = ["AI and Machine Learning", "Data Science", "Software Engineering"]; z = 13.5 if m else 15; rows = [F[:1], F[1:]] if m else [F]; y = 124 if m else 112
    for i, R in enumerate(rows):
        g = 22; tw = sum(H5.w(t, z, .005) for t in R) + g * (len(R) - 1); x = cx - tw / 2
        for j, t in enumerate(R):
            if j: o += f'<circle cx="{x - g / 2:.1f}" cy="{y + i * 20 - 4.6}" r="1.7" fill="{c["amber"]}"/>'
            o += f'<path fill="{c["mut"]}" d="{H5.d(t, x, y + i * 20, z, .005)}"/>'; x += H5.w(t, z, .005) + g
    return svg(W, H, "When Curiosity Meets Intelligence, Then Imagination Becomes Reality. AI and Machine Learning, Data Science, Software Engineering.", o)


# ------------------------------------------------------------------ contact pills
MAIL = "M3.500 5.500h17a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1h-17a1 1 0 0 1-1-1v-11a1 1 0 0 1 1-1zM3 6.500l9 6.500 9-6.500".replace("500", "5")
def pill(label, kind):
    def f(c, m):
        z, h = 13.5, 32; w = H6.w(label, z); first = kind == "portfolio"; W = round(12 + 14 + 7 + w + 14 + (13 if first else 0)); ink = c["on"] if first else c["ink"]; dark = c is DARK
        g = f'<rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="15.5" fill="{c["amber"] if first else c["pill"]}" stroke="{c["amber"] if first else c["edge"]}"/>'
        icon = {"linkedin": f'<path fill="{"#6CA8EE" if dark else "#0A66C2"}" d="{mark("linkedin")}"/>', "youtube": f'<path fill="{"#F2736B" if dark else "#D9251C"}" d="{mark("youtube")}"/>',
                "email": stroke(MAIL, c["violet"], 2.1), "resume": stroke("M6 2.8h8.500l4.500 4.500v14H6zM14 3v5h5M9.500 12.500h5.500M9.500 16.500h5.500".replace("500", "5"), c["blue"], 2.1), "demo": stroke("M7 4.5l12 7.5-12 7.5z", c["amber"], 2.1), "portfolio": stroke("M12 2.800a9.200 9.200 0 1 0 0 18.400 9.200 9.200 0 0 0 0-18.400M3 12h18M12 2.800c4.800 5.200 4.800 13.200 0 18.400M12 2.800c-4.800 5.200-4.800 13.200 0 18.400".replace("00", ""), ink, 2)}[kind]
        g += at(12, 9, .583, icon) + f'<path fill="{ink}" d="{H6.d(label, 33, 20.7, z)}"/>'
        if first: g += stroke(f"M{33 + w + 7:.1f} 19.5l6-6M{33 + w + 8:.1f} 13.5h5v5", ink, 1.6)
        return svg(W, h, label, g)
    return f
for k, l in (("portfolio", "Portfolio"), ("resume", "Resume"), ("linkedin", "LinkedIn"), ("youtube", "YouTube"), ("email", "Email")): save(f"pill-{k}", pill(l, k))
save("identity", identity)

# ------------------------------------------------------------------ section icons, one line weight, one ember tone that holds on both themes
SEC = dict(projects="M12 3l2.700 5.600 6.100.8-4.500 4.300 1.100 6.100L12 16.900 6.600 19.800l1.100-6.100L3.200 9.400l6.100-.8z".replace("00", ""), about="M12 4a4 4 0 1 0 0 8 4 4 0 0 0 0-8M4.5 21c.5-4 3.500-6 7.500-6s7 2 7.500 6", skills="M12 3l9 5-9 5-9-5zM3 12.500l9 5 9-5M3 17l9 5 9-5", build="M12 3l8 4.500v9L12 21l-8-4.500v-9zM4 7.500l8 4.500 8-4.500M12 12v9", interests="M12 3v3M12 18v3M3 12h3M18 12h3M12 8.500a3.500 3.500 0 1 0 0 7 3.500 3.500 0 0 0 0-7", work="M4 8h16v11H4zM9 8V5h6v3M4 13h16",
           education="M12 5L2.500 9.500 12 14l9.500-4.500zM6.500 11.500V16c1.500 1.500 3.500 2.200 5.500 2.200s4-.7 5.500-2.200v-4.500", certs="M12 3a6 6 0 1 0 0 12 6 6 0 0 0 0-12M8.500 14l-1.500 7 5-2.500 5 2.500-1.500-7", stats="M4 20h16M7 20v-6M12 20V6M17 20v-9", trophies="M7 4h10v5a5 5 0 0 1-10 0zM7 6H4c0 3 1 4.500 3.500 5M17 6h3c0 3-1 4.500-3.500 5M12 14v4M8.500 20.500h7")
for k, d in SEC.items(): (OUT / f"h-{k}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24">{stroke(d.replace("500", "5"), "#CF8236", 1.9)}</svg>\n', newline="\n")

# ------------------------------------------------------------------ at a glance
GL = [("education", "Education", "MBA Tech in Computer Engineering, NMIMS Mumbai, 2024 to 2028", "blue"), ("build", "What I build", "AI assistants, analytics tools and the web apps around them", "blue"), ("interests", "Exploring", "Retrieval-augmented generation, and better ways to test what a model says", "blue"),
      ("dot", "In development", "Beyond Myself, my portfolio, growing into an interactive 3D experience", "amber"), ("stats", "Business side", "Turning forecasts into budget and planning decisions", "amber"), ("certs", "Problems I enjoy", "Messy data, a real decision, and an answer someone can check", "amber")]
def glance(c, m):
    W = 340 if m else 846; cols = 1 if m else 3; p = 18 if m else 26; cw = (W - 2 * p - (cols - 1) * 30) / cols; o = ""; y = 0; z = 14
    for r in range(0, 6, cols):
        ys = []
        for j, (ic, h, t, tone) in enumerate(GL[r:r + cols]):
            x = p + j * (cw + 30); top = y + (24 if m else 30)
            o += (f'<circle cx="{x + 7}" cy="{top}" r="7" fill="{c["amber"]}" opacity=".22"/><circle cx="{x + 7}" cy="{top}" r="3.5" fill="{c["amber"]}"/>' if ic == "dot" else at(x - 1, top - 8.5, .72, stroke(SEC[ic].replace("500", "5"), c[tone], 2.1)))
            o += T(x + 24, top + 5, h, 14, c["ink"], 600); g, e = para(x + 24, top + 27, t, z, c["body"], cw - 24, 20); o += g; ys.append(e)
        y = max(ys) + (4 if m else 6)
        if m and r + cols < 6: pass
        elif not m and r + cols < 6: o += f'<path stroke="{c["line"]}" d="M{p} {y + 16}H{W - p}"/>'; y += 14
    H = y + 20
    return svg(W, H, "At a glance. " + " ".join(f"{h}: {t}." for _, h, t, _ in GL), f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1:.0f}" rx="12" fill="{c["card"]}" stroke="{c["line"]}"/>' + o)
save("glance", glance)

# ------------------------------------------------------------------ skill group icons
for k, d in dict(genai="M4 5h16v11H11l-5 4v-4H4zM8.5 10.5h.01M12 10.5h.01M15.5 10.5h.01", ml="M4 20c4 0 5-12 8.5-12S16 13 20 4", data="M4 6c0-2 3.6-3 8-3s8 1 8 3-3.6 3-8 3-8-1-8-3zM4 6v12c0 2 3.6 3 8 3s8-1 8-3V6M4 12c0 2 3.6 3 8 3s8-1 8-3", code="M8 7l-5 5 5 5M16 7l5 5-5 5M13.5 5l-3 14").items():
    (OUT / f"s-{k}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24">{stroke(d, "#CF8236", 2)}</svg>\n', newline="\n")


# ------------------------------------------------------------------ one figure per project: a drawing of the idea, and one result
def figure(big, cap, kind, tag):
    def f(c, _):
        W, H = 300, 196; o = f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{c["card"]}" stroke="{c["line"]}"/>'
        if kind == "claim":                              # a quote in the letter is matched to the exact words of the policy
            for x, hit, rows in ((22, 2, (78, 92, 84, 60)), (178, 1, (88, 70, 92, 80))):
                o += f'<rect x="{x}" y="20" width="102" height="82" rx="6" fill="none" stroke="{c["edge"]}"/>'
                for i, w in enumerate(rows):
                    y = 34 + i * 16; on = i == hit
                    o += f'<rect x="{x + 10}" y="{y - (3 if on else 0)}" width="{min(w, 82)}" height="{11 if on else 5}" rx="2.5" fill="{c["amber"] if on else c["edge"]}"/>'
            o += stroke("M116 68.500C146 68.500 148 52.500 176 52.500".replace("500", "5"), c["amber"], 1.6) + f'<circle cx="150" cy="60.5" r="9" fill="{c["card"]}" stroke="{c["amber"]}" stroke-width="1.6"/>' + stroke("M146 60.500l3 3 5.500-6".replace("500", "5"), c["amber"], 1.8)
        elif kind == "cric":                             # 335 dots, one for each player, laid out as the field
            for i in range(335):
                q = (i + .5) / 335; a_ = i * 2.399963; x, y = 150 + 122 * q ** .5 * math.cos(a_), 62 + 45 * q ** .5 * math.sin(a_)
                o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.9" fill="{c["amber"] if q < .09 else c["blue"] if q < .5 else c["violet"]}"/>'
        else:                                            # a pulse, and the stretch where the app declines to answer
            pts = lambda a, b: " ".join(f"{x},{62 - 34 * (math.exp(-((((x - 22) % 42) - 14) / 5) ** 2) + .38 * math.exp(-((((x - 22) % 42) - 27) / 5) ** 2)) + 14:.1f}" for x in range(a, b + 1, 2))
            o += "".join(f'<polyline points="{pts(a, b)}" fill="none" stroke="{c["blue"]}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>' for a, b in ((22, 148), (212, 278)))
            o += f'<rect x="152" y="26" width="56" height="66" rx="6" fill="none" stroke="{c["amber"]}" stroke-width="1.4" stroke-dasharray="3 4"/>' + f'<text x="180" y="63" font-size="12" fill="{c["amber"]}" text-anchor="middle">withheld</text>'
        o += f'<path fill="{c["ink"]}" d="{H6.d(big, 22, 146, 26, -.01)}"/>' + T(22, 165, cap[0], 12.5, c["body"]) + T(22, 181, cap[1], 12.5, c["body"])
        return svg(W, H + 10, tag, o)                     # clear strip below, so text keeps its distance on phones
    return f
FIG = {"claimdost": figure("46 of 60", ("real awards: a same-ground decision", "found in the top five results"), "claim", "A quote in a rejection letter matched to the policy wording. Result: 46 of 60 real awards had a same-ground decision in the top five results."),
       "cricera": figure("335 careers", ("across five formats,", "in 37 PostgreSQL tables"), "cric", "335 dots, one per player, arranged as a cricket field. 335 careers across five formats in 37 PostgreSQL tables."),
       "vitalens": figure("1.67 to 0.37 BPM", ("average error, simulated signals only;", "84% of readings answered"), "pulse", "A pulse wave with one unreliable stretch withheld. Average error fell from 1.67 to 0.37 BPM on simulated signals, answering 84% of readings.")}
for k, f in FIG.items():
    for c, tail in ((DARK, ""), (LIGHT, "-light")): (OUT / f"p-{k}{tail}.svg").write_text(f(c, 0), encoding="utf-8", newline="\n")

save("pill-demo", pill("Live demo", "demo"))
