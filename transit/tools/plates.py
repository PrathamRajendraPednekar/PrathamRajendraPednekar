"""Five project plates: one miniature demonstration each. usage: python plates.py ADVERTISING.csv

Every scene is drawn once in a 560x400 box, then composed twice (desktop and phone).
"""
import csv, math, random, sys
from kit import *

ALERT = "#e08a6d"


def kf(name, stops, props="opacity"):
    return f"@keyframes {name}{{" + "".join(f"{p}{{{props}:{v}}}" if props else f"{p}{{{v}}}" for p, v in stops) + "}"


def bars(x, y, ws, lead=20, h=5, fill=HAIR2):
    return "".join(f'<rect x="{x}" y="{y + i * lead}" width="{w}" height="{h}" rx="2.5" fill="{fill}"/>' for i, w in enumerate(ws))


# ---- ClaimDost: a finding survives only if its quote is found in the policy
def claimdost():
    T = 16
    sheet = lambda x, y, w, h: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{RAISED}" stroke="{HAIR2}"/>'
    thread = "M206 126C300 126 262 236 352 236"
    lost = "M206 262C262 262 268 318 330 330C372 338 404 318 440 336"
    body = (sheet(8, 24, 216, 330) + sheet(330, 24, 222, 330) +
            text("Rejection letter", 26, 58, 20, "label", FAINT) + text("Policy", 348, 58, 20, "label", FAINT) +
            bars(26, 82, [150, 172]) + bars(26, 162, [172, 128, 164]) + bars(26, 290, [172, 140, 96]) +
            bars(348, 82, [178, 160, 184, 120]) + bars(348, 172, [184, 150]) + bars(348, 268, [170, 184, 132, 160]) +
            f'<rect class="hit" x="342" y="220" width="198" height="32" rx="3" fill="{CHAMP}"/>' +
            f'<g class="hitd">{text("24-month waiting", 351, 243, 21, "body", DEEP)}</g><g class="hitl">{text("24-month waiting", 351, 243, 21, "body", MUTED)}</g>' +
            text("Waiting period", 26, 133, 23, "heading", INK) + f'<path class="t1" pathLength="1" d="{thread}" fill="none" stroke="{CHAMP}" stroke-width="2.4" stroke-linecap="round"/>' +
            f'<circle class="d1" r="4.5" fill="{CHAMP}"/>' +
            f'<g class="gone">{text("Filed too late", 26, 269, 23, "heading", INK)}</g><path class="x2" pathLength="1" d="M24 262H176" stroke="{ALERT}" stroke-width="2" fill="none"/>' +
            f'<path class="t2" pathLength="1" d="{lost}" fill="none" stroke="{ALERT}" stroke-width="2" stroke-dasharray=".02 .02"/>' +
            f'<g class="ok">{text("quote found: shown", 552, 388, 21, "label", CHAMP, "end")}</g><g class="no">{text("no quote: dropped", 8, 388, 21, "label", ALERT)}</g>')
    css = (f".t1,.x2{{stroke-dasharray:1 1.1;stroke-dashoffset:1.05}}.t1{{animation:t1 {T}s infinite}}.x2{{animation:x2 {T}s infinite}}.t2{{opacity:0;animation:t2 {T}s infinite}}"
           "@keyframes t1{0%,6%{stroke-dashoffset:1.05;animation-timing-function:cubic-bezier(.3,0,.1,1)}22%,94%{stroke-dashoffset:0;opacity:1}99%,100%{stroke-dashoffset:0;opacity:0}}"
           "@keyframes x2{0%,58%{stroke-dashoffset:1.05;animation-timing-function:cubic-bezier(.2,.8,.2,1)}64%,94%{stroke-dashoffset:0;opacity:1}99%,100%{stroke-dashoffset:0;opacity:0}}"
           "@keyframes t2{0%,36%{opacity:0}42%,52%{opacity:.9}60%,100%{opacity:0}}"
           f".d1{{offset-path:path('{thread}');animation:d1 {T}s infinite}}@keyframes d1{{0%,6%{{offset-distance:0%;opacity:0;animation-timing-function:cubic-bezier(.3,0,.1,1)}}7%{{opacity:1}}22%{{offset-distance:100%;opacity:1}}26%,100%{{offset-distance:100%;opacity:0}}}}"
           f".hit,.hitd,.ok{{animation:hit {T}s infinite}}@keyframes hit{{0%,20%{{opacity:0}}25%,94%{{opacity:1}}99%,100%{{opacity:0}}}}.hitl{{animation:hl {T}s infinite}}@keyframes hl{{0%,20%{{opacity:1}}25%,94%{{opacity:0}}99%,100%{{opacity:1}}}}"
           f".gone{{animation:gone {T}s infinite}}@keyframes gone{{0%,60%{{opacity:1}}68%,94%{{opacity:.28}}100%{{opacity:1}}}}.no{{animation:no {T}s infinite}}@keyframes no{{0%,60%{{opacity:0}}66%,94%{{opacity:1}}99%,100%{{opacity:0}}}}")
    return body, css, ".t1,.x2{stroke-dashoffset:0}.hitl,.d1{opacity:0}.gone{opacity:.28}"


