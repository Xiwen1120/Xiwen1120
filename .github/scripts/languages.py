import json, math, os, html, urllib.request

USER = "Xiwen1120"
TOKEN = os.environ["GH_TOKEN"]
TOP_N = 10          # how many languages to show
LOOP = False        # True: replays every 7s. False: plays once.

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false, first: 100) {
      nodes {
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""

req = urllib.request.Request(
    "https://api.github.com/graphql",
    data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
    headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
)
repos = json.load(urllib.request.urlopen(req))["data"]["user"]["repositories"]["nodes"]

# collect per-language data
langs = {}
grand_total = 0
for r in repos:
    edges = r["languages"]["edges"]
    repo_total = sum(e["size"] for e in edges)
    if repo_total == 0:
        continue
    grand_total += repo_total
    for e in edges:
        name = e["node"]["name"]
        d = langs.setdefault(name, {"bytes": 0, "shares": [], "color": e["node"]["color"] or "#8b5cf6"})
        d["bytes"] += e["size"]
        d["shares"].append(100 * e["size"] / repo_total)

top = sorted(langs.items(), key=lambda kv: kv[1]["bytes"], reverse=True)[:TOP_N]

# layout
W, H = 860, 360
LEFT, RIGHT = 80, 30
PLOT_TOP, PLOT_BOTTOM = 105, 275
PLOT_H = PLOT_BOTTOM - PLOT_TOP
n = max(len(top), 1)
slot = (W - LEFT - RIGHT) / n
BW = 7  # smoothing of the violin shape (percentage points)


def ypx(v):
    return PLOT_BOTTOM - v / 100 * PLOT_H


def violin(shares, cx, half_max):
    grid = [g for g in range(0, 101, 2) if min(shares) - 14 <= g <= max(shares) + 14]
    dens = [sum(math.exp(-0.5 * ((g - v) / BW) ** 2) for v in shares) for g in grid]
    m = max(dens) or 1
    right = [(cx + half_max * d / m, ypx(g)) for g, d in zip(grid, dens)]
    left = [(cx - half_max * d / m, ypx(g)) for g, d in zip(grid, dens)][::-1]
    pts = right + left
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"


if LOOP:
    kf = ("@keyframes grow{0%{transform:scaleX(.1);opacity:0}"
          "25%{transform:scaleX(1);opacity:1}85%{transform:scaleX(1);opacity:1}"
          "100%{transform:scaleX(1);opacity:0}}")
    anim = "grow 7s ease-out infinite"
else:
    kf = "@keyframes grow{0%{transform:scaleX(.1);opacity:0}100%{transform:scaleX(1);opacity:1}}"
    anim = "grow 1.6s ease-out forwards"

style = (
    kf
    + "text{font-family:'Segoe UI',Helvetica,Arial,sans-serif;fill:#fff}"
    + ".title{font-size:13px;letter-spacing:2px;text-transform:uppercase;fill-opacity:.7}"
    + ".sub{font-size:13px;fill-opacity:.6}"
    + ".axis{font-size:11px;fill-opacity:.5}"
    + ".name{font-size:14px;font-weight:600}"
    + ".meta{font-size:12px;fill-opacity:.6}"
    + ".v{transform-box:fill-box;transform-origin:center;animation:" + anim + "}"
)

parts = []

# grid lines + y-axis labels
for g in (0, 25, 50, 75, 100):
    y = ypx(g)
    parts.append(f'<line x1="{LEFT - 10}" y1="{y}" x2="{W - RIGHT}" y2="{y}" stroke="#fff" stroke-opacity="0.12"/>')
    parts.append(f'<text x="{LEFT - 16}" y="{y + 4}" text-anchor="end" class="axis">{g}%</text>')

for i, (name, d) in enumerate(top):
    cx = LEFT + slot * (i + 0.5)
    half = slot * 0.38
    color = html.escape(d["color"])
    share_total = 100 * d["bytes"] / grand_total if grand_total else 0
    count = len(d["shares"])

    dots = ""
    for j, v in enumerate(sorted(d["shares"])):
        jitter = ((j * 37) % 11 - 5) * 1.6
        dots += f'<circle cx="{cx + jitter:.1f}" cy="{ypx(v):.1f}" r="3.2" fill="#fff" fill-opacity="0.9"/>'

    parts.append(
        f'<g class="v" style="animation-delay:{i * 0.15}s">'
        f'<path d="{violin(d["shares"], cx, half)}" fill="{color}" fill-opacity="0.55" '
        f'stroke="{color}" stroke-width="1.5"/>{dots}</g>'
    )
    parts.append(f'<text x="{cx}" y="{PLOT_BOTTOM + 26}" text-anchor="middle" class="name">{html.escape(name)}</text>')
    parts.append(
        f'<text x="{cx}" y="{PLOT_BOTTOM + 44}" text-anchor="middle" class="meta">'
        f'{share_total:.1f}% · {count} repo{"s" if count != 1 else ""}</text>'
    )

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#0f172a"/>
    <stop offset="1" stop-color="#1e1b4b"/>
  </linearGradient>
  <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0.14"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0.03"/>
  </linearGradient>
  <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0.5"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0.08"/>
  </linearGradient>
  <filter id="blur" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="40"/>
  </filter>
  <clipPath id="clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="26"/></clipPath>
  <style>{style}</style>
</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="26" fill="url(#bg)"/>
<g clip-path="url(#clip)">
  <circle cx="130" cy="40" r="90" fill="#8b5cf6" opacity="0.55" filter="url(#blur)"/>
  <circle cx="{W - 130}" cy="{H - 20}" r="90" fill="#06b6d4" opacity="0.45" filter="url(#blur)"/>
</g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="26" fill="url(#glass)" stroke="url(#edge)" stroke-width="1.2"/>
<text x="36" y="48" class="title">Most Used Languages</text>
<text x="36" y="72" class="sub">Each dot is a repo. The shape shows how much of its code is in that language.</text>
{chr(10).join(parts)}
</svg>"""

os.makedirs("assets", exist_ok=True)
with open("assets/languages.svg", "w", encoding="utf-8") as f:
    f.write(svg)
