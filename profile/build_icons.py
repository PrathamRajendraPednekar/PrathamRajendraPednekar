"""Draws the buttons and icons once. Brand marks: Simple Icons (CC0). usage: python build_icons.py <folder of simple-icons svgs>"""
import re, sys, pathlib
SRC, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(__file__).parent / "icons"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
mark = lambda n: re.search(r'<path d="([^"]+)"', (SRC / f"{n}.svg").read_text())[1]
put = lambda n, s: (OUT / f"{n}.svg").write_text(s + "\n", encoding="utf-8", newline="\n")

# ---- buttons: one size, one surface, colour only in the mark
GLOBE = '<g fill="none" stroke="#A371F7" stroke-width="1.8"><circle cx="12" cy="12" r="9.4"/><path d="M2.6 12h18.800M12 2.600c5.2 5.4 5.2 13.4 0 18.800M12 2.600c-5.2 5.4-5.2 13.4 0 18.8"/></g>'
for n, label, icon, col in (("linkedin", "LinkedIn", "linkedin", "#4C9BE8"), ("youtube", "YouTube", "youtube", "#FF5A52"), ("gmail", "Gmail", "gmail", "#F0776C"), ("portfolio", "Portfolio", None, "")):
    g = f'<path fill="{col}" d="{mark(icon)}"/>' if icon else GLOBE
    w = {"LinkedIn": 60, "YouTube": 62, "Gmail": 43, "Portfolio": 60}[label]; x = (148 - 18 - 9 - w) / 2
    put(f"btn-{n}", f'<svg xmlns="http://www.w3.org/2000/svg" width="148" height="42" viewBox="0 0 148 42" role="img" aria-label="{label}"><rect x=".5" y=".5" width="147" height="41" rx="8" fill="#161B22" stroke="#30363D"/>'
        f'<g transform="translate({x:.1f} 12) scale(.75)">{g}</g><text x="{x + 27:.1f}" y="26" font-family="{FONT}" font-size="14.5" font-weight="600" fill="#E6EDF3">{label}</text></svg>')

# ---- technology marks: mid-tones that hold on white and on GitHub dark
TECH = dict(python="#4B8BBE", postgresql="#5B83E8", scikitlearn="#F7931E", tensorflow="#FF7A1A", pytorch="#EE4C2C", keras="#E5484D", huggingface="#E0A100", opencv="#8B74F5", numpy="#3FA3CF", pandas="#D6409F",
            scipy="#6E94E0", plotly="#7A88F0", fastapi="#10A597", react="#2BA9CF", nextdotjs="#8B949E", git="#F05032", github="#8B949E", jupyter="#F37626", googlecolab="#EBA000", streamlit="#FF4B4B", powerbi="#D9A300", tableau="#5B8DC9", microsoftexcel="#2E9E62", html5="#E8653A")
LINE = {"ml-dot": ("#7A9CFF", "M4 20c4 0 5-12 8.5-12S16 13 20 4"),
        "ux": ("#D6409F", "M12 3a4 4 0 1 0 0 8 4 4 0 0 0 0-8M4 21c0-4.5 3.500-7 8-7s8 2.5 8 7"), "wire": ("#D6409F", "M3 4h18v16H3zM3 9h18M9 9v11"), "proto": ("#D6409F", "M5 3l14 9-6 1.5L10 20z"), **dict(  # things with no brand mark of their own
    sql=("#5B83E8", "M4 6c0-2 3.6-3 8-3s8 1 8 3-3.6 3-8 3-8-1-8-3zM4 6v12c0 2 3.6 3 8 3s8-1 8-3V6M4 12c0 2 3.6 3 8 3s8-1 8-3"),
    llm=("#A371F7", "M4 5h16v11H11l-5 4v-4H4zM8.5 9h7M8.5 12.300h4.5"),
    rag=("#A371F7", "M14 3H5v18h7M14 3l5 5v3M14 3v5h5M17 14a3.2 3.2 0 1 0 0 6.400A3.2 3.2 0 0 0 17 14zM19.4 19.600L22 22"),
    vector=("#A371F7", "M5 19L18 6M18 6h-6M18 6v6M5 19h15M5 19V4"),
    matplotlib=("#3FA3CF", "M12 2.800a9.2 9.2 0 1 0 0 18.4 9.2 9.2 0 0 0 0-18.400M12 12V2.800M12 12l7.9 4.600M12 12L5 18"),
    seaborn=("#5AA6A6", "M3 20h18M4 17c3 0 3.5-11 6.5-11S13 17 16 17M9 17c3 0 3.5-7 6-7s3 7 5.5 7"))}

