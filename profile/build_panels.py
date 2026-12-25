"""Draws the static parts of the README: identity line, contact pills, section icons and text panels.
Run once after editing the words below. usage: python build_panels.py <simple-icons folder> <HankenGrotesk variable ttf>
Brand marks: Simple Icons (CC0). Display type: Hanken Grotesk (OFL), outlined, the same face as the header."""
import re, sys, pathlib, random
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
    say = ["Where Curiosity Meets Intelligence", "and Imagination Becomes Reality."]; lines = say if m else [" ".join(say)]; z = 18 if m else 24; y = 74 if m else 82
    for i, l in enumerate(lines): o += f'<path fill="{c["ink"]}" d="{H6.d(l, cx - H6.w(l, z, -.01) / 2, y + i * 26, z, -.01)}"/>'
    F = ["AI and Machine Learning", "Data Science", "Software Engineering"]; z = 13.5 if m else 15; rows = [F[:1], F[1:]] if m else [F]; y = 124 if m else 112
    for i, R in enumerate(rows):
        g = 22; tw = sum(H5.w(t, z, .005) for t in R) + g * (len(R) - 1); x = cx - tw / 2
        for j, t in enumerate(R):
            if j: o += f'<circle cx="{x - g / 2:.1f}" cy="{y + i * 20 - 4.6}" r="1.7" fill="{c["amber"]}"/>'
            o += f'<path fill="{c["mut"]}" d="{H5.d(t, x, y + i * 20, z, .005)}"/>'; x += H5.w(t, z, .005) + g
    return svg(W, H, "Where Curiosity Meets Intelligence and Imagination Becomes Reality. AI and Machine Learning, Data Science, Software Engineering.", o)


# ------------------------------------------------------------------ contact pills
MAIL = "M3.500 5.500h17a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1h-17a1 1 0 0 1-1-1v-11a1 1 0 0 1 1-1zM3 6.500l9 6.500 9-6.500".replace("500", "5")
def pill(label, kind):
    def f(c, m):
        z, h = 13.5, 32; w = H6.w(label, z); first = kind == "portfolio"; W = round(12 + 14 + 7 + w + 14 + (13 if first else 0)); ink = c["on"] if first else c["ink"]; dark = c is DARK
        g = f'<rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="15.5" fill="{c["amber"] if first else c["pill"]}" stroke="{c["amber"] if first else c["edge"]}"/>'
        icon = {"linkedin": f'<path fill="{"#6CA8EE" if dark else "#0A66C2"}" d="{mark("linkedin")}"/>', "youtube": f'<path fill="{"#F2736B" if dark else "#D9251C"}" d="{mark("youtube")}"/>',
                "email": stroke(MAIL, c["violet"], 2.1), "resume": stroke("M6 2.8h8.500l4.500 4.500v14H6zM14 3v5h5M9.500 12.500h5.500M9.500 16.500h5.500".replace("500", "5"), c["blue"], 2.1), "portfolio": stroke("M12 2.800a9.200 9.200 0 1 0 0 18.400 9.200 9.200 0 0 0 0-18.400M3 12h18M12 2.800c4.800 5.200 4.800 13.200 0 18.400M12 2.800c-4.800 5.200-4.800 13.200 0 18.400".replace("00", ""), ink, 2)}[kind]
        g += at(12, 9, .583, icon) + f'<path fill="{ink}" d="{H6.d(label, 33, 20.7, z)}"/>'
        if first: g += stroke(f"M{33 + w + 7:.1f} 19.5l6-6M{33 + w + 8:.1f} 13.5h5v5", ink, 1.6)
        return svg(W, h, label, g)
    return f
for k, l in (("portfolio", "Portfolio"), ("resume", "Resume"), ("linkedin", "LinkedIn"), ("youtube", "YouTube"), ("email", "Email")): save(f"pill-{k}", pill(l, k))
save("identity", identity)

