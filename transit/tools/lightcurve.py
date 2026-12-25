"""Yesterday's light: this year's contributions as brightness, last year's as the shadow behind it.

Reads GitHub's GraphQL API when GITHUB_TOKEN is set, otherwise the public contribution calendar.
Stdlib only, so the workflow installs nothing. usage: python lightcurve.py [login]
"""
import datetime as dt, json, os, re, sys, urllib.request
from kit import *

LOGIN = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("GITHUB_REPOSITORY_OWNER", "PrathamRajendraPednekar")
WEEKS = 52
UA = {"User-Agent": "transit-lightcurve"}


def fetch(a, b):
    """{date: contributions} for a <= date <= b (at most one year)."""
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        q = "query($l:String!,$a:DateTime!,$b:DateTime!){user(login:$l){contributionsCollection(from:$a,to:$b){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"
        data = json.dumps({"query": q, "variables": {"l": LOGIN, "a": f"{a}T00:00:00Z", "b": f"{b}T23:59:59Z"}}).encode()
        req = urllib.request.Request("https://api.github.com/graphql", data, {**UA, "Authorization": f"Bearer {tok}"})
        res = json.load(urllib.request.urlopen(req, timeout=30))
        if res.get("errors") or not res["data"]["user"]:
            sys.exit(f"GitHub API error: {res.get('errors')}")
        weeks = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        return {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}
    out = {}
    for y in range(a.year, b.year + 1):                     # the public page serves whole calendar years
        url = f"https://github.com/users/{LOGIN}/contributions?from={y}-01-01&to={y}-12-31"
        h = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode()
        ids = {m[1]: m[0] for m in re.findall(r'data-date="([\d-]+)"[^>]*?id="([\w-]+)"', h)}
        for i, n in re.findall(r'<tool-tip[^>]*for="([\w-]+)"[^>]*>\s*(No|[\d,]+) contribution', h):
            if i in ids:
                out[ids[i]] = 0 if n == "No" else int(n.replace(",", ""))
    if not out:
        sys.exit("Contribution calendar could not be read; keeping the previous drawing.")
    return out


def smooth(v):
    k = [.06, .24, .40, .24, .06]
    return [sum(k[j] * v[min(max(i + j - 2, 0), len(v) - 1)] for j in range(5)) for i in range(len(v))]


def path(P):
    """Monotone cubic through the points, so the curve never invents a peak."""
    n = len(P)
    m = [(P[i + 1][1] - P[i][1]) / (P[i + 1][0] - P[i][0]) for i in range(n - 1)]
    t = [m[0]] + [0 if m[i - 1] * m[i] <= 0 else 2 * m[i - 1] * m[i] / (m[i - 1] + m[i]) for i in range(1, n - 1)] + [m[-1]]
    d = f"M{P[0][0]:.1f} {P[0][1]:.1f}"
    for i in range(n - 1):
        h = (P[i + 1][0] - P[i][0]) / 3
        d += f"C{P[i][0] + h:.1f} {P[i][1] + t[i] * h:.1f} {P[i + 1][0] - h:.1f} {P[i + 1][1] - t[i + 1] * h:.1f} {P[i + 1][0]:.1f} {P[i + 1][1]:.1f}"
    return d


