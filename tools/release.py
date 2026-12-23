#!/usr/bin/env python3
"""Prepares a release of the website.

Picks the next version from the Conventional Commit titles on main since the last vX.Y.Z tag (a breaking change bumps the major version, feat the
minor one, anything else the patch), updates VERSION, CHANGELOG.md and the version in package.json and its lock file on a release/vX.Y.Z branch,
and opens the release pull request. Once that is squash-merged, .github/workflows/deploy.yml publishes the page, tags vX.Y.Z and keeps the finished
page with the GitHub release.

Run from the project folder on an up-to-date main:
    python3 -I tools/release.py            # prepare and open the release pull request
    python3 -I tools/release.py --dry-run  # only print the next version and its notes
"""
import datetime
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TITLE = re.compile(r"^(?P<type>[a-z]+)(?:\((?P<scope>[^)]+)\))?(?P<bang>!)?: (?P<desc>.+)$")
SECTIONS = [("feat", "Features"), ("fix", "Fixes"), ("perf", "Performance")]
# Files that carry the version, and how often: the lock file says it twice at its top.
STAMPS = [("package.json", 1), ("package-lock.json", 2)]


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def last_tag():
    try:
        return git("describe", "--tags", "--abbrev=0", "--match", "v[0-9]*")
    except subprocess.CalledProcessError:
        return None


def commits_since(tag):
    out = git("log", f"{tag}..HEAD" if tag else "HEAD", "--format=%s%x1f%b%x1e")
    commits = []
    for record in filter(None, (r.strip("\n") for r in out.split("\x1e"))):
        subject, _, body = record.partition("\x1f")
        m = TITLE.match(subject.strip())
        commits.append({
            "subject": subject.strip(),
            "type": m["type"] if m else "other",
            "scope": m["scope"] if m else None,
            "desc": m["desc"] if m else subject.strip(),
            "breaking": bool(m and m["bang"]) or "BREAKING CHANGE" in body,
        })
    return commits


def next_version(current, commits):
    major, minor, patch = (int(x) for x in current.split("."))
    if any(c["breaking"] for c in commits):
        return f"{major + 1}.0.0" if major > 0 else f"0.{minor + 1}.0"
    if any(c["type"] == "feat" for c in commits):
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"


def notes(version, commits):
    lines = [f"## [{version}] - {datetime.date.today().isoformat()}", ""]
    groups = {key: [] for key, _ in SECTIONS}
    other = []
    for c in commits:
        entry = f"- {'**BREAKING** ' if c['breaking'] else ''}{c['scope'] + ': ' if c['scope'] else ''}{c['desc']}"
        (groups[c["type"]] if c["type"] in groups else other).append(entry)
    for key, title in SECTIONS:
        if groups[key]:
            lines += [f"### {title}", "", *groups[key], ""]
    if other:
        lines += ["### Other changes", "", *other, ""]
    return "\n".join(lines)


def main():
    dry = "--dry-run" in sys.argv
    current = (ROOT / "VERSION").read_text().strip()
    tag = last_tag()
    commits = commits_since(tag)
    if not commits:
        sys.exit(f"Nothing to release since {tag or 'the start'}.")
    version = next_version(current, commits)
    text = notes(version, commits)
    print(f"{current} -> {version} ({len(commits)} commit(s) since {tag or 'the start'})\n\n{text}")
    if dry:
        return
    if git("rev-parse", "--abbrev-ref", "HEAD") != "main" or git("status", "--porcelain"):
        sys.exit("Run this on a clean, up-to-date main.")
    git("fetch", "-q", "origin", "main")
    if git("rev-parse", "HEAD") != git("rev-parse", "origin/main"):
        sys.exit("main differs from origin/main: pull first.")
    (ROOT / "VERSION").write_text(version + "\n")
    changelog = (ROOT / "CHANGELOG.md").read_text()
    head, sep, rest = changelog.partition("\n## ")
    (ROOT / "CHANGELOG.md").write_text(head.rstrip("\n") + "\n\n" + text + "\n" + (sep.lstrip("\n") + rest if sep else ""))
    for path, times in STAMPS:
        p = ROOT / path
        text_now, n = re.subn(rf'"version": "{re.escape(current)}"', f'"version": "{version}"', p.read_text(), count=times)
        if n != times:
            sys.exit(f"The version {current} isn't at the top of {path}")
        p.write_text(text_now)
    branch = f"release/v{version}"
    git("switch", "-c", branch)
    git("add", "VERSION", "CHANGELOG.md", *[p for p, _ in STAMPS])
    git("commit", "-m", f"chore(release): v{version}")
    git("push", "-u", "origin", branch)
    body = text + "\n\nMerging this publishes the page, tags v" + version + " and keeps the page with the GitHub release."
    print(subprocess.run(["gh", "pr", "create", "--title", f"chore(release): v{version}", "--body", body],
                         cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip())


if __name__ == "__main__":
    main()
