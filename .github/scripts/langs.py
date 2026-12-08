"""Builds assets/langs.svg: the share of code per language across my own repos.

Runs weekly in .github/workflows/languages.yml. TeX is left out on purpose:
the LaTeX seminar slides are not code I want counted.
"""
import base64
import json
import os
import urllib.request

USER = "KelvinKrauss"
EXCLUDE = {"TeX"}
TOP = 6
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

COLORS = {
    "JavaScript": "#e0af68", "TypeScript": "#7aa2f7", "HTML": "#ff9e64", "CSS": "#bb9af7",
    "Python": "#7dcfff", "Java": "#f7768e", "Lua": "#2ac3de", "C": "#a9b1d6", "Shell": "#9ece6a",
}


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-langs"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def totals():
    out = {}
    for repo in get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner"):
        if repo["fork"] or repo["name"] == USER:
            continue
        for lang, size in get(repo["languages_url"]).items():
            if lang not in EXCLUDE:
                out[lang] = out.get(lang, 0) + size
    return out


def render(data):
    total = sum(data.values())
    rows = sorted(data.items(), key=lambda x: -x[1])
    top = [r for r in rows[:TOP] if r[1] / total >= 0.01]
    rest = total - sum(v for _, v in top)
    if rest:
        top.append(("Other", rest))
    font = base64.b64encode(open(os.path.join(ROOT, "assets", "fonts", "ShareTechMono.woff2"), "rb").read()).decode()
    W, H = 1200, 210
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img">',
         "<title>Most used languages: " + ", ".join(f"{n} {v / total:.1%}" for n, v in top) + "</title>",
         f"<style>@font-face{{font-family:S;src:url(data:font/woff2;base64,{font}) format('woff2')}}text{{font-family:S}}</style>",
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="12" fill="#1a1b26" stroke="#292e42"/>',
         '<text x="32" y="50" font-size="20" fill="#565f89">// languages across my repos</text>',
         '<clipPath id="bar"><rect x="32" y="74" width="1136" height="14" rx="7"/></clipPath><g clip-path="url(#bar)">']
    x = 32.0
    for name, v in top:
        w = 1136 * v / total
        s.append(f'<rect x="{x:.1f}" y="74" width="{w + 1:.1f}" height="14" fill="{COLORS.get(name, "#565f89")}"/>')
        x += w
    s.append("</g>")
    for i, (name, v) in enumerate(top):
        cx, cy = 32 + (i % 4) * 284, 132 + (i // 4) * 40
        s.append(f'<circle cx="{cx + 7}" cy="{cy - 6}" r="7" fill="{COLORS.get(name, "#565f89")}"/>')
        s.append(f'<text x="{cx + 24}" y="{cy}" font-size="19" fill="#c0caf5">{name} <tspan fill="#565f89">{v / total:.1%}</tspan></text>')
    s.append("</svg>")
    return "".join(s)


if __name__ == "__main__":
    svg = render(totals())
    open(os.path.join(ROOT, "assets", "langs.svg"), "w", encoding="utf-8").write(svg)
    print("assets/langs.svg updated")
