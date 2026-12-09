#!/usr/bin/env python3
"""Add app releases missing from _pages/changelog.md, using tagged release notes in g33kdev/vdex.

Reads every `mobile-X.Y.Z` tag newer than the newest version in the changelog, takes the en-US
text from mobile/release_notes.json at that tag, checks pubspec.yaml reports the same version,
and inserts the entries under the "## Changelog" heading, newest first.

Exit codes: 0 = changelog updated or already up to date, 1 = error (nothing written).
Requires an authenticated `gh` CLI.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = "g33kdev/vdex"
NOTES_PATH = "mobile/release_notes.json"
PUBSPEC_PATH = "mobile/pubspec.yaml"
LANGUAGE = "en-US"
TAG_RE = re.compile(r"^mobile-(\d+)\.(\d+)\.(\d+)$")
ENTRY_RE = re.compile(r"^### \*\*Version (\d+)\.(\d+)\.(\d+)\*\*[ \t]*$", re.MULTILINE)
HEADING_RE = re.compile(r"^##\s+Changelog[ \t]*$", re.MULTILINE)
DEFAULT_CHANGELOG = Path(__file__).resolve().parents[3] / "_pages" / "changelog.md"


class Error(Exception):
    pass


def gh_api(path, raw=False):
    cmd = ["gh", "api", path]
    if raw:
        cmd += ["-H", "Accept: application/vnd.github.raw"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise Error(f"gh api {path} failed: {result.stderr.strip()}")
    return result.stdout


def list_tag_versions():
    out = subprocess.run(
        ["gh", "api", "--paginate", f"repos/{REPO}/tags?per_page=100", "--jq", ".[].name"],
        capture_output=True, text=True,
    )
    if out.returncode != 0:
        raise Error(f"listing tags failed: {out.stderr.strip()}")
    versions = []
    for name in out.stdout.split():
        m = TAG_RE.match(name)
        if m:
            versions.append(tuple(int(x) for x in m.groups()))
    return sorted(versions)


def fmt(version):
    return ".".join(map(str, version))


def notes_text(ref):
    data = json.loads(gh_api(f"repos/{REPO}/contents/{NOTES_PATH}?ref={ref}", raw=True))
    texts = [item.get("text", "") for item in data if item.get("language") == LANGUAGE]
    if len(texts) != 1 or not texts[0].strip():
        raise Error(f"{NOTES_PATH} at {ref} has no single {LANGUAGE} entry with text")
    return texts[0]


def pubspec_version(ref):
    pubspec = gh_api(f"repos/{REPO}/contents/{PUBSPEC_PATH}?ref={ref}", raw=True)
    m = re.search(r"^version:\s*(\d+)\.(\d+)\.(\d+)", pubspec, re.MULTILINE)
    if not m:
        raise Error(f"no version line in {PUBSPEC_PATH} at {ref}")
    return tuple(int(x) for x in m.groups())


def to_bullets(text, ref):
    bullets = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if not line.startswith(("* ", "- ")):
            raise Error(f"unexpected non-bullet line in release notes at {ref}: {line!r}")
        bullets.append("- " + line[2:].strip())
    return bullets


def build_entry(version, bullets):
    return f"### **Version {fmt(version)}**\n\nWhat's New:\n\n" + "\n".join(bullets)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dry-run", action="store_true", help="print new entries without writing")
    parser.add_argument("--changelog", type=Path, default=DEFAULT_CHANGELOG)
    args = parser.parse_args()

    text = args.changelog.read_text()
    listed = [tuple(int(x) for x in m) for m in ENTRY_RE.findall(text)]
    if not listed:
        raise Error(f"no '### **Version X.Y.Z**' entries found in {args.changelog}")
    newest_listed = max(listed)

    tags = list_tag_versions()
    if not tags:
        raise Error(f"no mobile-X.Y.Z tags found in {REPO}")
    missing = [v for v in tags if v > newest_listed]

    entries = []
    for version in sorted(missing, reverse=True):
        ref = f"mobile-{fmt(version)}"
        actual = pubspec_version(ref)
        if actual != version:
            raise Error(f"{ref}: pubspec.yaml says {fmt(actual)}, expected {fmt(version)}")
        entries.append(build_entry(version, to_bullets(notes_text(ref), ref)))
        print(f"added {fmt(version)} from {ref}", file=sys.stderr)

    if notes_text("main") != notes_text(f"mobile-{fmt(tags[-1])}"):
        print(
            f"warning: {NOTES_PATH} on main differs from mobile-{fmt(tags[-1])}; "
            "those notes are not tagged yet and were not added",
            file=sys.stderr,
        )

    if not entries:
        print(f"changelog is up to date (newest: {fmt(newest_listed)})", file=sys.stderr)
        return 0

    block = "\n\n".join(entries)
    if args.dry_run:
        print(block)
        return 0

    heading = HEADING_RE.search(text)
    if not heading:
        raise Error(f"no '## Changelog' heading in {args.changelog}")
    rest = text[heading.end():].lstrip("\n")
    args.changelog.write_text(text[: heading.end()] + "\n\n" + block + "\n\n" + rest)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Error as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
