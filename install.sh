#!/usr/bin/env bash
# Installs all media skills into ~/.claude/skills
set -euo pipefail
DEST="${HOME}/.claude/skills"
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$DEST"
cp -r "$HERE"/skills/* "$DEST"/
# Remotion skills have no license file, so they are fetched from the official repo instead of being copied here
TMP="$(mktemp -d)"
git clone -q --depth 1 https://github.com/remotion-dev/skills.git "$TMP/remotion"
cp -r "$TMP"/remotion/skills/* "$DEST"/
rm -rf "$TMP"
echo "Installed skills into $DEST"
