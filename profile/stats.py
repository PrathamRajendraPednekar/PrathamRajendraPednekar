"""Draws the GitHub cards from live, public GitHub data. Standard library only.

Every figure is read from GitHub. If any request fails or looks wrong, the script stops before
writing, so the last good cards stay in place. usage: python profile/stats.py
"""
import datetime as dt, json, os, pathlib, re, sys, time, urllib.parse, urllib.request

LOGIN = os.environ.get("GITHUB_REPOSITORY_OWNER", "PrathamRajendraPednekar")
OUT = pathlib.Path(__file__).parent / "cards"
TOKEN = os.environ.get("GITHUB_TOKEN")
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
DARK = dict(card="#0D1117", line="#30363D", ink="#E6EDF3", mut="#8B949E", blue="#58A6FF", violet="#A371F7", ember="#FF9668", off="#21262D", hair="#21262D", bronze="#D39A6A", silver="#B8C4D4", gold="#E8C15A")
LIGHT = dict(card="#FFFFFF", line="#D1D9E0", ink="#1F2328", mut="#59636E", blue="#0969DA", violet="#8250DF", ember="#C4501B", off="#EAEEF2", hair="#EAEEF2", bronze="#9A5B2B", silver="#5F6E82", gold="#8A6500")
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
    start = today - dt.timedelta((today.weekday() + 1) % 7 + 52 * 7)          # 53 weeks, Sunday first, as GitHub draws them
    weeks = [(start + dt.timedelta(7 * i), sum(days.get((start + dt.timedelta(7 * i + j)).isoformat(), 0) for j in range(7))) for i in range(53)]
    others = 0
    if TOKEN:
        r = get(f"{api}/graphql", json.dumps({"query": "query($l:String!){user(login:$l){repositoriesContributedTo(contributionTypes:[COMMIT,PULL_REQUEST,ISSUE],privacy:PUBLIC){totalCount}}}", "variables": {"l": LOGIN}}).encode())
        others = ((r.get("data") or {}).get("user") or {}).get("repositoriesContributedTo", {}).get("totalCount", 0)
    return dict(since=since, today=today, years=years, total=sum(years.values()), best=best, cur=cur, weeks=weeks, repos=len(repos), stars=sum(r["stargazers_count"] for r in repos),
                commits=count("commits", f"author:{LOGIN}"), prs=count("issues", f"author:{LOGIN} type:pr"), issues=count("issues", f"author:{LOGIN} type:issue"), others=others,
                langs=sorted(((k, v / tot) for k, v in share.items()), key=lambda a: -a[1]), nlang=len(seen), age=(today - dt.date.fromisoformat(user["created_at"][:10])).days // 365)


esc = lambda s: str(s).replace("&", "&amp;").replace("<", "&lt;")
plural = lambda n, s: f"{n:,} {s}" + ("" if n == 1 else "s")
def T(x, y, s, size, fill, w=400, a="start"): return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{a}">{esc(s)}</text>'
def card(w, h, c, label, body): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}" font-family="{FONT}"><rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="10" fill="{c["card"]}" stroke="{c["line"]}"/>{body}</svg>\n'


