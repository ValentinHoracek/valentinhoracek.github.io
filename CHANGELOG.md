# Changelog

All notable changes to this project are documented in this file.
The format follows [Common Changelog](https://common-changelog.org/), which is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

## [1.5.0] - 2026-12-30

### Changed

- Replace the blog icon on the home page with a link to the contact page ([#26](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/26))
- Link the About and contact pages without `.html`; the old addresses still work ([#26](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/26))
- Load smaller font files for a faster first load ([#26](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/26))

### Added

- Add dark mode with the light/dark toggle to the About and contact pages ([#26](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/26))
- Add Kubernetes and community work to the About page ([#26](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/26))

### Removed

- Remove the blog link from the 404 page until the first articles are published ([#26](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/26))
- Remove the LinkedIn and GitHub icons from the contact page header ([#26](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/26))

### Fixed

- Include the About and contact pages in the local preview ([#26](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/26))

## [1.4.1] - 2026-12-08

### Removed

- Remove two unused photos that were published with the site ([#23](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/23))
- Remove the unused Jekyll configuration and committed Python bytecode ([#23](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/23))

### Fixed

- Ignore Python bytecode in Git ([#23](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/23))

## [1.4.0] - 2026-12-08

### Changed

- License the blog articles under CC BY-NC 4.0 and link the licenses in the blog footer ([#22](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/22))
- Show the current year in the blog footer instead of a fixed one ([#22](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/22))
- Rename the blog to "Engineering & Delivery" with a new description ([#22](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/22))

### Added

- Add Open Graph preview cards and canonical links to the blog pages ([#22](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/22))
- Add an RSS feed of the articles at /blog/index.xml ([#22](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/22))
- Add the blog sitemap and the contact page to the sitemaps ([#22](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/22))
- Turn off animations for visitors who prefer reduced motion ([#22](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/22))

### Fixed

- Highlight the name in the top bar on hover, like the icons ([#22](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/22))

## [1.3.1] - 2026-12-07

### Fixed

- Deploy from a separate job after packaging, so the deploy always finds the uploaded site ([#21](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/21))

## [1.3.0] - 2026-12-07

### Changed

- Use the About top bar on the blog, with the name and the light/dark toggle ([#19](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/19))
- Bump Hugo from 0.125.7 to 0.171.2 and replace the deprecated `languageCode` with `locale` ([#19](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/19))

### Added

- Highlight code in blog posts with CSS classes that work with the Content Security Policy ([#19](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/19))
- Update the pinned build and check tools with Renovate, 3 days after their release ([#19](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/19))

### Fixed

- Keep code blocks dark in the blog dark mode instead of highlighting each line ([#19](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/19))

## [1.2.1] - 2026-12-07

### Added

- Check in the smoke test that no script is injected into the live pages ([#18](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/18))

### Fixed

- Load the new stylesheet right after a deploy instead of a cached one ([#18](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/18))

## [1.2.0] - 2026-12-07

### Added

- Add contact page with a vCard (no phone number) for the NFC business card ([#17](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/17))

## [1.1.0] - 2026-12-07

### Changed

- Build the site with one script shared by the deploy and the release ([#16](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/16))

### Added

- Attach a signed site archive with build provenance to every GitHub Release ([#16](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/16))
- Add the OpenSSF Best Practices badge (passing) ([#16](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/16))

## [1.0.0] - 2026-12-07

_Initial release._

### Added

- Add landing page with Tech and Consulting roles and the About page ([`383fbf3`](https://github.com/ValentinHoracek/valentinhoracek.github.io/commit/383fbf3))
- Serve the site on the custom domain valentinhoracek.com behind Cloudflare ([`b718a61`](https://github.com/ValentinHoracek/valentinhoracek.github.io/commit/b718a61))
- Self-host fonts, so the site loads no external resources ([`9c774af`](https://github.com/ValentinHoracek/valentinhoracek.github.io/commit/9c774af))
- Add `security.txt` and block AI training crawlers in `robots.txt` ([`409a639`](https://github.com/ValentinHoracek/valentinhoracek.github.io/commit/409a639), [`9208c9b`](https://github.com/ValentinHoracek/valentinhoracek.github.io/commit/9208c9b))
- Add pipeline with site rules, HTML, link and accessibility checks and SHA-pinned actions ([`e16b3e7`](https://github.com/ValentinHoracek/valentinhoracek.github.io/commit/e16b3e7))
- Add smoke test of the live site after each deploy and daily ([`ecbf9c6`](https://github.com/ValentinHoracek/valentinhoracek.github.io/commit/ecbf9c6))
- Add 404 page, link previews, sitemap, canonical URLs, photo and print styles ([`1be642a`](https://github.com/ValentinHoracek/valentinhoracek.github.io/commit/1be642a))
- Add OpenSSF Scorecard and the security policy ([`5153a5a`](https://github.com/ValentinHoracek/valentinhoracek.github.io/commit/5153a5a))
- Add MIT license for the code ([#12](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/12))
- Sign build provenance of every deployed file ([#13](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/13))
- Add Lighthouse CI with minimum scores ([#14](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/14))
- Document contribution process and release notes ([#15](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/15))

### Fixed

- Fix contrast of the active link in the blog navigation ([`e16b3e7`](https://github.com/ValentinHoracek/valentinhoracek.github.io/commit/e16b3e7))
- Require TLS 1.2 or newer in the smoke test ([#13](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/13))
- Remove prohibited `aria-label` from the blog theme toggle ([#14](https://github.com/ValentinHoracek/valentinhoracek.github.io/pull/14))

[1.5.0]: https://github.com/ValentinHoracek/valentinhoracek.github.io/releases/tag/v1.5.0
[1.4.1]: https://github.com/ValentinHoracek/valentinhoracek.github.io/releases/tag/v1.4.1
[1.4.0]: https://github.com/ValentinHoracek/valentinhoracek.github.io/releases/tag/v1.4.0
[1.3.1]: https://github.com/ValentinHoracek/valentinhoracek.github.io/releases/tag/v1.3.1
[1.3.0]: https://github.com/ValentinHoracek/valentinhoracek.github.io/releases/tag/v1.3.0
[1.2.1]: https://github.com/ValentinHoracek/valentinhoracek.github.io/releases/tag/v1.2.1
[1.2.0]: https://github.com/ValentinHoracek/valentinhoracek.github.io/releases/tag/v1.2.0
[1.1.0]: https://github.com/ValentinHoracek/valentinhoracek.github.io/releases/tag/v1.1.0
[1.0.0]: https://github.com/ValentinHoracek/valentinhoracek.github.io/releases/tag/v1.0.0