# ---- one strip per skill group, so a mark never parts from its name when the line wraps
STRIPS = dict(
    data=[("python", "Python"), ("sql", "SQL"), ("postgresql", "PostgreSQL")],
    ml=[("scikitlearn", "scikit-learn"), ("tensorflow", "TensorFlow"), ("pytorch", "PyTorch"), ("keras", "Keras")],
    genai=[("llm", "LLMs"), ("rag", "RAG"), ("huggingface", "Hugging Face"), ("vector", "Vector search")],
    vision=[("opencv", "OpenCV"), ("numpy", "NumPy"), ("scipy", "SciPy")],
    science=[("pandas", "pandas"), ("numpy", "NumPy"), ("scipy", "SciPy"), ("scikitlearn", "scikit-learn")],
    bi=[("powerbi", "Power BI"), ("tableau", "Tableau"), ("microsoftexcel", "Excel"), ("matplotlib", "Matplotlib"), ("seaborn", "Seaborn"), ("plotly", "Plotly")],
    software=[("fastapi", "FastAPI"), ("react", "React"), ("nextdotjs", "Next.js"), ("html5", "HTML, CSS"), ("streamlit", "Streamlit"), ("git", "Git"), ("github", "GitHub"), ("jupyter", "Jupyter"), ("googlecolab", "Colab")],
    kenmark=[("ml-dot", "AI and ML"), ("nextdotjs", "Next.js"), ("llm", "AI tools")],
    nsmedia=[("ux", "User research"), ("wire", "Wireframing"), ("proto", "Prototyping")])
from PIL import ImageFont                          # only this one-off tool needs Pillow
SEGOE = ImageFont.truetype("segoeui.ttf", 140)
width = lambda t: SEGOE.getlength(t) / 10 * 1.05   # a little air for wider system fonts


def strip(items, ink, mobile):
    limit, gap, x, y, o, far = 208 if mobile else 740, 14 if mobile else 18, 0, 0, "", 0
    for n, label in items:
        w = 21 + width(label)
        if x and x + w > limit:
            x, y = 0, y + 26
        g = f'<path fill="{TECH[n]}" d="{mark(n)}"/>' if n in TECH else f'<path fill="none" stroke="{LINE[n][0]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="{LINE[n][1]}"/>'
        o += f'<g transform="translate({x:.1f} {y + 3}) scale(.667)">{g}</g><text x="{x + 21:.1f}" y="{y + 16}" fill="{ink}">{label}</text>'
        far = max(far, x + w); x += w + gap
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{far:.0f}" height="{y + 22}" viewBox="0 0 {far:.0f} {y + 22}" role="img" aria-label="{", ".join(l for _, l in items)}" font-family="{FONT}" font-size="14">{o}</svg>'


for n, items in STRIPS.items():
    for m in (False, True):
        for ink, tail in (("#E6EDF3", ""), ("#1F2328", "-light")):
            put(f"tech-{n}{'-mobile' if m else ''}{tail}", strip(items, ink, m))

# ---- category tiles: the header's blue-to-ember current, one step per row
CAT = [("data", "#58A6FF", "M8.5 9L4 14l4.5 5M19.5 9l4.5 5-4.5 5M16 6.500l-4 15"),
       ("ml", "#7A9CFF", "M5 22c4 0 5-13 9.5-13S19 15 23 6M8 7.500h.01M21 18h.01M5.5 13h.01M17 21h.01"),
       ("genai", "#A371F7", "M5 6h18v12h-9l-5 4.5V18H5zM10 12h.01M14 12h.01M18 12h.01"),
       ("vision", "#C274E0", "M3.5 14S7.5 7 14 7s10.5 7 10.5 7-4 7-10.5 7S3.5 14 3.5 14zM14 10.800a3.2 3.2 0 1 0 0 6.4 3.2 3.2 0 0 0 0-6.4"),
       ("science", "#DE7FB8", "M12 5a7 7 0 1 0 0 14 7 7 0 0 0 0-14M17 17l6 6M9 13.500v1.5M12 9.500V15M15 12v3"),
       ("bi", "#F08C7E", "M5 23h18M7.5 19v-5M12 19V9M16.5 19v-7M21 19V6"),
       ("software", "#FF9668", "M4 6h20v16H4zM4 10.500h20M9.5 14l-2 2.2 2 2.200M14 18.500h5")]
for n, c, d in CAT:
    put(f"cat-{n}", f'<svg xmlns="http://www.w3.org/2000/svg" width="44" height="44" viewBox="0 0 44 44"><rect x=".5" y=".5" width="43" height="43" rx="10" fill="#161B22" stroke="#30363D"/><path transform="translate(8 8)" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="{d}"/></svg>')
