"""Draws the GitHub cards from live, public GitHub data. Standard library only.

Every figure is read from GitHub. If any request fails or looks wrong, the script stops before
writing, so the last good cards stay in place. usage: python profile/stats.py
"""
import datetime as dt, json, os, pathlib, re, sys, time, urllib.parse, urllib.request

LOGIN = os.environ.get("GITHUB_REPOSITORY_OWNER", "PrathamRajendraPednekar")
OUT = pathlib.Path(__file__).parent / "cards"
TOKEN = os.environ.get("GITHUB_TOKEN")
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
# midnight, ember and dusk: the same palette as the panels above
DARK = dict(card="#11161E", line="#262C36", ink="#ECE9E4", mut="#8B93A0", blue="#7FA6EE", violet="#AE97E6", amber="#E9A35B", off="#222936", hair="#262C36", bronze="#D39A6A", silver="#B8C4D4", gold="#E8C15A")
LIGHT = dict(card="#F8F9FB", line="#DDE1E7", ink="#1B1F26", mut="#626A76", blue="#2C5CC5", violet="#6F4FC0", amber="#B8691C", off="#E3E7ED", hair="#DDE1E7", bronze="#9A5B2B", silver="#5F6E82", gold="#8A6500")
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def get(url, data=None, raw=False):
    h = {"User-Agent": "profile-cards", **({"Authorization": f"Bearer {TOKEN}"} if TOKEN and "api.github.com" in url else {})}
    for i in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, data, h), timeout=30).read().decode()
            return r if raw else json.loads(r)
        except Exception as e:
            if i == 2:
                sys.exit(f"Could not read {url.split('?')[0]} ({e}); the previous cards are kept.")
            time.sleep(3 * (i + 1))


