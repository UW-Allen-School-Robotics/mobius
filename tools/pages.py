"""Put each page in pages/ inside the site's shared frame: the head, the menu and the footer.

A page starts with a comment that holds its title, what it is about, and its scripts. build.py calls this and writes the results to site/.
"""
import hashlib
import re
from html import escape
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"

MENU = [("how", "How it works"), ("mini", "Mini"), ("core", "Core"), ("tabletop", "Tabletop"), ("tasks", "Tasks"), ("report-cards", "Report cards"), ("experiment", "Run an experiment"), ("scoreboard", "Scoreboard"), ("catalog", "Catalog"), ("build", "Build it")]
UNDER = {"new-tasks": "tasks", "add": "catalog"}                                  # these pages belong to one in the menu
LOGO = '<svg class="mark" viewBox="0 0 60 32" aria-hidden="true"><path d="M30 16C22 4 6 2 6 16s16 12 24 0 24-14 24 0-16 12-24 0z" fill="none" stroke="#e8590c" stroke-width="7"/></svg>'
FONTS = "https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600&family=Space+Grotesk:wght@500;700&display=swap"


def address(name, text=None):
    """A file's address, with a mark that changes whenever the file does. So a browser never mixes a new file with an old one that it kept."""
    return f"{name}?v={hashlib.sha256((SITE / name).read_bytes() if text is None else text.encode()).hexdigest()[:8]}"


def render(path, catalog=None):
    """The whole page for one file in pages/. catalog is the text of catalog.js, when build.py has just made it."""
    head, body = path.read_text().removeprefix("<!--\n").split("\n-->\n", 1)
    info = dict(line.split(": ", 1) if ": " in line else (line.rstrip(":"), "") for line in head.splitlines())
    name, here = path.stem, UNDER.get(path.stem, path.stem)
    body = re.sub(r'"(films/[a-z-]+\.(?:mp4|webp))"', lambda m: f'"{address(m[1])}"', body)      # a film that we draw again gets a new address too
    title = info["title"] if name == "index" else f"{info['title']} · MÖBIUS"
    menu = "".join(f'<a href="{k}.html"{" aria-current=" + chr(34) + ("page" if k == name else "true") + chr(34) if k == here else ""}>{v}</a>' for k, v in MENU)
    scripts = "".join(f'<script src="{s}"></script>\n' for s in [address("catalog.js", catalog), address("js/common.js")] + [address(f"js/{s}") for s in info["scripts"].split()])
    return f"""<!doctype html>
<!-- Written by build.py from pages/{path.name}. Edit that file instead. -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(info['about'])}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="{address("site.css")}">
</head>
<body>
<nav class="topnav">
  <a class="brand" href="index.html">{LOGO}MÖBIUS</a>
  <span class="navlinks">{menu}<a href="https://github.com/UW-Allen-School-Robotics/mobius" rel="noopener">GitHub</a></span>
</nav>

<main{' class="page"' if name != "index" else ""}>
{body.rstrip()}

  <footer class="foot muted">
    <span>MÖBIUS · Manipulation Open Benchmark for Infinite, Unattended Sorting</span>
    <span>© 2026 The MÖBIUS Authors, at the University of Washington's Paul G. Allen School</span>
  </footer>
</main>

{scripts}</body>
</html>
"""
