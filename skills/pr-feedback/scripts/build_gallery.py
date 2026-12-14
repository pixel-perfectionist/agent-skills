#!/usr/bin/env python3
"""Build a before-and-after gallery of a review's UI screenshots.

  build_gallery.py --screens DIR --out DIR [--repo owner/name] [--title TEXT]

Reads every manifest*.jsonl in --screens, in name order. Each line is one
shot set:

  {"pr": 42, "slug": "save-error", "title": "Save dialog: title too short",
   "before": "pr42/save-error-before.png", "after": "pr42/save-error-after.png",
   "after_dark": "pr42/save-error-after-dark.png",
   "caption": "What changed, and in which state.",
   "how": "The fixture, and anything that differs from the real app.",
   "problem": "What is wrong in the after shot, when it shows a finding."}

"pr", "slug", "title" and "caption" are required, and "before" or "after".
"before_dark", "after_dark", "how" and "problem" are optional. Image paths are
relative to --screens. PRs go in number order; a PR's shot sets keep the
manifests' order.

Writes --out/gallery.html, one page with every image embedded, and copies the
images to --out/pr<N>/, so neither needs the scratch folder. With --repo, each
PR's heading has the PR's title and link from `gh pr view`. A malformed line
or a missing image stops it before anything is written.

Standard library only.
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date

MANIFEST = re.compile(r"^manifest.*\.jsonl$")
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
GH_TIMEOUT_SECONDS = 30
IMAGE_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}
# A shot set's pictures, in the order its row shows them.
PICTURES = (
    ("before", "Before"),
    ("after", "After"),
    ("before_dark", "Before, dark"),
    ("after_dark", "After, dark"),
)
# What a row shows in place of a light picture that a shot set leaves out.
MISSING = {"before": "Not there before this PR", "after": "Removed by this PR"}
REQUIRED_TEXT = ("title", "caption")
OPTIONAL_TEXT = ("how", "problem")
FIELDS = {"pr", "slug", *REQUIRED_TEXT, *OPTIONAL_TEXT, *(name for name, _ in PICTURES)}

STYLE = """
body { margin: 0; font: 14px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #f6f7f9; color: #1f2328; }
main { max-width: 1600px; margin: 0 auto; padding: 24px 32px 64px; }
h1 { font-size: 24px; margin: 0 0 4px; }
.lead { color: #59636e; margin: 0 0 20px; }
nav { background: #fff; border: 1px solid #d0d7de; border-radius: 10px; padding: 10px 18px; margin: 0 0 28px; }
nav > ol { margin: 0; padding: 0; list-style: none; }
nav li { margin: 4px 0; }
nav ol ol { margin: 6px 0 10px; padding-left: 22px; }
nav a { color: #0969da; text-decoration: none; }
nav a:hover { text-decoration: underline; }
summary { cursor: pointer; }
.muted { color: #59636e; }
.badge { display: inline-block; margin-left: 8px; padding: 0 7px; border: 1px solid #d4a72c; border-radius: 999px; background: #fff8c5; color: #7d4e00; font-size: 11px; font-weight: 600; vertical-align: 1px; }
h2 { font-size: 20px; margin: 36px 0 12px; scroll-margin-top: 16px; }
h2 a { color: #0969da; text-decoration: none; }
section { background: #fff; border: 1px solid #d0d7de; border-radius: 10px; padding: 16px 18px; margin: 0 0 18px; scroll-margin-top: 16px; }
section.has-problem { border-color: #d4a72c; }
h3 { font-size: 16px; margin: 0 0 4px; }
.caption { margin: 0 0 10px; }
.problem { margin: 0 0 12px; padding: 8px 12px; border: 1px solid #d4a72c; border-radius: 6px; background: #fff8c5; }
.how { margin: 10px 0 0; color: #59636e; font-size: 12px; }
.row { display: flex; flex-wrap: wrap; gap: 16px; align-items: flex-start; }
figure { flex: 1 1 340px; min-width: 0; margin: 0; }
figcaption { margin: 0 0 6px; color: #59636e; font-size: 12px; font-weight: 600; letter-spacing: .04em; text-transform: uppercase; }
figure img { display: block; max-width: 100%; max-height: 900px; border: 1px solid #d0d7de; border-radius: 6px; background: repeating-conic-gradient(#eee 0 25%, #fff 0 50%) 0 0 / 16px 16px; cursor: zoom-in; }
.empty { margin: 0; padding: 24px 0; color: #8c959f; font-style: italic; }
#zoom { position: fixed; inset: 0; z-index: 1; overflow: auto; background: rgba(15, 18, 22, .86); cursor: zoom-out; }
#zoom[hidden] { display: none; }
#zoom img { display: block; max-width: calc(100vw - 48px); margin: 24px auto; }
"""

# Click a picture to see it as large as the window allows; click or Escape to close.
SCRIPT = """
const zoom = document.getElementById("zoom");
const zoomed = zoom.querySelector("img");
function closeZoom() {
	zoom.hidden = true;
	zoomed.removeAttribute("src");
}
document.addEventListener("click", (event) => {
	const picture = event.target.closest("figure img");
	if (picture !== null) {
		zoomed.src = picture.src;
		zoomed.alt = picture.alt;
		zoom.hidden = false;
		zoom.scrollTo(0, 0);
	} else if (!zoom.hidden) {
		closeZoom();
	}
});
document.addEventListener("keydown", (event) => {
	if (event.key === "Escape" && !zoom.hidden) {
		closeZoom();
	}
});
"""


class GalleryError(Exception):
    """Why the gallery can't be built, one line per problem."""

    def __init__(self, problems: list[str]):
        super().__init__("\n".join(problems))
        self.problems = problems


def check_shot(shot: object, screens: str) -> list[str]:
    """What is wrong with one manifest line, if anything."""
    if not isinstance(shot, dict):
        return ["a shot set is a JSON object"]
    problems = [f"unknown field {name!r}" for name in shot if name not in FIELDS]
    pr = shot.get("pr")
    if isinstance(pr, bool) or not isinstance(pr, int) or pr <= 0:
        problems.append('"pr" must be a pull request number')
    if not isinstance(shot.get("slug"), str) or not SLUG.match(shot["slug"]):
        problems.append('"slug" must be lowercase words joined by hyphens')
    for name in REQUIRED_TEXT:
        if not isinstance(shot.get(name), str) or not shot[name].strip():
            problems.append(f'"{name}" is required')
    for name in OPTIONAL_TEXT:
        if shot.get(name) is not None and not isinstance(shot[name], str):
            problems.append(f'"{name}" must be text')
    if shot.get("before") is None and shot.get("after") is None:
        problems.append('a shot set needs "before" or "after"')
    for name, _ in PICTURES:
        value = shot.get(name)
        if value is None:
            continue
        if not isinstance(value, str) or not value:
            problems.append(f'"{name}" must be a path')
        elif os.path.splitext(value)[1].lower() not in IMAGE_TYPES:
            problems.append(f'"{name}": {value} is not a PNG, JPEG, WebP or GIF image')
        elif not os.path.isfile(os.path.join(screens, value)):
            problems.append(f'"{name}": {value} does not exist')
    return problems


def read_shots(screens: str) -> list[dict]:
    """Every shot set in the manifests, in order, after checking all of them."""
    if not os.path.isdir(screens):
        raise GalleryError([f"{screens} is not a folder"])
    names = sorted(name for name in os.listdir(screens) if MANIFEST.match(name))
    if not names:
        raise GalleryError([f"{screens} has no manifest*.jsonl"])
    shots, problems, seen = [], [], {}
    for name in names:
        with open(os.path.join(screens, name), encoding="utf-8") as handle:
            for number, line in enumerate(handle, 1):
                if not line.strip():
                    continue
                where = f"{name}:{number}"
                try:
                    shot = json.loads(line)
                except json.JSONDecodeError as error:
                    problems.append(f"{where}: not JSON ({error.msg})")
                    continue
                found = check_shot(shot, screens)
                if found:
                    problems.extend(f"{where}: {problem}" for problem in found)
                    continue
                key = (shot["pr"], shot["slug"])
                if key in seen:
                    problems.append(f"{where}: #{shot['pr']} {shot['slug']!r} is already at {seen[key]}")
                    continue
                seen[key] = where
                shots.append(shot)
    if problems:
        raise GalleryError(problems)
    return shots


def plan_copies(shots: list[dict], screens: str) -> dict[str, str]:
    """Each image's place under --out, pr<N>/<its name>, mapped to the image."""
    copies: dict[str, str] = {}
    problems = []
    for shot in shots:
        for name, _ in PICTURES:
            if shot.get(name) is None:
                continue
            source = os.path.abspath(os.path.join(screens, shot[name]))
            target = os.path.join(f"pr{shot['pr']}", os.path.basename(source))
            if copies.setdefault(target, source) != source:
                problems.append(f"{copies[target]} and {source} would both be copied to {target}")
    if problems:
        raise GalleryError(problems)
    return copies


def pr_details(repo: str, pr: int) -> tuple[str, str] | None:
    """The PR's title and address from `gh`, or None, with a warning, when it can't say."""
    try:
        proc = subprocess.run(
            ["gh", "pr", "view", str(pr), "--repo", repo, "--json", "title,url"],
            capture_output=True,
            text=True,
            timeout=GH_TIMEOUT_SECONDS,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        print(f"WARNING #{pr} has no title: gh did not answer ({error})", file=sys.stderr)
        return None
    if proc.returncode != 0:
        print(f"WARNING #{pr} has no title: {(proc.stderr or proc.stdout).strip()}", file=sys.stderr)
        return None
    data = json.loads(proc.stdout)
    return data["title"], data["url"]


def text(value: str) -> str:
    return html.escape(value, quote=True)


def count(number: int, noun: str) -> str:
    return f"{number} {noun}" + ("" if number == 1 else "s")


def and_list(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def anchor(shot: dict) -> str:
    return f"pr{shot['pr']}-{shot['slug']}"


def data_uri(path: str, cache: dict[str, str]) -> str:
    if path not in cache:
        with open(path, "rb") as handle:
            encoded = base64.b64encode(handle.read()).decode("ascii")
        cache[path] = f"data:{IMAGE_TYPES[os.path.splitext(path)[1].lower()]};base64,{encoded}"
    return cache[path]


def render_figure(shot: dict, name: str, label: str, screens: str, cache: dict[str, str]) -> str:
    value = shot.get(name)
    if value is None:
        if name not in MISSING:
            return ""
        return f'<figure><figcaption>{label}</figcaption><p class="empty">{MISSING[name]}</p></figure>'
    source = os.path.abspath(os.path.join(screens, value))
    alt = text(f"{shot['title']}, {label.lower()}")
    return (
        f"<figure><figcaption>{label}</figcaption>"
        f'<img src="{data_uri(source, cache)}" alt="{alt}" decoding="async"></figure>'
    )


def render_shot(shot: dict, screens: str, cache: dict[str, str]) -> str:
    problem, how = shot.get("problem"), shot.get("how")
    figures = "".join(render_figure(shot, name, label, screens, cache) for name, label in PICTURES)
    return (
        f'<section id="{anchor(shot)}"' + (' class="has-problem">' if problem else ">")
        + f"<h3>{text(shot['title'])}</h3>"
        + f'<p class="caption">{text(shot["caption"])}</p>'
        + (f'<p class="problem"><strong>Problem:</strong> {text(problem)}</p>' if problem else "")
        + f'<div class="row">{figures}</div>'
        + (f'<p class="how">{text(how)}</p>' if how else "")
        + "</section>\n"
    )


def render_heading(number: int, details: tuple[str, str] | None) -> str:
    if details is None:
        return f"#{number}"
    title, url = details
    return f'<a href="{text(url)}">#{number}</a> {text(title)}'


def render_contents(number: int, shots: list[dict], details: tuple[str, str] | None) -> str:
    problems = sum(1 for shot in shots if shot.get("problem"))
    summary = count(len(shots), "shot set") + (f", {problems} with a problem" if problems else "")
    items = "".join(
        f'<li><a href="#{anchor(shot)}">{text(shot["title"])}</a>'
        + ('<span class="badge">Problem</span>' if shot.get("problem") else "")
        + "</li>"
        for shot in shots
    )
    title = "" if details is None else " " + text(details[0])
    return (
        f'<li><details><summary><a href="#pr{number}">#{number}</a>{title}'
        f' <span class="muted">· {summary}</span></summary><ol>{items}</ol></details></li>'
    )


def render_page(
    shots: list[dict],
    title: str,
    details: dict[int, tuple[str, str] | None],
    screens: str,
    built: str,
) -> str:
    numbers = sorted({shot["pr"] for shot in shots})
    groups = {number: [shot for shot in shots if shot["pr"] == number] for number in numbers}
    problems = sum(1 for shot in shots if shot.get("problem"))
    prs = and_list([f"#{number}" for number in numbers])
    lead = (
        f"{count(len(shots), 'shot set')} for {prs}"
        + (f", {problems} showing a problem" if problems else "")
        + f". Built {built}. Click a picture to see it larger."
    )
    cache: dict[str, str] = {}
    contents = "".join(render_contents(number, groups[number], details[number]) for number in numbers)
    body = "".join(
        f'<h2 id="pr{number}">{render_heading(number, details[number])}</h2>\n'
        + "".join(render_shot(shot, screens, cache) for shot in groups[number])
        for number in numbers
    )
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{text(title)}</title>\n<style>{STYLE}</style>\n</head>\n<body>\n<main>\n"
        f'<h1>{text(title)}</h1>\n<p class="lead">{text(lead)}</p>\n'
        f'<nav aria-label="Contents"><ol>{contents}</ol></nav>\n{body}</main>\n'
        f'<div id="zoom" hidden><img alt=""></div>\n<script>{SCRIPT}</script>\n</body>\n</html>\n'
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--screens", required=True, help="the folder with manifest*.jsonl and the images")
    parser.add_argument("--out", required=True, help="where to write gallery.html and copy the images")
    parser.add_argument("--repo", help="owner/name, to title and link each PR with gh")
    parser.add_argument("--title", default="UI before and after", help="the page's heading")
    args = parser.parse_args(argv)
    screens, out = os.path.expanduser(args.screens), os.path.expanduser(args.out)
    try:
        shots = read_shots(screens)
        copies = plan_copies(shots, screens)
    except GalleryError as error:
        for problem in error.problems:
            print(f"ERROR {problem}", file=sys.stderr)
        return 1
    numbers = sorted({shot["pr"] for shot in shots})
    details = {number: pr_details(args.repo, number) if args.repo else None for number in numbers}
    page = render_page(shots, args.title, details, screens, date.today().isoformat())
    for target, source in copies.items():
        destination = os.path.join(out, target)
        os.makedirs(os.path.dirname(destination), exist_ok=True)
        if not (os.path.exists(destination) and os.path.samefile(source, destination)):
            shutil.copyfile(source, destination)
    path = os.path.join(out, "gallery.html")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(page)
    size_mb = os.path.getsize(path) / 1_000_000
    print(f"Wrote {path}: {count(len(shots), 'shot set')}, {count(len(copies), 'image')}, {size_mb:.1f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
