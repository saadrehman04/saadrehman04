"""Rewrite the "Recently updated" list in README.md from the public GitHub API."""
import json
import os
import re
import urllib.request
from datetime import datetime
from pathlib import Path

USER = "saadrehman04"
LIMIT = 5
README = Path(__file__).resolve().parent.parent / "README.md"
BLOCK = re.compile(r"(<!-- recent:start -->\n).*?(<!-- recent:end -->)", re.S)


def fetch_repos():
    request = urllib.request.Request(
        f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-readme"},
    )
    if token := os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def render(repos):
    shown = [
        r for r in repos
        if r["name"] != USER and r["description"]
        and not (r["fork"] or r["archived"] or r["private"])
    ]
    shown.sort(key=lambda r: r["pushed_at"], reverse=True)
    lines = []
    for r in shown[:LIMIT]:
        day = datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00"))
        lines.append(f"- [{r['name'].strip('-')}]({r['html_url']}): {r['description']} "
                     f"({day.day}&nbsp;{day:%b}&nbsp;{day.year})")
    return "\n".join(lines) + "\n"


def main():
    recent = render(fetch_repos())
    if not recent.strip():
        raise SystemExit("No repositories to list; README left unchanged.")
    text = README.read_text(encoding="utf-8")
    new, count = BLOCK.subn(lambda m: m[1] + recent + m[2], text)
    if count != 1:
        raise SystemExit("Expected exactly one recent:start/recent:end block in README.md.")
    README.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    main()
