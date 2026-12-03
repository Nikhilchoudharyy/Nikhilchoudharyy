"""Generates assets/stats.svg and assets/langs.svg from the GitHub API."""
import json, os, sys, urllib.request
from html import escape

USER = os.environ.get("GH_USER", "nikhilchoudharyy")
TOKEN = os.environ.get("GITHUB_TOKEN")
COLORS = {"Dart": "#00B4AB", "Kotlin": "#A97BFF", "Swift": "#F05138", "JavaScript": "#F1E05A",
          "TypeScript": "#3178C6", "Python": "#3572A5", "Java": "#B07219", "HTML": "#E34C26",
          "CSS": "#563D7C", "C++": "#F34B7D", "C": "#555555", "PHP": "#4F5D95",
          "Objective-C": "#438EFF", "Shell": "#89E051", "CMake": "#DA3434", "Ruby": "#701516"}

def api(path):
    h = {"User-Agent": "stats-gen", "Accept": "application/vnd.github+json"}
    if TOKEN:
        h["Authorization"] = "Bearer " + TOKEN
    url = path if path.startswith("http") else "https://api.github.com" + path
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30))

user = api(f"/users/{USER}")
repos = [r for r in api(f"/users/{USER}/repos?per_page=100&type=owner") if not r["fork"]]
stars = sum(r["stargazers_count"] for r in repos)
forks = sum(r["forks_count"] for r in repos)
langs = {}
for r in repos:
    try:
        for k, v in api(r["languages_url"]).items():
            langs[k] = langs.get(k, 0) + v
    except Exception:
        pass

FONT = "font-family=\"'Segoe UI',Helvetica,Arial,sans-serif\""
def frame(w, h, title, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f172a"/><stop offset="1" stop-color="#0b3a6e"/></linearGradient>
<linearGradient id="t" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#54c5f8"/><stop offset="1" stop-color="#ffca28"/></linearGradient></defs>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="14" fill="url(#g)" stroke="#1e3a5f"/>
<text x="24" y="38" {FONT} font-size="19" font-weight="700" fill="url(#t)">{escape(title)}</text>{body}</svg>'''

rows = [("⭐", "Total Stars", stars), ("🍴", "Total Forks", forks), ("📦", "Public Repos", user["public_repos"]),
        ("👥", "Followers", user["followers"]), ("➕", "Following", user["following"])]
DOTS = ["#ffca28", "#54c5f8", "#13c1f0", "#a97bff", "#00b4ab"]
body = "".join(f'<circle cx="31" cy="{67+i*28}" r="5" fill="{DOTS[i]}"/><text x="46" y="{72+i*28}" {FONT} font-size="15" fill="#cbd5e1">{lb}</text>'
               f'<text x="300" y="{72+i*28}" text-anchor="end" {FONT} font-size="15" font-weight="700" fill="#fff">{v}</text>'
               for i, (ic, lb, v) in enumerate(rows))
ring = '<circle cx="385" cy="115" r="48" fill="none" stroke="#1e3a5f" stroke-width="10"/><circle cx="385" cy="115" r="48" fill="none" stroke="url(#t)" stroke-width="10" stroke-linecap="round" stroke-dasharray="230 302" transform="rotate(-90 385 115)"/>'
ring += f'<text x="385" y="118" text-anchor="middle" {FONT} font-size="22" font-weight="700" fill="#fff">{user["public_repos"]}</text><text x="385" y="138" text-anchor="middle" {FONT} font-size="12" fill="#94a3b8">repos</text>'
open("assets/stats.svg", "w", encoding="utf-8").write(frame(480, 220, f"Nikhil Choudhary’s GitHub Stats", body + ring))

top = sorted(langs.items(), key=lambda x: -x[1])[:6]
total = sum(v for _, v in top) or 1
body, x = "", 24
bar = ""
for k, v in top:
    w = 432 * v / total
    bar += f'<rect x="{x:.1f}" y="58" width="{max(w-2,2):.1f}" height="12" rx="3" fill="{COLORS.get(k, "#8b949e")}"/>'
    x += w
body += bar
for i, (k, v) in enumerate(top):
    cx, cy = 24 + (i % 2) * 220, 104 + (i // 2) * 28
    body += f'<circle cx="{cx+5}" cy="{cy-5}" r="5" fill="{COLORS.get(k, "#8b949e")}"/><text x="{cx+18}" y="{cy}" {FONT} font-size="14" fill="#cbd5e1">{escape(k)} <tspan fill="#94a3b8">{100*v/total:.1f}%</tspan></text>'
open("assets/langs.svg", "w", encoding="utf-8").write(frame(480, 220, "Top Languages", body))
print(USER, user["public_repos"], "repos,", stars, "stars,", [k for k, _ in top])


# ---- contribution graph (public calendar, no token needed) ----
import re, datetime
try:
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "Mozilla/5.0"})
    page = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    cells = re.findall(r'data-date="(\d{4}-\d\d-\d\d)" id="([^"]+)" data-level="(\d)"', page)
    tips = {m[0]: m[1] for m in re.findall(r'for="([^"]+)"[^>]*>(No|\d+) contribution', page)}
    days = sorted((datetime.date.fromisoformat(d), i, int(l)) for d, i, l in cells)
    first = days[0][0]
    shades = ["#1b2a45", "#1d5fa8", "#2b87d1", "#54c5f8", "#ffca28"]
    sq, gap, ox, oy = 11, 3, 24, 78
    rects, months, seen, total = "", "", set(), 0
    for d, cid, lvl in days:
        n = 0 if tips.get(cid, "No") == "No" else int(tips[cid])
        total += n
        wk, row = (d - first).days // 7, (d.weekday() + 1) % 7
        rects += f'<rect x="{ox+wk*(sq+gap)}" y="{oy+row*(sq+gap)}" width="{sq}" height="{sq}" rx="2" fill="{shades[lvl]}"/>'
        if d.day <= 7 and row == 0 and (d.year, d.month) not in seen:
            seen.add((d.year, d.month))
            months += f'<text x="{ox+wk*(sq+gap)}" y="{oy-8}" {FONT} font-size="11" fill="#94a3b8">{d.strftime("%b")}</text>'
    weeks = (days[-1][0] - first).days // 7 + 1
    w = ox * 2 + weeks * (sq + gap)
    lx = w - 24 - 36 - 5 * 14
    legend = "".join(f'<rect x="{lx+i*14}" y="{oy+7*(sq+gap)+8}" width="{sq}" height="{sq}" rx="2" fill="{c}"/>' for i, c in enumerate(shades))
    legend += f'<text x="{lx-6}" y="{oy+7*(sq+gap)+18}" text-anchor="end" {FONT} font-size="11" fill="#94a3b8">Less</text><text x="{lx+5*14+4}" y="{oy+7*(sq+gap)+18}" {FONT} font-size="11" fill="#94a3b8">More</text>'
    sub = f'<text x="{w-24}" y="38" text-anchor="end" {FONT} font-size="14" fill="#cbd5e1">{total} contributions in the last year</text>'
    open("assets/contributions.svg", "w", encoding="utf-8").write(frame(w, oy + 7 * (sq + gap) + 34, "Contribution Graph", months + rects + legend + sub))
    print("contributions:", total)
except Exception as e:
    print("contribution graph skipped:", e)
