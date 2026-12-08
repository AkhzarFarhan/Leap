#!/usr/bin/env bash
# Download the typesetting engine and fonts that build.py embeds into the book.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p vendor && cd vendor
for spec in pagedjs@0.4.3 @fontsource/source-serif-4@5.3.2 @fontsource/archivo@5.3.1 @fontsource/jetbrains-mono@5.3.1; do
  tgz=$(npm pack "$spec" --silent | tail -1)
  dir=${tgz%.tgz}
  mkdir -p "$dir" && tar xzf "$tgz" -C "$dir"
done