def calendar(year):
    """{date: contributions} for one calendar year."""
    if TOKEN:
        q = "query($l:String!,$a:DateTime!,$b:DateTime!){user(login:$l){contributionsCollection(from:$a,to:$b){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"
        r = get("https://api.github.com/graphql", json.dumps({"query": q, "variables": {"l": LOGIN, "a": f"{year}-01-01T00:00:00Z", "b": f"{year}-12-31T23:59:59Z"}}).encode())
        if r.get("errors") or not (r.get("data") or {}).get("user"):
            sys.exit(f"GitHub API error: {r.get('errors')}; the previous cards are kept.")
        return {d["date"]: d["contributionCount"] for w in r["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]}
    h = get(f"https://github.com/users/{LOGIN}/contributions?from={year}-01-01&to={year}-12-31", raw=True)
    ids = {i: d for d, i in re.findall(r'data-date="([\d-]+)"[^>]*?id="([\w-]+)"', h)}
    return {ids[i]: 0 if n == "No" else int(n.replace(",", "")) for i, n in re.findall(r'<tool-tip[^>]*for="([\w-]+)"[^>]*>\s*(No|[\d,]+) contribution', h) if i in ids}


def collect():
    api = "https://api.github.com"
    user = get(f"{api}/users/{LOGIN}")
    today = dt.datetime.now(dt.timezone.utc).date()
    since = int(user["created_at"][:4])
    days = {}
    for y in range(since, today.year + 1):
        days.update({d: n for d, n in calendar(y).items() if d <= today.isoformat() and d[:4] == str(y)})
    if sum(days.values()) == 0:
        sys.exit("The contribution calendar came back empty; the previous cards are kept.")
    years = {y: sum(n for d, n in days.items() if d[:4] == str(y)) for y in range(since, today.year + 1)}
    best = run = 0
    d = dt.date(since, 1, 1)
    while d <= today:
        run = run + 1 if days.get(d.isoformat()) else 0
        best = max(best, run); d += dt.timedelta(1)
    d, cur = today if days.get(today.isoformat()) else today - dt.timedelta(1), 0
    while days.get(d.isoformat()):
        cur += 1; d -= dt.timedelta(1)
    repos = [r for r in get(f"{api}/users/{LOGIN}/repos?per_page=100&type=owner") if not r["fork"] and not r["private"]]
    share, seen = {}, set()
    for r in repos:                                   # every repository counts equally, so one large notebook cannot drown the rest
        if r["name"] == LOGIN:
            continue
        lang = get(r["languages_url"]); t = sum(lang.values())
        for k, v in lang.items():
            share[k] = share.get(k, 0) + v / t; seen.add(k)
    tot = sum(share.values())
    count = lambda kind, q: get(f"{api}/search/{kind}?per_page=1&q=" + urllib.parse.quote(q))["total_count"]
    months = []                                       # the last twelve calendar months, this one included
    for i in range(11, -1, -1):
        y, m = divmod(today.year * 12 + today.month - 1 - i, 12)
        months.append((MON[m], sum(n for d, n in days.items() if d[:7] == f"{y}-{m + 1:02d}")))
    others = 0
    if TOKEN:
        r = get(f"{api}/graphql", json.dumps({"query": "query($l:String!){user(login:$l){repositoriesContributedTo(contributionTypes:[COMMIT,PULL_REQUEST,ISSUE],privacy:PUBLIC){totalCount}}}", "variables": {"l": LOGIN}}).encode())
        others = ((r.get("data") or {}).get("user") or {}).get("repositoriesContributedTo", {}).get("totalCount", 0)
    return dict(since=since, today=today, years=years, total=sum(years.values()), best=best, cur=cur, months=months, repos=len(repos), stars=sum(r["stargazers_count"] for r in repos),
                commits=count("commits", f"author:{LOGIN}"), prs=count("issues", f"author:{LOGIN} type:pr"), issues=count("issues", f"author:{LOGIN} type:issue"), others=others,
                langs=sorted(((k, v / tot) for k, v in share.items()), key=lambda a: -a[1]), nlang=len(seen), age=(today - dt.date.fromisoformat(user["created_at"][:10])).days // 365)


esc = lambda s: str(s).replace("&", "&amp;").replace("<", "&lt;")
plural = lambda n, s: f"{n:,} {s}" + ("" if n == 1 else "s")
def T(x, y, s, size, fill, w=400, a="start"): return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{a}">{esc(s)}</text>'
def card(w, h, c, label, body): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}" font-family="{FONT}"><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="12" fill="{c["card"]}" stroke="{c["line"]}"/>{body}</svg>\n'


def totals(s, c, m, W, p):
    """All-time public totals. A figure appears once there is something to count."""
    f = [(s["total"], "contribution"), (s["commits"], "public commit"), (s["repos"], "public repo"), (s["prs"], "pull request"), (s["issues"], "issue"), (s["stars"], "star earned"), (s["others"], "outside repo")]
    f = [(n, l if n == 1 else {"star earned": "stars earned"}.get(l, l + "s")) for n, l in f if n]
    cols = 2 if m else len(f); o = T(p, 38, "All time", 15, c["ink"], 600) + T(W - p, 38, f"since {s['since']}", 13, c["mut"], 400, "end")
    for i, (n, l) in enumerate(f):
        x, y = p + i % cols * (W - 2 * p) / cols, 78 + i // cols * 58
        o += T(x, y, f"{n:,}", 24, c["ink"], 600) + T(x, y + 20, l, 13, c["mut"])
    return o, 72 + -(-len(f) // cols) * 58 - 10, "All time: " + ", ".join(f"{n} {l}" for n, l in f) + "."


def activity(s, c, m, W, p):
    M = s["months"]; year = sum(n for _, n in M); o = T(p, 38, "Last 12 months", 15, c["ink"], 600)
    x0, x1, base, top = p, (W - p if m else 548), 184, 78; step = (x1 - x0) / 12; bw = step * .56; mx = max(max(n for _, n in M), 1)
    o += T(x1, 38, plural(year, "contribution"), 13, c["mut"], 400, "end")
    for i, (k, n) in enumerate(M):
        x = x0 + i * step + (step - bw) / 2; h = max(n / mx * (base - top), 3); cx = x + bw / 2
        o += f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="{min(3, h / 2):.1f}" fill="{(c["amber"] if n == mx else c["blue"]) if n else c["off"]}"/>' + T(cx, base + 20, k[0] if m else k, 12, c["mut"], 400, "middle") + (T(cx, base - h - 7, f"{n:,}", 12, c["ink"], 600, "middle") if n else "")
    yx, yy, yw = (p, 246, W - 2 * p) if m else (604, 38, W - p - 604); ys = list(s["years"].items())[-5:]; ym = max(max(n for _, n in ys), 1); o += T(yx, yy, "By year", 15, c["ink"], 600)
    for i, (y, n) in enumerate(ys):
        q = yy + 28 + i * (24 if m else 31); w = yw - 84
        o += T(yx, q + 4, y, 13, c["mut"]) + f'<rect x="{yx + 42}" y="{q - 4}" width="{w:.1f}" height="6" rx="3" fill="{c["off"]}"/>' + (f'<rect x="{yx + 42}" y="{q - 4}" width="{max(w * n / ym, 6):.1f}" height="6" rx="3" fill="{c["violet"]}"/>' if n else "") + T(yx + yw, q + 4, f"{n:,}", 13, c["ink"], 600, "end")
    fy = 400 if m else 240; f = [("Longest streak", plural(s["best"], "day")), ("Current streak", plural(s["cur"], "day"))]
    for i, (k, v) in enumerate(f):
        x = p + i * ((W - 2 * p) / 2 if m else 190); o += T(x, fy, k, 13, c["mut"]) + T(x, fy + 21, v, 15, c["ink"], 600)
    return o, fy + 42, f"{plural(year, 'contribution')} in the last 12 months. By year: " + ", ".join(f"{y} {n}" for y, n in ys) + f". Longest streak {f[0][1]}, current streak {f[1][1]}."


def languages(s, c, m, W, p):
    top = [a for a in s["langs"] if a[1] >= .01][:6]; rest = 1 - sum(v for _, v in top)
    pal = [c["blue"], c["violet"], c["amber"], c["silver"], c["bronze"], c["gold"]]; L = [(k, v, pal[i]) for i, (k, v) in enumerate(top)] + ([("Other", rest, c["mut"])] if rest > .005 else [])
    cols = 2 if m else len(L); o = T(p, 38, "Languages", 15, c["ink"], 600); note = "average share per public repo, not a skill level"; y0 = 20 if m else 0
    o += T(p, 57, note, 12, c["mut"]) if m else T(W - p, 38, note, 13, c["mut"], 400, "end")
    x = p; full = W - 2 * p - 3 * (len(L) - 1); sm = sum(v for _, v, _ in L)
    for k, v, col in L:
        w = full * v / sm; o += f'<rect x="{x:.1f}" y="{y0 + 58}" width="{w:.1f}" height="8" rx="{min(4, w / 2):.1f}" fill="{col}"/>'; x += w + 3
    for i, (k, v, col) in enumerate(L):
        x, y = p + i % cols * (W - 2 * p) / cols, y0 + 92 + i // cols * 40
        o += f'<circle cx="{x + 4}" cy="{y - 4.5}" r="4" fill="{col}"/>' + T(x + 15, y, k, 13, c["ink"], 600) + T(x + 15, y + 18, f"{v * 100:.1f}%", 13, c["mut"])
    return o, y0 + 90 + -(-len(L) // cols) * 40, "Average language share per public repository: " + ", ".join(f"{k} {v * 100:.1f}%" for k, v, _ in L) + "."


def dashboard(s, c, m):
    W = 340 if m else 846; p = 18 if m else 26; y = 0; o = ""; say = []
    for i, part in enumerate((totals, activity, languages)):
        g, h, t = part(s, c, m, W, p); o += (f'<path d="M{p} {y}H{W - p}" stroke="{c["hair"]}"/>' if i else "") + f'<g transform="translate(0 {y})">{g}</g>'; y += h; say.append(t)
    return card(W, y, c, " ".join(say), o)


TIERS = ("bronze", "silver", "gold")
AWARDS = [("Commits", "commits", (100, 500, 2000), "M4 12h5M15 12h5M12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6"), ("Contributions", "total", (100, 500, 2000), "M4 20V14M9.3 20V9M14.6 20v-8M20 20V4"),
          ("Repositories", "repos", (5, 20, 50), "M6 3h13v18H7.500A2.5 2.5 0 0 1 5 18.500v-14A1.5 1.5 0 0 1 6.5 3M5 18.500A2.5 2.5 0 0 1 7.5 16H19"), ("Languages", "nlang", (5, 10, 15), "M8 7l-5 5 5 5M16 7l5 5-5 5"),
          ("Longest streak", "best", (3, 7, 30), "M12 3c1 4 5.5 5.5 5.5 11a5.5 5.5 0 0 1-11 0c0-2 1-3.5 2-4.5 .5 1.5 1.2 2 2 2C11.5 8.5 10.5 6 12 3z"), ("Years on GitHub", "age", (1, 3, 5), "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18M12 7v5.300l3.5 2")]


def trophies(s, c, m):
    A = []
    for name, key, th, icon in AWARDS:
        n = s[key]; k = sum(n >= t for t in th)
        if k: A.append((name, n, k, th, icon))
    W = 340 if m else 846; p = 12 if m else 26; cols = 3 if m else max(len(A), 1); rows = -(-len(A) // cols); H = rows * 136 + 28; o = T(W / 2, H - 16, "Each ring fills toward the next tier: bronze, silver, gold", 12, c["mut"], 400, "middle")
    for i, (name, n, k, th, icon) in enumerate(A):
        cw = (W - 2 * p) / cols; x, y = p + (i % cols + .5) * cw, 46 + i // cols * 136; col = c[TIERS[k - 1]]; C = 2 * 3.14159 * 26
        t = 1 if k == 3 else (n - th[k - 1]) / (th[k] - th[k - 1]); t = max(t, .03)
        o += f'<circle cx="{x:.1f}" cy="{y}" r="26" fill="none" stroke="{c["off"]}" stroke-width="4"/><circle cx="{x:.1f}" cy="{y}" r="26" fill="none" stroke="{col}" stroke-width="4" stroke-linecap="round" stroke-dasharray="{C * t:.1f} {C:.1f}" transform="rotate(-90 {x:.1f} {y})"/>'
        o += f'<path transform="translate({x - 12:.1f} {y - 12})" d="{icon}" fill="none" stroke="{col}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
        o += T(x, y + 48, name, 12 if m else 14, c["ink"], 600, "middle") + T(x, y + 66, f"{TIERS[k - 1].title()} · {n:,}", 12 if m else 13, c["mut"], 400, "middle")
    return card(W, H, c, "Trophies: " + ", ".join(f"{a[0]} {TIERS[a[2] - 1]} ({a[1]})" for a in A), o)


if __name__ == "__main__":
    s = collect(); OUT.mkdir(exist_ok=True)
    old = OUT / "totals.json"; was = json.loads(old.read_text()) if old.exists() else {}
    if s["total"] < was.get("contributions", 0) * .5 or s["repos"] == 0:
        sys.exit("The new totals look wrong next to the last ones; the previous cards are kept.")
    files = {f"{f.__name__}{'-mobile' if m else ''}{'' if c is DARK else '-light'}.svg": re.sub(r"(\.\d)00\b", r"\1", f(s, c, m)) for f in (dashboard, trophies) for c in (DARK, LIGHT) for m in (False, True)}
    files["totals.json"] = json.dumps(dict(contributions=s["total"], commits=s["commits"], pull_requests=s["prs"], issues=s["issues"], stars=s["stars"], public_repositories=s["repos"], longest_streak=s["best"], by_year=s["years"]), indent=1) + "\n"
    for n, t in files.items(): (OUT / n).write_text(t, encoding="utf-8", newline="\n")
    print({k: v for k, v in s.items() if k not in ("months",)})