def activity(s, c, m):
    W, H = (400, 470) if m else (840, 316); p = 20 if m else 28; o = ""
    year = sum(n for _, n in s["weeks"])
    o += T(p, 38, "Contributions, last 12 months", 16, c["ink"], 600) + T(W - p if m else 560, 38, f"{year:,}", 16, c["blue"], 600, "end")
    x0, x1, base, top = p, (W - p if m else 560), 190, 66; step = (x1 - x0) / 53; mx = max(max(n for _, n in s["weeks"]), 1); prev = None
    peak = max(range(53), key=lambda i: s["weeks"][i][1])
    for i, (d, n) in enumerate(s["weeks"]):
        h = max((n / mx) ** .5 * (base - top), 2.5); x = x0 + i * step
        o += f'<rect x="{x:.1f}" y="{base - h:.1f}" width="{step * .68:.1f}" height="{h:.1f}" rx="1.5" fill="{c["blue"] if n else c["off"]}"/>'
        mid = d + dt.timedelta(6)
        if mid.month != prev and i < 51:
            if prev is not None and (not m or mid.month % 2): o += T(x, base + 20, MON[mid.month - 1], 12, c["mut"])
            prev = mid.month
    px = x0 + peak * step; right = px < (x0 + x1) / 2
    o += T(px + (step + 4 if right else -5), top + 10, f"busiest week: {s['weeks'][peak][1]}", 12, c["ink"], 400, "start" if right else "end")
    # each year, side by side
    yx, yy, yw = (p, 250, W - 2 * p) if m else (610, 38, W - p - 610)
    o += T(yx, yy, "By year", 16, c["ink"], 600); ys = list(s["years"].items())[-5:]; ym = max(max(n for _, n in ys), 1)
    if not m: o += f'<path d="M585 24V212" stroke="{c["hair"]}"/>'
    for i, (y, n) in enumerate(ys):
        q = yy + 30 + i * 33.5 if not m else yy + 28 + i * 24; bw = yw - 88
        o += T(yx, q + 4, y, 13, c["mut"]) + f'<rect x="{yx + 44}" y="{q - 5}" width="{bw:.1f}" height="8" rx="4" fill="{c["off"]}"/>' + (f'<rect x="{yx + 44}" y="{q - 5}" width="{max(bw * n / ym, 8):.1f}" height="8" rx="4" fill="{c["violet"]}"/>' if n else "") + T(yx + yw, q + 4, f"{n:,}", 13, c["ink"], 600, "end")
    fy = 400 if m else 234; o += f'<path d="M{p} {fy}H{W - p}" stroke="{c["hair"]}"/>'
    f = [("Current streak", plural(s["cur"], "day")), ("Longest streak", plural(s["best"], "day")), (f"Since {s['since']}", plural(s["total"], "contribution"))]; cw = [0, .31, .60] if m else [0, .333, .667]
    for (k, v), t in zip(f, cw):
        x = p + t * (W - 2 * p); o += T(x, fy + (30 if m else 34), k, 12 if m else 13, c["mut"]) + T(x, fy + (50 if m else 58), v, 14 if m else 18, c["ink"], 600)
    return card(W, H, c, f"{year} contributions in the last 12 months; {s['total']} since {s['since']}. Current streak {plural(s['cur'], 'day')}, longest {plural(s['best'], 'day')}.", o)


