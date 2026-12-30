# Valentin Horacek Website

[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/ValentinHoracek/valentinhoracek.github.io/badge)](https://scorecard.dev/viewer/?uri=github.com/ValentinHoracek/valentinhoracek.github.io)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/17681/badge)](https://www.bestpractices.dev/projects/17681)

Source code of https://valentinhoracek.com, the personal website of Valentin Horacek:
professional profile (Tech and Consulting), About page with experience and skills, and a blog.
It is a static site (HTML, SCSS, Hugo for the blog) with no JavaScript, built, checked and
deployed by GitHub Actions, and served by GitHub Pages behind Cloudflare.

## Pages (URL interface)

| URL | Content |
|---|---|
| `/` | landing page |
| `/about` | experience, projects, education, certifications, skills |
| `/blog/` | blog |
| `/contact` | contact page (the NFC business card opens it as `/contact.html`) |
| `/contact.vcf` | vCard: name, title, email, links, photo (no phone) |
| `/404.html` | page for unknown addresses |
| `/sitemap.xml`, `/robots.txt` | for search engines and crawlers |
| `/.well-known/security.txt` | security contact (RFC 9116) |

## Get it, report a bug, contribute

- Get the code: `git clone https://github.com/ValentinHoracek/valentinhoracek.github.io.git`
- Bugs and ideas: [GitHub Issues](https://github.com/ValentinHoracek/valentinhoracek.github.io/issues)
- Contributing: [CONTRIBUTING.md](CONTRIBUTING.md)
- Security problems: [SECURITY.md](SECURITY.md)
- Changes: [CHANGELOG.md](CHANGELOG.md)

## Current Site Structure

1. Landing page entry point: [index.html](index.html)
2. Blog shell template: [blog/layouts/_default/baseof.html](blog/layouts/_default/baseof.html)
3. Blog list template: [blog/layouts/_default/list.html](blog/layouts/_default/list.html)
4. Blog post template: [blog/layouts/_default/single.html](blog/layouts/_default/single.html)
5. Blog navigation partial: [blog/layouts/partials/docs-nav.html](blog/layouts/partials/docs-nav.html)
6. Blog table-of-contents partial: [blog/layouts/partials/docs-toc.html](blog/layouts/partials/docs-toc.html)

The blog layout is a 3-column structure:

1. Left: post navigation grouped by year
2. Center: article/list reading surface
3. Right: in-page table of contents

## Styling and Source of Truth

SCSS is the source of truth.

Primary page styles:

1. Home page styles: [scss/4-Pages/_Home.scss](scss/4-Pages/_Home.scss)
2. Blog page styles: [scss/4-Pages/_Blog.scss](scss/4-Pages/_Blog.scss)

SCSS architecture:

1. Utilities: [scss/0-Utils](scss/0-Utils)
2. Tools: [scss/1-Tools](scss/1-Tools)
3. Base: [scss/2-Base](scss/2-Base)
4. Modules: [scss/3-Modules](scss/3-Modules)
5. Pages: [scss/4-Pages](scss/4-Pages)

Runtime CSS used by pages:

1. Landing page uses [css/Main.min.css](css/Main.min.css)
2. Blog uses [css/Main.min.css](css/Main.min.css)

Generated files:

1. Source-compiled CSS: [css/Main.css](css/Main.css)
2. Minified CSS: [css/Main.min.css](css/Main.min.css)

## Theme Behavior

The theme toggle on the blog, About and Contact pages is CSS-only (no JavaScript).
The choice is not remembered: every page starts with the system setting.

1. Default follows `prefers-color-scheme`
2. Manual override is done with the checkbox in [blog/layouts/_default/baseof.html](blog/layouts/_default/baseof.html)
3. Theme logic is implemented in [scss/4-Pages/_Blog.scss](scss/4-Pages/_Blog.scss) (blog) and [scss/4-Pages/_About.scss](scss/4-Pages/_About.scss) (About and Contact)

## Content Structure

Blog content root:

1. [blog/content/posts](blog/content/posts)

Current year folder:

1. [blog/content/posts/2026](blog/content/posts/2026)

Recommended post structure:

1. `blog/content/posts/YYYY/post_name/index.md`

## Local Preview Scripts

Use these scripts from [scripts](scripts):

1. Build static preview payload: [scripts/build-blog-preview.ps1](scripts/build-blog-preview.ps1)
2. Start local preview server: [scripts/start-blog-preview.ps1](scripts/start-blog-preview.ps1)

Preview output directory:

1. [dist](dist)

## Deployment

GitHub Pages deployment is defined in [/.github/workflows/site.yml](.github/workflows/site.yml):

The pipeline has three jobs: **build → checks → deploy**. Every push and pull request is built and checked; only a push to `main` is deployed, and only when all checks pass.

1. **Build:** Hugo builds the blog into `dist/blog`, SCSS is compiled into `dist/css` (CI always builds CSS from SCSS), root pages and assets are copied into `dist`.
2. **Checks** on the built `dist/`:
   - Site rules - [scripts/check-site-rules.py](scripts/check-site-rules.py): nothing that breaks the Content-Security-Policy (no scripts, inline styles or external resources), required files present, `security.txt` not expired.
   - HTML validation - html-validate, config [.htmlvalidate.json](.htmlvalidate.json).
   - Link check - lychee, config [lychee.toml](lychee.toml) (internal links, `#anchors` and external links; LinkedIn excluded).
   - Accessibility - pa11y-ci to WCAG 2.1 AA, config [.pa11yci.json](.pa11yci.json).
3. **Deploy:** one job signs the build provenance and packages the checked `dist/`; a separate job deploys it with `actions/deploy-pages` (Pages source: GitHub Actions). The deploy job then purges the Cloudflare cache (secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ZONE_ID` in the `github-pages` environment).

4. **Smoke test** - [scripts/smoke-test.py](scripts/smoke-test.py) via [smoke-test.yml](.github/workflows/smoke-test.yml): after each deploy it checks the live site (pages, redirects, security headers, TLS certificate) and that the live pages match the build. It also runs every day at 06:17 UTC and can be run locally: `python3 scripts/smoke-test.py`.

5. **OpenSSF Scorecard** - [scorecard.yml](.github/workflows/scorecard.yml) rates the repository security practices on every push to main and weekly; findings are in the Security tab, the score is in the badge above. Vulnerability reports: [SECURITY.md](SECURITY.md).

6. **Build provenance** - before the deploy, every file of the site gets a signed record of the workflow and commit that built it (`actions/attest-build-provenance`, visible under Attestations). Verify a live file: `gh attestation verify index.html --repo ValentinHoracek/valentinhoracek.github.io`.

7. **Lighthouse CI** - [lighthouserc.json](lighthouserc.json): main page, About and blog are measured 3 times each; the median must reach performance 90 and accessibility, best practices and SEO 100, or the deploy is stopped. The HTML reports are kept as the `lighthouse-reports` artifact of each run.

8. **Signed releases** - every GitHub Release gets `site-X.Y.Z.tar.gz` with signed build provenance (`.sigstore.json`, `.intoto.jsonl`) from [release.yml](.github/workflows/release.yml). The site is built by the same [scripts/build-site.sh](scripts/build-site.sh) as the deploy. Verify: `gh attestation verify site-1.0.0.tar.gz --repo ValentinHoracek/valentinhoracek.github.io`.

Pipeline hardening: actions pinned to commit SHAs and updated by Dependabot ([.github/dependabot.yml](.github/dependabot.yml)), build and check tools (Hugo, Sass, html-validate, pa11y-ci, Lighthouse CI, actionlint) pinned to exact versions and updated by Renovate ([renovate.json](renovate.json), only releases older than 3 days), read-only token except `pages: write` for the deploy job, no persisted checkout credentials, job timeouts, and actionlint on the workflow files.

Published paths:

1. Landing page at `/`
2. Blog at `/blog/`

## License

The code (HTML templates, SCSS, workflows and scripts) is licensed under the [MIT License](LICENSE).

The blog articles (`blog/content/`) are licensed under
[Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/):
you may share and adapt them for non-commercial purposes if you credit the author and link to the original.
Code snippets in the articles are under the MIT License, like the rest of the code.

Everything else is **not** licensed for reuse: the texts of the other pages, the CV,
the photos (`assets/img/`) and the personal information on the site are © Valentin Horacek,
all rights reserved. Do not reuse them without permission.
Third-party fonts in `assets/fonts/` keep their own licenses: IBM Plex Mono under the SIL Open Font License
(`assets/fonts/ibm-plex-mono/LICENSE.txt`), Hack under the MIT License with the Bitstream Vera license.