# ---- VitaLens: a pulse is pulled out of colour noise, or withheld
def vitalens():
    T, r, dots = 16, random.Random(2), ""
    sizes = {}                                               # dots of one size share a path: round-capped zero-length strokes
    for j in range(61):
        for i in range(47):
            u, v = (i - 23) / 23, (j - 30) / 30
            w = .82 * max(0, 1 - ((-v + .05) / 1.05) ** 2.6) ** .5 if v < .05 else .82 - .06 * v - .50 * max(0, (v - .34) / .66) ** 2.2
            if w <= 0 or abs(u) > w or v > .96:
                continue
            q = u / w
            z = math.sqrt(max(0, 1 - q * q))
            s = max(0, -.34 * q + .10 * -v + .88 * z) ** 1.5
            g = lambda x, y, a, b, p=4: math.exp(-min(math.hypot((abs(u) - x) / a, (v - y) / b) ** p, 50))
            c = lambda x, y, a, b, p=4: math.exp(-min(math.hypot((u - x) / a, (v - y) / b) ** p, 50))
            if v < -.56 + .26 * q * q - .12 * q or (abs(q) > .93 and v < 0):
                s *= .16                                             # hair
            s *= 1 - .55 * g(.33, -.07, .22, .12, 2)                 # sockets
            s *= 1 - .92 * g(.33, -.045, .135, .038)                 # eyes
            s *= 1 - .85 * g(.34, -.205, .20, .032)                  # brows
            s *= 1 - .50 * c(.10, .10, .045, .19)                    # shaded side of the nose
            s *= 1 - .85 * c(-.07, .285, .045, .022) - .85 * c(.07, .285, .045, .022)
            s *= 1 - .45 * c(0, .335, .13, .03)
            s *= 1 - .90 * c(0, .505, .235, .020)                    # mouth
            s *= 1 - .45 * c(0, .60, .15, .028)
            s *= 1 + .22 * c(-.01, .10, .045, .22)
            roi = (abs(u) < .42 and -.46 < v < -.28) or (.27 < abs(u) < .60 and .10 < v < .33)
            k = (roi, round(.7 + 4.3 * min(s, 1.1), 1) // .5 * .5)
            sizes.setdefault(k, []).append(f"M{122 + u * 134:.0f} {176 + v * 166:.0f}h0")
    for (roi, k), d in sorted(sizes.items()):
        dots += f'<path class="{"p" if roi else "q"}" stroke-width="{max(k, .8)}" d="{"".join(d)}"/>'
    beat = lambda t: math.exp(-((t - .28) / .085) ** 2) + .36 * math.exp(-((t - .56) / .11) ** 2)
    n, wave, raw = 8, [], []
    for i in range(0, 1281, 4):                              # two identical halves: slides by one half, forever
        ph = (i % 640) / 80
        wave.append(f"{i} {40 - 58 * (beat(ph % 1) - .22):.1f}")
    rr = random.Random(5)
    half = [rr.gauss(0, 1) for _ in range(160)]
    for i in range(320):
        ph = (i * 4 % 640) / 80
        raw.append(f"{i * 4} {30 - 9 * beat(ph % 1) + 12 * half[i % 160]:.1f}")
    body = (f'<g stroke="{SILVER}" stroke-linecap="round">{dots}</g>' +
            text("camera colour", 282, 62, 21, "label", FAINT) + text("pulse", 282, 206, 21, "label", FAINT) +
            '<g mask="url(#fade)">' + f'<g transform="translate(270 78)"><path class="sl amp" d="M{"L".join(raw)}" fill="none" stroke="{SILVER}" stroke-opacity=".75" stroke-width="1.4"/></g>'
            f'<g transform="translate(270 228)"><path class="sl wv" d="M{"L".join(wave)}" fill="none" stroke="{ALERT}" stroke-width="3" stroke-linejoin="round"/></g>'
            f'<path class="flat" d="M270 268H560" stroke="{HAIR2}" stroke-width="2" stroke-dasharray="3 9"/></g>' +
            f'<g class="good">{text("signal clear: reading shown", 282, 356, 21, "label", INK)}</g><g class="bad">{text("too noisy: reading withheld", 282, 356, 21, "label", ALERT)}</g>')
    defs = ('<linearGradient id="fg"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".12" stop-color="#fff"/><stop offset=".86" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            '<mask id="fade" maskUnits="userSpaceOnUse" x="270" y="0" width="290" height="400"><rect x="270" width="290" height="400" fill="url(#fg)"/></mask>')
    css = (f".sl{{animation:sl 8s linear infinite}}@keyframes sl{{to{{transform:translateX(-640px)}}}}.p{{stroke:#c98a76;animation:p 1s cubic-bezier(.2,.7,.3,1) infinite}}@keyframes p{{0%,18%{{stroke:#c0a097}}34%{{stroke:#f08a68}}100%{{stroke:#c0a097}}}}"
           f".amp{{animation:sl 8s linear infinite,am {T}s infinite}}@keyframes am{{0%,56%{{stroke-width:1.4;stroke:{SILVER}}}62%,92%{{stroke-width:3.4;stroke:{ALERT}}}98%,100%{{stroke-width:1.4;stroke:{SILVER}}}}}"
           f".wv{{animation:sl 8s linear infinite,wv {T}s infinite}}@keyframes wv{{0%,58%{{opacity:1}}64%,92%{{opacity:0}}98%,100%{{opacity:1}}}}"
           f".flat,.bad{{opacity:0;animation:fl {T}s infinite}}@keyframes fl{{0%,60%{{opacity:0}}66%,92%{{opacity:1}}97%,100%{{opacity:0}}}}.good{{animation:gd {T}s infinite}}@keyframes gd{{0%,57%{{opacity:1}}60%,97%{{opacity:0}}100%{{opacity:1}}}}")
    return body, css, "", defs


# ---- David AI: the action holds in orbit until this exact action is approved
def david():
    T = 16
    orbit = "M150 188A96 96 0 1 1 150 187.9"
    body = (f'<circle cx="246" cy="188" r="96" fill="none" stroke="{HAIR2}" stroke-width="1.2" stroke-dasharray="2 7"/>'
            f'<circle cx="246" cy="188" r="50" fill="url(#gl)"/><circle cx="246" cy="188" r="36" fill="url(#co)"/>'
            f'<path d="M20 188H150" stroke="{HAIR2}" stroke-width="1.2"/><path class="gate" d="M342 188H540" stroke="{ION}" stroke-width="2" pathLength="1"/>'
            f'<circle class="in" r="7" fill="{ION}"/><g class="orb"><circle cx="246" cy="92" r="16" fill="{ION}" opacity=".14"/><circle cx="246" cy="92" r="7" fill="{ION}"/></g><circle class="go" r="7" fill="{ION}"/>'
            + text("Send report", 8, 40, 25, "heading", INK) + text("to Asha", 8, 72, 25, "heading", INK) +
            f'<g class="ask"><rect x="372" y="60" width="180" height="92" rx="6" fill="{RAISED}" stroke="{HAIR2}"/>{text("This exact action?", 386, 88, 18, "body", MUTED)}'
            f'<rect class="btn" x="386" y="102" width="152" height="36" rx="4" fill="{ION}"/>{text("Approve", 462, 127, 21, "label", DEEP, "middle")}</g>'
            f'<circle class="tap" cx="462" cy="120" r="24" fill="none" stroke="{INK}" stroke-width="2"/>' +
            f'<g class="hold">{text("waiting for approval", 246, 340, 22, "label", FAINT, "middle")}</g><g class="sent">{text("approved once, sent once", 246, 340, 22, "label", ION, "middle")}</g>')
    defs = (f'<radialGradient id="gl"><stop offset=".6" stop-color="{ION}" stop-opacity=".34"/><stop offset="1" stop-color="{ION}" stop-opacity="0"/></radialGradient>'
            '<radialGradient id="co" cx=".28" cy=".3" r=".85"><stop offset="0" stop-color="#cfe6f5"/><stop offset=".38" stop-color="#4f86a8"/><stop offset=".78" stop-color="#0e1c29"/><stop offset="1" stop-color="#060a10"/></radialGradient>')
    # orbit: enters at 9 o'clock, 2.5 turns, leaves at 3 o'clock
    css = (f".in{{animation:in {T}s infinite}}@keyframes in{{0%{{transform:translate(20px,188px);opacity:0;animation-timing-function:cubic-bezier(.3,0,.7,1)}}2%{{opacity:1}}10%{{transform:translate(150px,188px);opacity:1}}10.1%,100%{{transform:translate(150px,188px);opacity:0}}}}"
           f".orb{{transform-origin:246px 188px;animation:orb {T}s linear infinite}}@keyframes orb{{0%,10%{{transform:rotate(-90deg);opacity:0}}10.1%{{transform:rotate(-90deg);opacity:1}}70%{{transform:rotate(810deg);opacity:1}}70.1%,100%{{transform:rotate(810deg);opacity:0}}}}"
           f".go{{animation:go {T}s infinite}}@keyframes go{{0%,70%{{transform:translate(342px,188px);opacity:0}}70.1%{{transform:translate(342px,188px);opacity:1;animation-timing-function:cubic-bezier(.3,0,.2,1)}}82%{{transform:translate(540px,188px);opacity:1}}88%,100%{{transform:translate(540px,188px);opacity:0}}}}"
           f".gate{{stroke-dasharray:1 1;stroke-dashoffset:1;animation:gate {T}s infinite}}@keyframes gate{{0%,60%{{stroke-dashoffset:1;opacity:1;animation-timing-function:cubic-bezier(.2,.8,.2,1)}}68%,88%{{stroke-dashoffset:0;opacity:1}}95%,100%{{stroke-dashoffset:0;opacity:0}}}}"
           f".ask{{animation:ask {T}s infinite}}@keyframes ask{{0%,14%{{opacity:0;transform:translateY(8px);animation-timing-function:cubic-bezier(.2,.8,.2,1)}}20%,64%{{opacity:1;transform:none}}70%,100%{{opacity:0;transform:none}}}}"
           f".tap{{transform-origin:462px 120px;opacity:0;animation:tap {T}s infinite}}@keyframes tap{{0%,55%{{opacity:0;transform:scale(.3)}}57%{{opacity:.9}}63%,100%{{opacity:0;transform:scale(1.7)}}}}"
           f".hold{{animation:hold {T}s infinite}}@keyframes hold{{0%,12%{{opacity:0}}18%,58%{{opacity:1}}62%,100%{{opacity:0}}}}.sent{{opacity:0;animation:sent {T}s infinite}}@keyframes sent{{0%,64%{{opacity:0}}70%,92%{{opacity:1}}98%,100%{{opacity:0}}}}")
    return body, css, ".in,.go{opacity:0}.gate{stroke-dashoffset:1}", defs


# ---- Marketing Intelligence: one fixed budget, three splits, three forecasts (real data, least squares)
def solve(A, b):
    n = len(b)
    M = [r[:] + [v] for r, v in zip(A, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda q: abs(M[q][i])); M[i], M[p] = M[p], M[i]
        for q in range(n):
            if q != i:
                f = M[q][i] / M[i][i]; M[q] = [a - f * c for a, c in zip(M[q], M[i])]
    return [M[i][n] / M[i][i] for i in range(n)]


def marketing():
    rows = [{k.strip().lower(): float(v) for k, v in r.items() if k and k.strip().lower() in ("tv", "radio", "newspaper", "sales")} for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig"))]
    feat = lambda tv, ra, ne: [1, tv, ra, ne, tv * ra]
    X, Y = [feat(r["tv"], r["radio"], r["newspaper"]) for r in rows], [r["sales"] for r in rows]
    A = [[sum(a[i] * a[j] for a in X) for j in range(5)] for i in range(5)]
    beta = solve(A, [sum(a[i] * y for a, y in zip(X, Y)) for i in range(5)])
    total, splits = 240, [(200, 5, 35), (150, 25, 65), (200, 35, 5)]
    pred = [sum(b * f for b, f in zip(beta, feat(*s))) for s in splits]
    print("campaigns", len(rows), "forecasts", [round(p, 1) for p in pred])
    T, x0, w, y0, h = 15, 40, 512, 232, 210
    px, py = lambda tv: x0 + w * tv / 300, lambda s: y0 - h * s / 28
    dots = "".join(f'<circle cx="{px(r["tv"]):.0f}" cy="{py(r["sales"]):.0f}" r="{1.6 + r["radio"] / 16:.1f}"/>' for r in rows)
    seq = [("0%,26%", 0), ("34%,59%", 1), ("67%,92%", 2), ("100%", 0)]
    ease = "animation-timing-function:cubic-bezier(.5,0,.1,1)"
    css, body = "", (f'<path d="M{x0} 14V{y0}H{x0 + w}" fill="none" stroke="{HAIR2}"/><g fill="{SILVER}" fill-opacity=".30">{dots}</g>' +
                     text("sales", x0 + 10, 26, 20, "label", FAINT) + text("TV spend", x0 + w, y0 + 25, 20, "label", FAINT, "end"))
    css += "@keyframes mk{" + "".join(f"{p}{{transform:translate({px(splits[i][0]):.0f}px,{py(pred[i]):.0f}px);{ease}}}" for p, i in seq) + f"}}.mk{{animation:mk {T}s infinite}}"
    body += f'<g class="mk"><circle r="17" fill="{CHAMP}" opacity=".18"/><circle r="7.5" fill="{CHAMP}"/><path d="M0 11V22" stroke="{CHAMP}" stroke-width="2"/></g>'
    names, cols, bx, bw = ["TV", "Radio", "Newspaper"], [CHAMP, ION, FAINT], x0, w
    # stacked bar: three full-width rects revealed by translation, clipped to the bar
    body += '<g clip-path="url(#bar)">'
    for j in (2, 1, 0):
        ends = [sum(s[: j + 1]) / total * bw for s in splits]
        css += f"@keyframes b{j}{{" + "".join(f"{p}{{transform:translateX({ends[i] - bw:.1f}px);{ease}}}" for p, i in seq) + f"}}.b{j}{{animation:b{j} {T}s infinite}}"
        body += f'<rect class="b{j}" x="{bx}" y="300" width="{bw}" height="26" fill="{cols[j]}"/>'
        body += f'<rect class="b{j}" x="{bx + bw - 2}" y="300" width="2" height="26" fill="{VOID}"/>'
    body += "</g>"
    lx = bx
    for nme, c in zip(names, cols):
        body += f'<rect x="{lx}" y="346" width="13" height="13" rx="2" fill="{c}"/>' + text(nme, lx + 21, 359, 20, "label", MUTED)
        lx += width(nme, 20, "label") + 48
    body += text("same budget", bx, 288, 20, "label", FAINT)
    for i, p in enumerate(pred):
        body += f'<g class="v v{i}">{text(f"forecast {p:.1f}", bx + bw, 288, 24, "heading", CHAMP, "end")}</g>'
    css += (f".v{{opacity:0;animation-duration:{T}s;animation-iteration-count:infinite}}.v0{{animation-name:v0}}.v1{{animation-name:v1}}.v2{{animation-name:v2}}"
            "@keyframes v0{0%,26%{opacity:1}29%,97%{opacity:0}100%{opacity:1}}@keyframes v1{0%,31%{opacity:0}34%,59%{opacity:1}62%,100%{opacity:0}}@keyframes v2{0%,64%{opacity:0}67%,92%{opacity:1}95%,100%{opacity:0}}")
    defs = f'<clipPath id="bar"><rect x="{bx}" y="300" width="{bw}" height="26" rx="4"/></clipPath>'
    still = f".mk{{transform:translate({px(splits[2][0]):.0f}px,{py(pred[2]):.0f}px)}}.v2{{opacity:1}}" + "".join(f".b{j}{{transform:translateX({sum(splits[2][:j + 1]) / total * bw - bw:.1f}px)}}" for j in range(3))
    return body, css, still, defs


# ---- CricEra: 335 careers scattered, then sorted into five formats around a pitch
def cricera():
    T, r, k = 18, random.Random(11), 0
    names, counts = ["Test", "ODI", "T20I", "IPL", "First-class"], [43, 55, 67, 79, 91]     # even spacing, 335 in all
    cols = ["#f2ebdf", "#e6c792", "#c9a46c", "#8fc0d8", "#7f9f8a"]
    cx, cy, body = 205, 196, ""
    body += f'<ellipse cx="{cx}" cy="{cy}" rx="200" ry="190" fill="#0b1512"/><rect x="{cx - 9}" y="{cy - 27}" width="18" height="54" rx="1.5" fill="#6d5f48"/><path d="M{cx - 9} {cy - 20}h18M{cx - 9} {cy + 20}h18" stroke="{INK}" stroke-width="1"/>'
    for i, n in enumerate(counts):
        R_ = 60 + i * 31
        g = ""
        for j in range(n):
            a = 2 * math.pi * j / n
            x, y = R_ * math.cos(a), R_ * .95 * math.sin(a)
            sr, sa = 186 * math.sqrt(r.random()), r.uniform(0, 6.283)
            g += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.7" style="--x:{sr * math.cos(sa) - x:.0f}px;--y:{sr * math.sin(sa) - y:.0f}px;animation-delay:{-T + i * .28 + r.random() * .5:.2f}s"/>'
            k += 1
        body += f'<g transform="translate({cx} {cy})"><g class="o o{i}" fill="{cols[i]}">{g}</g></g>'
        ty = 92 + i * 46
        body += f'<g class="n" style="animation-delay:{-T + i * .28:.2f}s"><circle cx="432" cy="{ty - 7}" r="5" fill="{cols[i]}"/>{text(names[i], 448, ty, 21, "heading", INK)}</g>'
    assert k == 335
    css = (f".o circle{{animation:st {T}s cubic-bezier(.6,0,.1,1) infinite}}@keyframes st{{0%,14%{{transform:translate(var(--x),var(--y))}}32%,86%{{transform:none}}100%{{transform:translate(var(--x),var(--y))}}}}"
           + "".join(f".o{i}{{animation:sp {90 + i * 34}s linear infinite{' reverse' if i % 2 else ''}}}" for i in range(5)) + "@keyframes sp{to{transform:rotate(360deg)}}"
           f".n{{animation:n {T}s infinite}}@keyframes n{{0%,22%{{opacity:.3}}32%,86%{{opacity:1}}98%,100%{{opacity:.3}}}}")
    return body, css, ""


PLATES = [
    ("claimdost", "ClaimDost", ["Reads a rejected health claim.", "Keeps only findings it can quote."], claimdost,
     "ClaimDost demonstration: one finding is traced to an exact policy quote and kept; another finds no quote and is dropped."),
    ("vitalens", "VitaLens", ["A pulse from the colour of", "your face, or no number at all."], vitalens,
     "VitaLens demonstration: a pulse is recovered from camera colour, then withheld when the signal is too noisy."),
    ("david", "David AI", ["A desktop agent that acts", "only after you approve."], david,
     "David AI demonstration: an action holds in orbit until the exact action is approved, then runs once."),
    ("marketing", "Marketing Intelligence", ["One budget, split three ways.", "Watch the forecast move."], marketing,
     "Marketing Intelligence demonstration: the same budget split differently across TV, radio and newspaper changes forecast sales over 200 real data points."),
    ("cricera", "CricEra", ["335 cricket careers,", "sorted by format."], cricera,
     "CricEra demonstration: 335 dots, one for each published player, settle from a scatter into five format rings around a cricket pitch. Ring sizes are illustrative."),
]

if __name__ == "__main__":
    for i, (slug, name, desc, fn, label) in enumerate(PLATES):
        got = fn()
        body, css, still, defs = (*got, "")[:4]
        flip = i % 2
        tx, sx = (676, 48) if flip else (56, 592)
        parts = name.split(" ") if len(name) > 12 else [name]
        ty = 196 - (len(parts) - 1) * 34
        head = lines(parts, tx - 3, ty, 62, 66, cut="display") + lines(desc, tx, ty + (len(parts) - 1) * 66 + 56, 25, 36, fill=MUTED)
        rule = f'<path d="M0 .5H1200" stroke="{HAIR}"/>'
        save(f"{slug}.svg", svg(1200, 440, label, f'<g transform="translate({sx} 26)">{body}</g>' + head, css, defs, still))
        yy = 78 + (len(parts) - 1) * 62
        head = lines(parts, 37, 78, 62, 62, cut="display") + lines(desc, 40, yy + 48, 30, 40, fill=MUTED)
        save(f"{slug}-mobile.svg", svg(640, yy + 540, label, f'<g transform="translate(40 {yy + 124})">{body}</g>' + head, css, defs, still))
