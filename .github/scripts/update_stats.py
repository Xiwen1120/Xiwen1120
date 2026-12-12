import json, os, urllib.request

USER = "Xiwen1120"
TOKEN = os.environ["GH_TOKEN"]
LANGS = ["Java", "C++", "Python", "PHP", "Kotlin"]

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false, first: 100) {
      totalCount
      nodes { stargazerCount }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount } }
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
user = json.load(urllib.request.urlopen(req))["data"]["user"]

repos = user["repositories"]["totalCount"]
stars = sum(r["stargazerCount"] for r in user["repositories"]["nodes"])
cal = user["contributionsCollection"]["contributionCalendar"]
contribs = cal["totalContributions"]
active = sum(
    1 for w in cal["weeks"] for d in w["contributionDays"] if d["contributionCount"] > 0
)


def pills(langs, x0, y0, max_w):
    out, x, y = [], x0, y0
    for lang in langs:
        w = len(lang) * 8 + 24
        if x + w > x0 + max_w:
            x, y = x0, y + 34
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="13" '
            f'fill="#fff" fill-opacity="0.12" stroke="#fff" stroke-opacity="0.3"/>'
        )
        out.append(f'<text x="{x + w / 2}" y="{y + 17.5}" text-anchor="middle" class="pill">{lang}</text>')
        x += w + 8
    return "\n".join(out)


def card(x, title):
    return (
        f'<rect x="{x}" y="40" width="266" height="140" rx="22" fill="url(#glass)" '
        f'stroke="url(#edge)" stroke-width="1.2"/>'
        f'<text x="{x + 24}" y="74" class="label">{title}</text>'
    )


def stat(x, num, caption):
    return (
        f'<text x="{x}" y="125" class="num">{num}</text>'
        f'<text x="{x}" y="148" class="cap">{caption}</text>'
    )


style = (
    "text{font-family:'Segoe UI',Helvetica,Arial,sans-serif;fill:#fff}"
    ".label{font-size:13px;letter-spacing:2px;text-transform:uppercase;fill-opacity:.7}"
    ".num{font-size:38px;font-weight:700}"
    ".cap{font-size:13px;fill-opacity:.65}"
    ".pill{font-size:13px}"
)

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="220" viewBox="0 0 900 220">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#0f172a"/>
    <stop offset="1" stop-color="#1e1b4b"/>
  </linearGradient>
  <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0.18"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0.04"/>
  </linearGradient>
  <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0.6"/>
    <stop offset="1" stop-color="#fff" stop-opacity="0.08"/>
  </linearGradient>
  <filter id="blur" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="35"/>
  </filter>
  <style>{style}</style>
</defs>
<rect width="900" height="220" rx="26" fill="url(#bg)"/>
<circle cx="150" cy="60" r="70" fill="#8b5cf6" opacity="0.65" filter="url(#blur)"/>
<circle cx="470" cy="190" r="75" fill="#06b6d4" opacity="0.5" filter="url(#blur)"/>
<circle cx="780" cy="50" r="70" fill="#ec4899" opacity="0.55" filter="url(#blur)"/>
{card(30, "Focus")}
{pills(LANGS, 54, 92, 220)}
{card(316, "Proof")}
{stat(340, repos, "public repos")}
{stat(470, stars, "stars")}
{card(602, "Contribution")}
{stat(626, contribs, "contributions")}
{stat(770, active, "active days")}
</svg>"""

os.makedirs("assets", exist_ok=True)
with open("assets/stats.svg", "w", encoding="utf-8") as f:
    f.write(svg)
