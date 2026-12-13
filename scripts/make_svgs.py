"""Draws telecom / electronics / robotics SVGs from your GitHub contributions.
Test on your PC:  python make_svgs.py --demo
"""
import json, math, os, random, sys, urllib.request

NAME = "Pasindu Harsha"
TAGLINE = "Telecom, electronics and robotics"
USER = os.getenv("GH_USER", "pasinduh2002")
CYAN, COPPER, GREEN, TEXT = "#00C8FF", "#E8A03A", "#5CFF9D", "#E6F1F5"


def fetch():
    if "--demo" in sys.argv:
        random.seed(7)
        return [[random.choice([0, 0, 0, 1, 2, 4, 7]) for _ in range(7)] for _ in range(53)]
    query = """query($u:String!){user(login:$u){contributionsCollection{
      contributionCalendar{weeks{contributionDays{contributionCount}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"u": USER}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        sys.exit(data["errors"])
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [[d["contributionCount"] for d in w["contributionDays"]] for w in weeks]


def save(file, w, h, bg, body):
    os.makedirs("dist", exist_ok=True)
    with open("dist/" + file, "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" '
                f'font-family="Segoe UI, Arial, sans-serif">'
                f'<rect width="{w}" height="{h}" rx="12" fill="{bg}"/>{body}</svg>')


def tower(total):
    s = (f'<path d="M80 195L115 55L150 195M92 148H138M102 108H128M92 148L128 108M138 148L102 108'
         f'M80 195L138 148M150 195L92 148" stroke="{TEXT}" stroke-width="3" fill="none"/>'
         f'<circle cx="115" cy="52" r="6" fill="{COPPER}"/>')
    for i in range(3):  # radio waves
        s += (f'<circle cx="115" cy="52" r="10" fill="none" stroke="{CYAN}" stroke-width="2">'
              f'<animate attributeName="r" values="10;70" dur="3s" begin="{i}s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values="1;0" dur="3s" begin="{i}s" repeatCount="indefinite"/></circle>')
    for i, (label, y) in enumerate([("ESP32 node", 50), ("Robot", 110), ("FPGA board", 170)]):
        path = f"M122 55C330 55 420 {y} 660 {y}"
        s += (f'<path d="{path}" fill="none" stroke="#2F5666" stroke-dasharray="4 6"/>'
              f'<circle r="5" fill="{GREEN}"><animateMotion path="{path}" dur="2.4s" begin="{i*0.8}s" '
              f'repeatCount="indefinite"/></circle>'
              f'<rect x="660" y="{y-18}" width="150" height="36" rx="6" fill="#16323F" stroke="{CYAN}"/>'
              f'<text x="735" y="{y+5}" fill="{TEXT}" font-size="15" text-anchor="middle">{label}</text>')
    s += (f'<text x="220" y="145" fill="{TEXT}" font-size="30" font-weight="700">{NAME}</text>'
          f'<text x="220" y="170" fill="{CYAN}" font-size="16">{TAGLINE}</text>'
          f'<text x="220" y="194" fill="#9FB8C2" font-size="13">{total} contributions on air in the last year</text>')
    save("tower.svg", 850, 220, "#0B1A24", s)


def scope(weeks):
    totals = [sum(w) for w in weeks]
    peak = max(totals) or 1
    pts = [(25 + i * 800 / (len(totals) - 1), 175 - t / peak * 125) for i, t in enumerate(totals)]
    path = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    s = "".join(f'<path d="M{x} 40V185" stroke="#17402B"/>' for x in range(25, 826, 80))
    s += "".join(f'<path d="M25 {y}H825" stroke="#17402B"/>' for y in range(40, 186, 29))
    s += (f'<path d="{path}" pathLength="1000" fill="none" stroke="{GREEN}" stroke-width="2.5" '
          f'stroke-linejoin="round" stroke-dasharray="1000">'
          f'<animate attributeName="stroke-dashoffset" values="1000;0;0" keyTimes="0;0.8;1" dur="8s" '
          f'repeatCount="indefinite"/></path>'
          f'<text x="25" y="26" fill="{GREEN}" font-size="14">CH1: contributions per week</text>'
          f'<text x="825" y="26" fill="{GREEN}" font-size="14" text-anchor="end">Vpeak = {max(totals)}</text>')
    save("scope.svg", 850, 200, "#061610", s)


def robot(weeks):
    step, x0, y0, dur = 15.4, 25, 25, 45
    cells, points, dist = [], [], 0.0
    for c, week in enumerate(weeks):  # serpentine: down one column, up the next
        rows = list(range(7))
        if c % 2:
            rows.reverse()
        for r in rows:
            p = (x0 + c * step, y0 + r * step)
            if points:
                dist += math.dist(points[-1], p)
            points.append(p)
            if r < len(week):
                cells.append((p, week[r], dist))
    s = ""
    for (x, y), n, d in cells:
        colour = "#145C43" if n == 0 else COPPER if n < 4 else "#FFD36B"
        s += f'<rect x="{x-5:.1f}" y="{y-5:.1f}" width="10" height="10" rx="2" fill="{colour}">'
        if n:  # pad turns cyan once the robot has scanned it
            s += (f'<animate attributeName="fill" values="{colour};{CYAN}" keyTimes="0;{d/dist:.4f}" '
                  f'calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>')
        s += "</rect>"
    path = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    s += (f'<g><path d="M0 -9V-15" stroke="{TEXT}" stroke-width="2"/><circle cy="-16" r="2.5" fill="#FF5C5C"/>'
          f'<rect x="-13" y="-6" width="4" height="13" rx="2" fill="#8AA"/>'
          f'<rect x="9" y="-6" width="4" height="13" rx="2" fill="#8AA"/>'
          f'<rect x="-9" y="-9" width="18" height="17" rx="4" fill="{TEXT}"/>'
          f'<circle cx="-4" cy="-2" r="2.5" fill="{CYAN}"/><circle cx="4" cy="-2" r="2.5" fill="{CYAN}"/>'
          f'<animateMotion path="{path}" dur="{dur}s" repeatCount="indefinite"/></g>')
    save("robot.svg", 850, 140, "#0A2E22", s)


weeks = fetch()
tower(sum(map(sum, weeks)))
scope(weeks)
robot(weeks)
print("Done: dist/tower.svg, dist/scope.svg, dist/robot.svg")