def overview(s, c, m):
    """All-time public totals. A figure appears once there is something to count."""
    f = [(s["commits"], "public commit"), (s["repos"], "public repo"), (s["prs"], "pull request"), (s["issues"], "issue"), (s["stars"], "star earned"), (s["others"], "outside repo")]
    f = [(n, l if n == 1 else {"star earned": "stars earned"}.get(l, l + "s")) for n, l in f if n]; f.append((s["nlang"], "languages used"))
    W = 400 if m else 840; p = 20 if m else 28; cols = 2 if m else len(f); rows = -(-len(f) // cols); H = 58 + rows * 58 + (6 if m else 0)
    o = T(p, 38, "All time", 16, c["ink"], 600)
    for i, (n, l) in enumerate(f):
        x, y = p + i % cols * (W - 2 * p) / cols, 78 + i // cols * 58
        o += T(x, y, f"{n:,}", 24, c["ink"], 600) + T(x, y + 20, l, 13, c["mut"])
    return card(W, H, c, "All time: " + ", ".join(f"{n} {l}" for n, l in f), o)


def languages(s, c, m):
    top = [a for a in s["langs"] if a[1] >= .01][:6]; rest = 1 - sum(v for _, v in top); W = 400 if m else 840; p = 20 if m else 28
    pal = [c["blue"], c["violet"], c["ember"], "#2DA58E", "#D6409F", "#C99A1E"]; L = [(k, v, pal[i]) for i, (k, v) in enumerate(top)] + ([("Other", rest, c["mut"])] if rest > .005 else [])
    cols = 2 if m else min(len(L), 7); rows = -(-len(L) // cols); H = 108 + rows * 40 + (18 if m else 0); o = T(p, 38, "Languages in my public repositories", 16, c["ink"], 600); y0 = 0
    note = "average share per repository; not a skill level"
    if m: o += T(p, 58, note, 12, c["mut"]); y0 = 18
    else: o += T(W - p, 38, note, 13, c["mut"], 400, "end")
    x = p; full = W - 2 * p - 3 * (len(L) - 1); sm = sum(v for _, v, _ in L)
    for k, v, col in L:
        w = full * v / sm; o += f'<rect x="{x:.1f}" y="{y0 + 60}" width="{w:.1f}" height="12" rx="{min(3, w / 2):.1f}" fill="{col}"/>'; x += w + 3
    for i, (k, v, col) in enumerate(L):
        x, y = p + i % cols * (W - 2 * p) / cols, y0 + 102 + i // cols * 40
        o += f'<circle cx="{x + 5}" cy="{y - 4}" r="5" fill="{col}"/>' + T(x + 17, y, k, 13, c["ink"], 600) + T(x + 17, y + 18, f"{v * 100:.1f}%", 13, c["mut"])
    return card(W, H, c, "Average language share per public repository: " + ", ".join(f"{k} {v * 100:.1f}%" for k, v, _ in L), o)


TIERS = ("bronze", "silver", "gold")
AWARDS = [("Commits", "commits", (100, 500, 2000), "M4 12h5M15 12h5M12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6"), ("Contributions", "total", (100, 500, 2000), "M4 20V14M9.3 20V9M14.6 20v-8M20 20V4"),
          ("Repositories", "repos", (5, 20, 50), "M6 3h13v18H7.500A2.5 2.5 0 0 1 5 18.500v-14A1.5 1.5 0 0 1 6.5 3M5 18.500A2.5 2.5 0 0 1 7.5 16H19"), ("Languages", "nlang", (5, 10, 15), "M8 7l-5 5 5 5M16 7l5 5-5 5"),
          ("Longest streak", "best", (3, 7, 30), "M12 3c1 4 5.5 5.5 5.5 11a5.5 5.5 0 0 1-11 0c0-2 1-3.5 2-4.5 .5 1.5 1.2 2 2 2C11.5 8.5 10.5 6 12 3z"), ("Years on GitHub", "age", (1, 3, 5), "M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18M12 7v5.300l3.5 2")]


def trophies(s, c, m):
    A = []
    for name, key, th, icon in AWARDS:
        n = s[key]; k = sum(n >= t for t in th)
        if k: A.append((name, n, k, th, icon))
    W = 400 if m else 840; p = 20 if m else 28; cols = 3 if m else max(len(A), 1); rows = -(-len(A) // cols); H = 62 + rows * 146; o = T(p, 38, "Trophies", 16, c["ink"], 600)
    if not m: o += T(W - p, 38, "the ring fills toward the next tier", 13, c["mut"], 400, "end")
    for i, (name, n, k, th, icon) in enumerate(A):
        cw = (W - 2 * p) / cols; x, y = p + (i % cols + .5) * cw, 96 + i // cols * 146; col = c[TIERS[k - 1]]; C = 2 * 3.14159 * 30
        t = 1 if k == 3 else (n - th[k - 1]) / (th[k] - th[k - 1]); t = max(t, .03)
        o += f'<circle cx="{x:.1f}" cy="{y}" r="30" fill="none" stroke="{c["off"]}" stroke-width="5"/><circle cx="{x:.1f}" cy="{y}" r="30" fill="none" stroke="{col}" stroke-width="5" stroke-linecap="round" stroke-dasharray="{C * t:.1f} {C:.1f}" transform="rotate(-90 {x:.1f} {y})"/>'
        o += f'<path transform="translate({x - 12:.1f} {y - 12})" d="{icon}" fill="none" stroke="{col}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
        o += T(x, y + 54, name, 13 if m else 14, c["ink"], 600, "middle") + T(x, y + 73, f"{TIERS[k - 1].title()} · {n:,}", 13, c["mut"], 400, "middle")
    return card(W, H, c, "Trophies: " + ", ".join(f"{a[0]} {TIERS[a[2] - 1]} ({a[1]})" for a in A), o)


if __name__ == "__main__":
    s = collect(); OUT.mkdir(exist_ok=True)
    old = OUT / "totals.json"; was = json.loads(old.read_text()) if old.exists() else {}
    if s["total"] < was.get("contributions", 0) * .5 or s["repos"] == 0:
        sys.exit("The new totals look wrong next to the last ones; the previous cards are kept.")
    files = {f"{f.__name__}{'-mobile' if m else ''}{'' if c is DARK else '-light'}.svg": re.sub(r"(\.\d)00\b", r"\1", f(s, c, m)) for f in (activity, overview, languages, trophies) for c in (DARK, LIGHT) for m in (False, True)}
    files["totals.json"] = json.dumps(dict(contributions=s["total"], commits=s["commits"], pull_requests=s["prs"], issues=s["issues"], stars=s["stars"], public_repositories=s["repos"], longest_streak=s["best"], by_year=s["years"]), indent=1) + "\n"
    for n, t in files.items(): (OUT / n).write_text(t, encoding="utf-8", newline="\n")
    print({k: v for k, v in s.items() if k not in ("weeks",)})
