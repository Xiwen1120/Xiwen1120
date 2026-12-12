import html, os, textwrap

LOOP = True  # True: replays every 7s. False: plays once and stays.
W = 860

PROJECTS = [
    {
        "file": "project-1",
        "title": "Priline Social Media",
        "badge": "CAPSTONE PROJECT",
        "desc": "A social media web app that combines the functions of WeChat, LINE and Instagram in one easy-to-use place. Users can voice call, video call, send messages, post pictures, and like and comment on them.",
        "tech": ["HTML", "CSS", "TypeScript", "JavaScript"],
        "role": "Project manager · Tester",
    },
    {
        "file": "project-2",
        "title": "Job Tracker Finding",
        "badge": "AIC · APU",
        "desc": "A chatbot that helps fresh graduates find jobs. Users upload their CV, the chatbot scans the key points and shows the match percentage for jobs from JobStreet, Ricebowl and more.",
        "tech": ["Chatbot", "Data joining", "CV scanning"],
        "role": "Software debugging",
    },
]

if LOOP:
    kf = ("@keyframes rise{0%{transform:translateY(30px);opacity:0}"
          "29%{transform:translateY(0);opacity:1}85%{transform:translateY(0);opacity:1}"
          "100%{transform:translateY(0);opacity:0}}")
    anim = "rise 7s ease-out infinite"
else:
    kf = "@keyframes rise{0%{transform:translateY(30px);opacity:0}100%{transform:translateY(0);opacity:1}}"
    anim = "rise 2s ease-out forwards"

style = (
    kf
    + "text{font-family:'Segoe UI',Helvetica,Arial,sans-serif;fill:#fff}"
    + ".title{font-size:26px;font-weight:700}"
    + ".badge{font-size:12px;letter-spacing:1.5px;fill-opacity:.85}"
    + ".desc{font-size:15px;fill-opacity:.85}"
    + ".pill{font-size:13px}"
    + ".role{font-size:14px;fill-opacity:.75}"
    + ".card{animation:" + anim + "}"
)


def pills(items, x, y):
    out = []
    for t in items:
        w = len(t) * 8 + 24
        out.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="13" '
            f'fill="#fff" fill-opacity="0.12" stroke="#fff" stroke-opacity="0.3"/>'
        )
        out.append(
            f'<text x="{x + w / 2}" y="{y + 17.5}" text-anchor="middle" class="pill">{html.escape(t)}</text>'
        )
        x += w + 8
    return "\n".join(out)


os.makedirs("assets", exist_ok=True)

for p in PROJECTS:
    lines = textwrap.wrap(p["desc"], 88)
    desc_svg = "\n".join(
        f'<text x="40" y="{140 + i * 24}" class="desc">{html.escape(l)}</text>'
        for i, l in enumerate(lines)
    )
    pill_y = 140 + 24 * len(lines) + 6
    role_y = pill_y + 26 + 34
    card_h = role_y + 28
    total_h = card_h + 40
    badge_w = len(p["badge"]) * 9 + 28
    cw = W - 2

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{total_h}" viewBox="0 0 {W} {total_h}">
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
  <linearGradient id="bar" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#8b5cf6"/>
    <stop offset="1" stop-color="#06b6d4"/>
  </linearGradient>
  <filter id="blur" x="-50%" y="-50%" width="200%" height="200%">
    <feGaussianBlur stdDeviation="35"/>
  </filter>
  <clipPath id="clip"><rect x="1" y="1" width="{cw}" height="{card_h}" rx="22"/></clipPath>
  <style>{style}</style>
</defs>
<g class="card">
<g transform="translate(0,10)">
  <rect x="1" y="1" width="{cw}" height="{card_h}" rx="22" fill="url(#bg)"/>
  <g clip-path="url(#clip)">
    <circle cx="{W - 120}" cy="30" r="80" fill="#8b5cf6" opacity="0.6" filter="url(#blur)"/>
    <circle cx="140" cy="{card_h}" r="80" fill="#06b6d4" opacity="0.45" filter="url(#blur)"/>
  </g>
  <rect x="1" y="1" width="{cw}" height="{card_h}" rx="22" fill="url(#glass)" stroke="url(#edge)" stroke-width="1.2"/>
  <rect x="24" y="36" width="4" height="36" rx="2" fill="url(#bar)"/>
  <text x="40" y="64" class="title">{html.escape(p["title"])}</text>
  <rect x="40" y="82" width="{badge_w}" height="24" rx="12" fill="#fff" fill-opacity="0.12" stroke="#fff" stroke-opacity="0.3"/>
  <text x="{40 + badge_w / 2}" y="98" text-anchor="middle" class="badge">{html.escape(p["badge"])}</text>
  {desc_svg}
  {pills(p["tech"], 40, pill_y)}
  <text x="40" y="{role_y}" class="role">My role: {html.escape(p["role"])}</text>
</g>
</g>
</svg>"""

    with open(f"assets/{p['file']}.svg", "w", encoding="utf-8") as f:
        f.write(svg)