# ------------------------------------------------------------------ section icons, one line weight, one ember tone that holds on both themes
SEC = dict(about="M12 4a4 4 0 1 0 0 8 4 4 0 0 0 0-8M4.5 21c.5-4 3.500-6 7.500-6s7 2 7.500 6", skills="M12 3l9 5-9 5-9-5zM3 12.500l9 5 9-5M3 17l9 5 9-5", build="M12 3l8 4.500v9L12 21l-8-4.500v-9zM4 7.500l8 4.500 8-4.500M12 12v9", interests="M12 3v3M12 18v3M3 12h3M18 12h3M12 8.500a3.500 3.500 0 1 0 0 7 3.500 3.500 0 0 0 0-7", work="M4 8h16v11H4zM9 8V5h6v3M4 13h16",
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

# ------------------------------------------------------------------ technology marks
TECH = dict(python="#4B8BBE", postgresql="#5B83E8", scikitlearn="#F7931E", tensorflow="#FF7A1A", pytorch="#EE4C2C", keras="#E5484D", huggingface="#E0A100", opencv="#8B74F5", numpy="#3FA3CF", pandas="#D6409F", scipy="#6E94E0", plotly="#7A88F0", fastapi="#10A597", react="#2BA9CF", nextdotjs="#8B949E", git="#F05032",
            github="#8B949E", jupyter="#F37626", googlecolab="#EBA000", streamlit="#FF4B4B", powerbi="#D9A300", tableau="#5B8DC9", microsoftexcel="#2E9E62", html5="#E8653A", figma="#E8653A", adobephotoshop="#3FA3E8")
LINE = dict(sql=("blue", "M4 6c0-2 3.600-3 8-3s8 1 8 3-3.600 3-8 3-8-1-8-3zM4 6v12c0 2 3.600 3 8 3s8-1 8-3V6M4 12c0 2 3.600 3 8 3s8-1 8-3"), llm=("violet", "M4 5h16v11H11l-5 4v-4H4zM8.500 9h7M8.500 12.300h4.500"), rag=("violet", "M14 3H5v18h7M14 3l5 5v3M14 3v5h5M17 14a3.200 3.200 0 1 0 0 6.400A3.200 3.200 0 0 0 17 14zM19.400 19.600L22 22"),
            vector=("violet", "M5 19L18 6M18 6h-6M18 6v6M5 19h15M5 19V4"), matplotlib=("blue", "M12 2.800a9.200 9.200 0 1 0 0 18.400 9.200 9.200 0 0 0 0-18.400M12 12V2.800M12 12l7.900 4.600M12 12L5 18"), seaborn=("blue", "M3 20h18M4 17c3 0 3.500-11 6.500-11S13 17 16 17"), ai=("blue", "M4 20c4 0 5-12 8.500-12S16 13 20 4"), wire=("violet", "M3 4h18v16H3zM3 9h18M9 9v11"))
def tools(x0, y, items, w, c):
    x, o = x0, ""
    for n, l in items:
        q = 19 + wid(l, 13)
        if x > x0 and x + q > x0 + w: x, y = x0, y + 23
        g = f'<path fill="{TECH[n]}" d="{mark(n)}"/>' if n in TECH else stroke(LINE[n][1], c[LINE[n][0]], 2)
        o += at(x, y - 11.5, .583, g) + T(x + 19, y, l, 13, c["ink"]); x += q + 15
    return o, y

SK = [("Programming and databases", "M8 7l-5 5 5 5M16 7l5 5-5 5M13.5 5l-3 14", "Python for applications, automation and data processing. SQL and PostgreSQL for the storage underneath, up to a 37-table schema.", [("python", "Python"), ("sql", "SQL"), ("postgresql", "PostgreSQL")]),
      ("Machine learning", "M4 20c4 0 5-12 8.500-12S16 13 20 4", "Regression and classification models, chosen by cross-validation and tested on held-out data against a simple baseline.", [("scikitlearn", "scikit-learn"), ("tensorflow", "TensorFlow"), ("pytorch", "PyTorch"), ("keras", "Keras")]),
      ("Generative AI and NLP", "M4 5h16v11H11l-5 4v-4H4zM8.500 10.500h.01M12 10.500h.01M15.500 10.500h.01", "Assistants that search first and answer second, with citations checked against the source. Sentiment classifiers for reviews.", [("llm", "LLMs"), ("rag", "RAG"), ("vector", "Vector search"), ("huggingface", "Hugging Face")]),
      ("Computer vision", "M2.500 12S6 5.500 12 5.500 21.500 12 21.500 12 18 18.500 12 18.500 2.500 12 2.500 12zM12 9.200a2.800 2.800 0 1 0 0 5.600 2.800 2.800 0 0 0 0-5.600", "Live camera work: face recognition, hand gestures, and reading a pulse from tiny colour changes in the skin.", [("opencv", "OpenCV"), ("numpy", "NumPy"), ("scipy", "SciPy")]),
      ("Data science and analytics", "M10.500 4a6.500 6.500 0 1 0 0 13 6.500 6.500 0 0 0 0-13M15.500 15.500L21 21M8 12v1M10.500 9v4M13 11v2", "Cleaning and exploring raw data, separating real patterns from chance, and turning them into forecasts.", [("pandas", "pandas"), ("numpy", "NumPy"), ("scipy", "SciPy"), ("scikitlearn", "scikit-learn")]),
      ("Business intelligence", "M4 20h16M7 20v-6M12 20V6M17 20v-9", "Dashboards people can question, such as how a different budget split would change the sales forecast.", [("powerbi", "Power BI"), ("tableau", "Tableau"), ("microsoftexcel", "Excel"), ("matplotlib", "Matplotlib"), ("seaborn", "Seaborn"), ("plotly", "Plotly")]),
      ("Software development", "M3 5h18v14H3zM3 9.500h18M7.500 12.500l-1.500 1.700 1.500 1.700M11.500 16h4", "Taking a model out of the notebook: the API, the interface, the database and the deployment that let someone else use it.", [("fastapi", "FastAPI"), ("react", "React"), ("nextdotjs", "Next.js"), ("html5", "HTML, CSS"), ("streamlit", "Streamlit"), ("git", "Git"), ("github", "GitHub"), ("jupyter", "Jupyter"), ("googlecolab", "Colab")])]
def skills(c, m):
    W = 340 if m else 846; gap = 54; cw = W if m else (W - gap) / 2; y = 8; o = ""; i = 0
    while i < len(SK):
        row = SK[i:i + (1 if m or i == 6 else 2)]; ends = []; w = W if len(row) == 1 else cw
        if i: o += f'<path stroke="{c["line"]}" d="M0 {y - 21}H{W}"/>'
        for j, (h, ic, t, k) in enumerate(row):
            x = j * (cw + gap); o += at(x, y + 1, .8, stroke(ic.replace("500", "5"), c["amber"] if (i + j) % 2 else c["blue"], 2)) + T(x + 30, y + 16, h, 16, c["ink"], 600)
            g, e = para(x + 30, y + 41, t, 14, c["body"], w - (38 if m else 30), 21); o += g; g, e = tools(x + 30, e + 31, k, w - (44 if m else 28), c); o += g; ends.append(e)
        y = max(ends) + 44; i += len(row)
    return svg(W, y - 34, "Technical expertise. " + " ".join(f"{h}: {t} Tools: {', '.join(l for _, l in k)}." for h, _, t, k in SK), o)
save("skills", skills)

# ------------------------------------------------------------------ experience and education, on one rail
def rail(entries, label):
    def f(c, m):
        W = 340 if m else 846; tx = 26 if m else 186; rx = 6 if m else 158; w = W - tx - 6; y = 14; o = ""; dots = []
        for when, role, org, pts, k in entries:
            dots.append(y); 
            if m: o += T(tx, y + 5, when, 13, c["mut"]); y += 24
            else: o += T(0, y + 5, when, 13.5, c["mut"])
            for l in wrap(role, 17.2, w): o += T(tx, y + 6, l, 16, c["ink"], 600); y += 22
            o += T(tx, y + 6, org, 14, c["amber"]); y += 22
            for t in pts:
                o += f'<circle cx="{tx + 3}" cy="{y + 6.5}" r="1.8" fill="{c["mut"]}"/>'; g, e = para(tx + 15, y + 11, t, 14, c["body"], w - 15, 21); o += g; y = e + 14
            if k: g, y = tools(tx, y + 20, k, w, c); o += g
            y += 36 if pts else 18
        H = y - (24 if entries[-1][3] else 25); line = f'<path stroke="{c["edge"]}" stroke-width="1.5" d="M{rx} {dots[0]}V{H - 4 if entries[-1][3] else dots[-1]}"/>'
        for n, d in enumerate(dots): line += f'<circle cx="{rx}" cy="{d}" r="5" fill="{"#0D1117" if c is DARK else "#FFFFFF"}" stroke="{c["blue"] if n else c["amber"]}" stroke-width="2"/>'
        return svg(W, H, label + " " + " ".join(f"{r}, {o_}, {w_}. {' '.join(p)}{' Skills: ' + ', '.join(l for _, l in k) + '.' if k else ''}" for w_, r, o_, p, k in entries), line + o)
    return f
EXP = [("May to Jul 2026", "AI/ML Intern", "Kenmark ITan Solutions", ["Built and deployed several AI-powered applications using current AI and machine learning tools.", "Used Next.js to turn them into complete web products."], [("ai", "AI and ML"), ("llm", "AI tools"), ("nextdotjs", "Next.js")]),
       ("Jul to Aug 2022", "UI/UX Design Intern", "NSMEDIA Solutions", ["Designed layouts and interface mockups from real client requirements.", "Supported user research, wireframes and prototypes, then refined them from feedback."], [("figma", "Figma"), ("adobephotoshop", "Photoshop"), ("wire", "Wireframing")])]
EDU = [("2024 to 2028", "Integrated MBA + B.Tech, Computer Engineering", "NMIMS University, Mumbai", [], []), ("2020 to 2023", "Diploma in Computer Engineering", "Mumbai University", [], [])]
save("experience", rail(EXP, "Professional experience.")); save("education", rail(EDU, "Education."))
