"""Writes img/numbers-dark.svg and img/numbers-light.svg: downloads, stars and days since the first boot.
Run daily by .github/workflows/numbers.yml. Standard library only."""
import datetime
import json
import os
import urllib.request

USER = "alpersamur3"
FIRST_BOOT = datetime.date(2026, 10, 21)
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def api(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-numbers"}
    if TOKEN:
        headers["Authorization"] = "Bearer " + TOKEN
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com" + path, headers=headers)) as r:
        return json.load(r)


def downloads(repo):
    total, page = 0, 1
    while True:
        releases = api(f"/repos/{USER}/{repo}/releases?per_page=100&page={page}")
        if not releases:
            return total
        total += sum(a["download_count"] for r in releases for a in r["assets"])
        page += 1


def stars(*repos):
    return sum(api(f"/repos/{USER}/{r}")["stargazers_count"] for r in repos)


def short(n):
    if n >= 1000:
        return f"{n / 1000:.1f}k".replace(".0k", "k")
    return str(n)


def svg(items, fg, muted):
    w, h, col = 830, 104, 830 / len(items)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
             '<style>text{font-family:ui-monospace,SFMono-Regular,"Cascadia Mono",Consolas,Menlo,monospace}</style>']
    for x in range(0, w, 9):
        parts.append(f'<circle cx="{x + 1}" cy="4" r="1" fill="{muted}"/>')
    for i, (value, label) in enumerate(items):
        x = round(i * col)
        parts.append(f'<text x="{x}" y="58" font-size="34" fill="{fg}">{value}</text>')
        parts.append(f'<text x="{x}" y="88" font-size="14" fill="{muted}">{label}</text>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    items = [
        (short(downloads("asoft-ios-android")), "android app downloads"),
        (short(downloads("asoft-ios")), "windows downloads"),
        (short(stars("asoft-ios-android", "asoft-ios", "asoft-hosted")), "stars on asoft repos"),
        (str((datetime.date.today() - FIRST_BOOT).days), "days since first boot"),
    ]
    here = os.path.dirname(os.path.abspath(__file__))
    img = os.path.join(here, "..", "img")
    os.makedirs(img, exist_ok=True)
    for theme, fg, muted in (("dark", "#e6edf3", "#8b949e"), ("light", "#1f2328", "#59636e")):
        with open(os.path.join(img, f"numbers-{theme}.svg"), "w", encoding="utf-8", newline="\n") as f:
            f.write(svg(items, fg, muted))
    print(items)


if __name__ == "__main__":
    main()
