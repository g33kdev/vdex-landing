---
name: update-changelog
description: Update the landing page changelog (_pages/changelog.md) with app releases missing from it, using the release notes in the g33kdev/vdex repo. Use when asked to update, bump or sync the changelog, or add a new app version to it.
---

# Update the changelog from app release notes

`update_changelog.py` (next to this file) does all the work. Run it; don't fetch release notes or edit the changelog by hand.

## Steps

1. Preview what would be added:

   ```sh
   python3 .agents/skills/update-changelog/update_changelog.py --dry-run
   ```

2. If it lists versions to add, run it again without `--dry-run` to write them, then show `git diff _pages/changelog.md`.

3. Report what the script printed to stderr: which versions it added and from which tags, or that the changelog is up to date. Pass on any `warning:` line as is.

## If it fails

The script exits 1 and writes nothing on any error. Report the `error:` line to the user; don't work around it by editing the changelog by hand. Common causes:

- `gh` isn't authenticated, or can't access the private `g33kdev/vdex` repo.
- `pubspec.yaml` at a tag reports a different version from the tag name.
- A tag's `release_notes.json` has no `en-US` entry, or has a line that isn't a `* ` bullet.

## What the script does

It finds the newest `### **Version X.Y.Z**` in `_pages/changelog.md`, then takes every `mobile-X.Y.Z` tag in `g33kdev/vdex` that's newer. For each tag, it:

- reads the `en-US` text from `mobile/release_notes.json`;
- checks that `mobile/pubspec.yaml` reports the same version;
- turns the `* ` bullets into the changelog's format.

The new entries go under `##  Changelog`, newest first. Existing entries are never changed, so running it twice changes nothing. It also warns, but adds nothing, if the release notes on `main` differ from the latest tag's, which means a release that isn't tagged yet.
