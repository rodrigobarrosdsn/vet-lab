#!/bin/sh
# Build gate for institutional site. Passes before site/ exists (greenfield).
set -e
if [ ! -f site/package.json ]; then
  exit 0
fi
npm --prefix site ci
npm --prefix site run build
npm --prefix site test
