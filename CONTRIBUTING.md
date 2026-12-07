# Contributing

This is the personal website of Valentin Horacek (https://valentinhoracek.com).
Bug reports, ideas and fixes are welcome.

## Reporting a bug or an idea

Open an issue: https://github.com/ValentinHoracek/valentinhoracek.github.io/issues
Describe what you saw, where (URL, browser, screen size) and what you expected.

Security problems: do **not** open an issue, follow [SECURITY.md](SECURITY.md).

## Proposing a change

1. Fork the repository and create a branch.
2. Make the change and check it locally (see "Checks" below).
3. Open a pull request to `main`. Describe what changed and why.
4. All checks in the pipeline must pass. `main` is protected: changes go in only through
   pull requests with passing checks.
5. I review every pull request and reply to it.

Content of the site (texts, CV, photos) is personal: pull requests change code and fixes,
not the content. See the License section in the [README](README.md#license).

## Requirements for code

The live site sends a strict Content-Security-Policy, so:

- No JavaScript.
- No inline styles (`style=` or `<style>`); all styles go to SCSS in `scss/`, compiled to `css/`.
- No external resources (CDN fonts, scripts, images); everything is served from this site.
- Pages must pass the HTML validation, link check and accessibility checks (WCAG 2.1 AA).
- Workflow changes: every action pinned to a full commit SHA, least-privilege permissions.

## Checks

The pipeline ([site.yml](.github/workflows/site.yml)) runs on every pull request:

| Check | Tool |
|---|---|
| Site rules (CSP, required files, security.txt) | `python3 scripts/check-site-rules.py dist` |
| HTML validation | html-validate |
| Links | lychee |
| Accessibility | pa11y-ci (axe + HTML_CodeSniffer) |
| Performance, accessibility, best practices, SEO | Lighthouse CI |
| Workflow lint | actionlint |
| Static analysis | CodeQL, OpenSSF Scorecard |

After each deploy the smoke test (`python3 scripts/smoke-test.py`) checks the live site.

## Tests for new functionality

New functionality comes with a check for it: a new page is added to the required files,
the accessibility and Lighthouse checks and the smoke test; a new rule for the site gets
a check in `scripts/check-site-rules.py` or `scripts/smoke-test.py`.

## Release notes

Releases follow [Semantic Versioning](https://semver.org/) (`1.0.0`) and the notes follow
[Common Changelog](https://common-changelog.org/) in [CHANGELOG.md](CHANGELOG.md).

For a release: add the entry to CHANGELOG.md in the pull request, merge it, then create a
GitHub Release with the tag `vX.Y.Z` on `main` and the same notes.
The workflow [release.yml](.github/workflows/release.yml) then attaches the signed site archive
(`site-X.Y.Z.tar.gz` with its Sigstore and in-toto provenance) to the release.

- **Major** (`2.0.0`): the site is redesigned or URLs are removed or moved.
- **Minor** (`1.1.0`): a new page, section or feature.
- **Patch** (`1.0.1`): fixes and small changes.

Blog posts and text changes are content, not code: they are deployed with a normal pull request,
without a CHANGELOG entry or a release. If the same pull request also changes code (for example
a new style for blog posts), that code change gets its entry and version as usual.
