import json, os, re, urllib.request

USER = "Xiwen1120"
TOKEN = os.environ["GH_TOKEN"]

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

table = f"""<!--STATS_START-->
<table>
  <tr>
    <td width="33%"><h3>Focus</h3><code>Java</code> · <code>C++</code> · <code>Python</code> · <code>PHP</code> · <code>Kotlin</code></td>
    <td width="33%"><h3>Proof</h3>{repos} public repositories · {stars} stars</td>
    <td width="33%"><h3>Contribution</h3>{contribs} contributions · {active} active days</td>
  </tr>
</table>
<!--STATS_END-->"""

with open("README.md", encoding="utf-8") as f:
    text = f.read()

text = re.sub(r"<!--STATS_START-->.*?<!--STATS_END-->", table, text, flags=re.S)

with open("README.md", "w", encoding="utf-8") as f:
    f.write(text)
