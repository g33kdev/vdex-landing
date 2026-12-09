# AGENTS.md

This file provides guidance to AI coding agents working with code in this repository.

## What this is

The marketing landing page for **VDex**, an iOS/Android CVE lookup app by g33kdev. It is a fork of Emil Baehr's "Automatic App Landing Page" Jekyll template (see README.md, which describes the upstream template, not VDex specifically). There is no application code, no tests and no linter: the site is static Jekyll with Liquid templates and Sass.

## Commands

```sh
bundle install                       # installs the github-pages gem (pins Jekyll + plugins)
bundle exec jekyll serve --livereload  # local dev server on :4000 (livereload on :35729)
bundle exec jekyll build             # build into _site/
```

The only "test" is that the build succeeds. A devcontainer (`.devcontainer/`) and VS Code tasks (`.vscode/tasks.json`) wrap these same commands.

## Deployment

The repo is now on GitHub (`g33kdev/vdex-landing`); work lands on `main` through PRs. The `github-pages` gem and `CNAME` support GitHub Pages hosting. There is also a legacy `.gitlab-ci.yml` from when the project lived on GitLab: it builds with `JEKYLL_ENV=production`, runs `jekyll build -d test` as a check on non-`main` branches, and builds `public/` for GitLab Pages on `main`. There is no GitHub Actions workflow.

## How the site is put together

- **`_config.yml` is the main content source.** App name, price, description, store links, contact email, the feature list and all theme colors live here. Most content changes (e.g. price updates) are edits to this file only.
- `index.html` (layout `default`) renders the home page from `site.*` values via `_includes/` partials. `_layouts/page.html` wraps markdown pages.
- `main.scss` has empty front matter so Jekyll runs it through Liquid first: it injects colors and image paths from `_config.yml` into Sass variables, then imports the partials in `_sass/`.
- `_pages/` is a Jekyll collection (`output: true`, permalink `/:path/`). Each `.md` becomes a page; front matter `include_in_header: true` adds it to the top nav, and every page is listed in the footer.
- `_includes/appstoreimages.html` calls the iTunes lookup API at runtime using `ios_app_id` and fills in the app name, icon, price and App Store link **only where the corresponding `_config.yml` value is empty**. Values set in `_config.yml` take precedence.
- `_includes/screencontent.html` picks the device screenshot/video by scanning `site.static_files` under `assets/screenshot/` and `assets/videos/`; file names don't matter, only the folder and extension.

## Changelog conventions

`_pages/changelog.md` lists releases newest first. Follow the existing entry format:

```markdown
### **Version X.Y.Z**

What's New:

- Short description of change
```
