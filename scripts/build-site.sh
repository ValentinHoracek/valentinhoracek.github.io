#!/usr/bin/env bash
# Build the whole site into dist/ - used by the deploy (site.yml) and the release (release.yml).
# Needs: hugo (extended), node/npx. Run from the repository root: bash scripts/build-site.sh
set -euo pipefail

SASS_VERSION="${SASS_VERSION:-1.108.2}"

rm -rf dist
mkdir -p dist/css

# Blog (Hugo) under /blog
(cd blog && hugo --destination ../dist/blog --baseURL "/blog/")

# CSS is always built from SCSS, so a forgotten local recompile cannot ship.
npx --yes "sass@${SASS_VERSION}" --no-source-map scss/Main.scss dist/css/Main.css
npx --yes "sass@${SASS_VERSION}" --no-source-map --style=compressed scss/Main.scss dist/css/Main.min.css

# Pages and files of the site
cp index.html about.html contact.html contact.vcf 404.html sitemap.xml robots.txt favicon.ico dist/
cp -R .well-known assets dist/
touch dist/.nojekyll
if [ -f CNAME ]; then cp CNAME dist/CNAME; fi
