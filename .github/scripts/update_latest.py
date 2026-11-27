"""Rewrite the 'Recently updated' list in README.md with the most recently pushed public repos."""
import json
import os
import re
import urllib.request
from datetime import datetime

USER = "hse95"
COUNT = 3
SKIP = {USER}  # the profile repo itself
SKIP_IF_NAME_HAS = ("hypar",)  # keep older shell work off the profile
FALLBACK = {  # used when a repo has no GitHub description
    "nodal": "Parametric modeling and structural FE analysis in the browser",
    "icalpad": "Free-form math worksheet with units, symbolic math, and plots",
}

req = urllib.request.Request(
    f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed&type=owner",
    headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"},
)
repos = json.load(urllib.request.urlopen(req))
repos = [r for r in repos if not r["fork"] and not r["archived"] and not r["private"] and r["name"] not in SKIP
         and not any(k in r["name"].lower() for k in SKIP_IF_NAME_HAS)]

lines = []
for r in repos[:COUNT]:
    desc = (r["description"] or FALLBACK.get(r["name"], "")).strip()
    when = datetime.strptime(r["pushed_at"], "%Y-%m-%dT%H:%M:%SZ").strftime("%b %Y")
    line = f"- [{r['name']}]({r['html_url']})"
    if desc:
        line += f" — {desc}"
    lines.append(f"{line} <sub>· {when}</sub>")

with open("README.md", encoding="utf-8") as f:
    text = f.read()
block = "<!-- LATEST:START -->\n" + "\n".join(lines) + "\n<!-- LATEST:END -->"
text = re.sub(r"<!-- LATEST:START -->.*?<!-- LATEST:END -->", lambda _: block, text, flags=re.S)
with open("README.md", "w", encoding="utf-8") as f:
    f.write(text)
