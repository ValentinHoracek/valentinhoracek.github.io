#!/usr/bin/env bash
# Build the whole site into dist/ - used by the deploy (site.yml) and the release (release.yml).
# Needs: hugo (extended), node/npx. Run from the repository root: bash scripts/build-site.sh
set -euo pipefail

# renovate: datasource=npm depName=sass
SASS_VERSION="${SASS_VERSION:-1.108.2}"

rm -rf dist
mkdir -p dist/css

# Blog (Hugo) under /blog
# baseURL (https://valentinhoracek.com/blog/) is set in blog/hugo.toml: canonical links, Open Graph,
# the RSS feed and the sitemap need absolute addresses. Links between pages stay relative.
(cd blog && hugo --destination ../dist/blog)

# CSS is always built from SCSS, so a forgotten local recompile cannot ship.
npx --yes "sass@${SASS_VERSION}" --no-source-map scss/Main.scss dist/css/Main.css
npx --yes "sass@${SASS_VERSION}" --no-source-map --style=compressed scss/Main.scss dist/css/Main.min.css

# Pages and files of the site
cp index.html about.html contact.html contact.vcf 404.html sitemap.xml robots.txt favicon.ico dist/
cp -R .well-known assets dist/
touch dist/.nojekyll
if [ -f CNAME ]; then cp CNAME dist/CNAME; fi

# Cache busting: link the stylesheet with a fingerprint of its content (Main.min.css?v=<hash>).
# Browsers keep CSS for hours; a new fingerprint makes them load the new file right after a deploy.
css_hash="$(sha256sum dist/css/Main.min.css | cut -c1-10)"
find dist -name '*.html' -exec sed -i -E "s#(href=\"/?css/Main\.min\.css)\"#\1?v=${css_hash}\"#g" {} +
if ! grep -q "Main.min.css?v=${css_hash}" dist/index.html; then
  echo "Cache busting failed: stylesheet link in dist/index.html not updated" >&2
  exit 1
fi
