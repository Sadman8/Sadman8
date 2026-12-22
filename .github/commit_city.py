"""Draw assets/commit-city.svg: one building per week, from real contributions."""
import json, math, random, subprocess, sys
from datetime import date
from pathlib import Path

LOGIN = "Sadman8"
OUT = Path(__file__).resolve().parent.parent / "assets" / "commit-city.svg"
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
GROUND, TOP = 392, 230


def fetch():
    r = subprocess.run(["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"login={LOGIN}"],
                       check=True, capture_output=True, text=True)
    return json.loads(r.stdout)["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def summary(days):
    """days: [(date, count)] in order. Today without a commit doesn't break the streak."""
    best = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    tail = days[:-1] if days and not days[-1][1] else days
    now = 0
    for _, n in reversed(tail):
        if not n:
            break
        now += 1
    return {"active": sum(1 for _, n in days if n), "best": best, "now": now, "top": max((n for _, n in days), default=0)}


def draw(cal):
    rng = random.Random(8)
    weeks = [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in cal["weeks"]]
    days = [d for w in weeks for d in w]
    s = summary(days)
    totals = [sum(n for _, n in w) for w in weeks]
    peak = max(totals + [1])
    step = 1120 / max(len(weeks), 1)
    bw = step - 3
    out, seen = [], None
    for i, (w, t) in enumerate(zip(weeks, totals)):
        x = 40 + i * step
        h = 10 + TOP * math.sqrt(t / peak) if t else 7
        y = GROUND - h
        hot = t >= peak * .5
        edge = "#f472b6" if hot else "#22d3ee" if t else "#3b2a66"
        g = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="url(#{"hot" if hot else "bld"})" stroke="{edge}" stroke-width="1.5"/>']
        slots = [(cx, cy) for cy in range(int(GROUND - 13), int(y + 5), -11) for cx in (x + 3.2, x + bw - 7.2)]
        lit = set(rng.sample(range(len(slots)), min(t, len(slots))))  # one lit window per contribution
        for k, (cx, cy) in enumerate(slots):
            cls = f' class="w w{k % 3}"' if k in lit and rng.random() < .3 else ""
            g.append(f'<rect{cls} x="{cx:.1f}" y="{cy}" width="4" height="6" fill="{"#fde68a" if k in lit else "#2b1d52"}"/>')
        if hot:
            g.append(f'<path d="M{x + bw / 2:.1f} {y:.1f}V{y - 16:.1f}" stroke="{edge}" stroke-width="2"/><circle class="w" cx="{x + bw / 2:.1f}" cy="{y - 18:.1f}" r="3" fill="#fb7185"/>')
        out.append(f'<g class="up" style="animation-delay:{i * .025:.2f}s">{"".join(g)}</g>')
        m = date.fromisoformat(w[0][0]).month
        if m != seen and i < len(weeks) - 2 and (seen is not None or i == 0):
            if i != 1:
                out.append(f'<text class="m" x="{x:.1f}" y="446" font-size="15" fill="#8b7bb8">{MONTHS[m - 1]}</text>')
        seen = m
    stars = "".join(f'<circle class="w w{i % 3}" cx="{rng.randint(20, 1180)}" cy="{rng.randint(100, 260)}" r="{rng.choice([1, 1.5, 2])}" fill="#e9d5ff"/>' for i in range(60))
    facts = [(f'{cal["totalContributions"]:,}', "contributions this year"), (s["active"], "active days"),
             (s["now"], "day streak now"), (s["best"], "longest streak"), (s["top"], "best single day")]
    head = "".join(f'<g transform="translate({40 + i * 232} 0)"><text class="s" y="58" font-size="38" font-weight="800" fill="#fff">{a}</text><text class="s" y="82" font-size="15" fill="#c4b5fd">{b}</text></g>' for i, (a, b) in enumerate(facts))
    cars = "".join(f'<rect class="{c}" style="animation-duration:{d}s;animation-delay:-{o}s" y="{y}" width="26" height="3" rx="1.5" fill="{f}"/>'
                   for c, d, o, y, f in [("cr", 9, 0, 409, "#fde68a"), ("cr", 9, 4, 409, "#fde68a"), ("cr", 13, 7, 409, "#fff"), ("cl", 11, 2, 419, "#fb7185"), ("cl", 11, 7, 419, "#fb7185"), ("cl", 15, 10, 419, "#f43f5e")])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 464" width="1200" height="464" role="img" aria-label="A neon city where each building is one week of contributions. {cal["totalContributions"]} contributions this year, {s["active"]} active days, longest streak {s["best"]} days.">
<style>.s{{font-family:'Segoe UI',Inter,'Noto Sans',Helvetica,Arial,sans-serif}}.m{{font-family:'Fira Code',Consolas,Menlo,monospace}}
.up{{transform-origin:0 {GROUND}px;animation:up .9s cubic-bezier(.2,.9,.3,1.1) both}}@keyframes up{{from{{transform:scaleY(0)}}}}
.w{{animation:w 3.4s ease-in-out infinite}}.w1{{animation-delay:-1.1s}}.w2{{animation-delay:-2.3s}}@keyframes w{{50%{{opacity:.25}}}}
.cr{{animation:cr linear infinite}}.cl{{animation:cl linear infinite}}@keyframes cr{{from{{transform:translateX(-40px)}}to{{transform:translateX(1220px)}}}}@keyframes cl{{from{{transform:translateX(1220px)}}to{{transform:translateX(-40px)}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#0b0716"/><stop offset=".6" stop-color="#1c0f42"/><stop offset=".86" stop-color="#5b1f7a"/></linearGradient>
<linearGradient id="bld" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#231a4d"/><stop offset="1" stop-color="#0d0920"/></linearGradient><linearGradient id="hot" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#6d28d9"/><stop offset="1" stop-color="#1c0f42"/></linearGradient>
<linearGradient id="moon" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#c084fc"/><stop offset="1" stop-color="#4c1d95"/></linearGradient><filter id="b" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="26"/></filter><clipPath id="c"><rect width="1200" height="464" rx="22"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="1200" height="464" fill="url(#sky)"/><circle cx="330" cy="235" r="74" fill="#a855f7" opacity=".6" filter="url(#b)"/><circle cx="330" cy="235" r="62" fill="url(#moon)"/>{stars}{head}
{"".join(o for o in out if not o.startswith("<text"))}
<rect y="{GROUND}" width="1200" height="80" fill="#07050e"/><path d="M0 {GROUND}H1200" stroke="#a855f7" stroke-width="2"/><path d="M0 415.500H1200" stroke="#4c2a92" stroke-width="1.5" stroke-dasharray="16 14"/>{cars}
{"".join(o for o in out if o.startswith("<text"))}</g>
<rect x="1.500" y="1.500" width="1197" height="461" rx="21" fill="none" stroke="#7c3aed" stroke-width="3"/></svg>
'''


if __name__ == "__main__":
    OUT.write_text(draw(fetch()))