def draw(now, was, end, mobile, light):
    c = dict(bg="#f5f1e8", ink="#1b1d24", mut="#565a66", line="#96601a", fill="#d99a45", shadow="#c3c1c2", sh_ink="#6a6b75", hair="#cfc9bb") if light else \
        dict(bg=VOID, ink=INK, mut=MUTED, line=CHAMP, fill="#c9853a", shadow="#262b38", sh_ink="#8f97a8", hair=HAIR2)
    W, H = (640, 640) if mobile else (1200, 460)
    x0, x1, y0, h = (36, 604, 520, 230) if mobile else (56, 1144, 372, 190)
    top = max(max(smooth(now)), max(smooth(was)), 1)
    pts = lambda v: [(x0 + (x1 - x0) * i / (WEEKS - 1), y0 - h * a / top) for i, a in enumerate(smooth(v))]
    A, B = pts(now), pts(was)
    area = lambda P: path(P) + f"L{x1} {y0}L{x0} {y0}Z"
    ex, ey = A[-1]
    T = 18
    css = (f".rv{{animation:rv {T}s cubic-bezier(.45,0,.25,1) infinite}}@keyframes rv{{0%{{transform:translateX(-{x1 - x0 + 24}px)}}34%,100%{{transform:none}}}}"
           f".all{{animation:al {T}s linear infinite}}@keyframes al{{0%,95%{{opacity:1}}99%,100%{{opacity:0}}}}"
           ".br{transform-box:fill-box;transform-origin:center;animation:br 4.5s ease-in-out infinite}@keyframes br{0%,100%{transform:scale(.8);opacity:.5}50%{transform:scale(1.25);opacity:.9}}"
           ".rv,.all{animation-delay:-6s}")
    defs = (f'<linearGradient id="lt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["fill"]}" stop-opacity=".62"/><stop offset="1" stop-color="{c["fill"]}" stop-opacity=".04"/></linearGradient>'
            f'<radialGradient id="gw"><stop offset="0" stop-color="{c["fill"]}" stop-opacity=".9"/><stop offset="1" stop-color="{c["fill"]}" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="rv"><rect class="rv" x="{x0 - 8}" y="0" width="{x1 - x0 + 32}" height="{H}"/></clipPath>')
    ticks, step = "", 13 if not mobile else 17
    for i in range(0, WEEKS - 6, step):
        d = end - dt.timedelta(weeks=WEEKS - 1 - i)
        ticks += text(d.strftime("%b"), x0 + (x1 - x0) * i / (WEEKS - 1), y0 + 34, 21, "label", c["mut"])
    ticks += text("now", x1, y0 + 34, 21, "label", c["mut"], "end")
    a, b = sum(now), sum(was)
    if mobile:
        key = (text("Yesterday’s light", 33, 72, 50, "display", c["ink"]) + text(f"{a:,}", 36, 146, 44, "heading", c["line"]) + text("this year", 36 + width(f"{a:,}", 44, "heading") + 14, 146, 26, "body", c["mut"]) +
               text(f"{b:,}", 36, 200, 44, "heading", c["sh_ink"]) + text("the year before", 36 + width(f"{b:,}", 44, "heading") + 14, 200, 26, "body", c["mut"]))
    else:
        r1 = x1 - width("the year before", 23)
        r0 = r1 - width(f"{b:,}", 40, "heading") - 12
        q1 = r0 - 56 - width("this year", 23)
        q0 = q1 - width(f"{a:,}", 40, "heading") - 12
        key = (text("Yesterday’s light", 53, 98, 50, "display", c["ink"]) + text(f"{a:,}", q0, 96, 40, "heading", c["line"]) + text("this year", q1, 96, 23, "body", c["mut"]) +
               text(f"{b:,}", r0, 96, 40, "heading", c["sh_ink"]) + text("the year before", r1, 96, 23, "body", c["mut"]))
    body = (f'<path d="{area(B)}" fill="{c["shadow"]}"/><path d="{path(B)}" fill="none" stroke="{c["sh_ink"]}" stroke-width="1.6" stroke-dasharray="2 5"/>'
            f'<g class="all"><g clip-path="url(#rv)"><path d="{area(A)}" fill="url(#lt)"/><path d="{path(A)}" fill="none" stroke="{c["line"]}" stroke-width="3" stroke-linejoin="round"/>'
            f'<circle class="br" cx="{ex:.1f}" cy="{ey:.1f}" r="22" fill="url(#gw)"/><circle cx="{ex:.1f}" cy="{ey:.1f}" r="5" fill="{c["ink"]}"/></g></g>'
            f'<path d="M{x0} {y0}H{x1}" stroke="{c["hair"]}"/>' + ticks + key)
    if not light:
        body = stars(W, H, 90, 41, lambda x, y: y > y0 - h) + body
    label = f"Public GitHub contributions by week, up to {end:%d %B %Y}: {a} in the last 52 weeks, drawn as light, against {b} in the 52 weeks before, drawn as shadow."
    save(f"light{'-mobile' if mobile else ''}{'-day' if light else ''}.svg", svg(W, H, label, body, STAR_CSS + css, defs, bg=c["bg"]))


if __name__ == "__main__":
    end = dt.datetime.now(dt.timezone.utc).date()
    days = {}
    for k in (1, 0):
        b = end - dt.timedelta(days=364 * k)
        days.update(fetch(b - dt.timedelta(days=363), b))
    week = lambda s: [sum(days.get(str(end - dt.timedelta(days=(WEEKS - 1 - i + s) * 7 + j)), 0) for j in range(7)) for i in range(WEEKS)]
    now, was = week(0), week(WEEKS)
    print("this year", sum(now), "| year before", sum(was))
    for m in (0, 1):
        for l in (0, 1):
            draw(now, was, end, m, l)
