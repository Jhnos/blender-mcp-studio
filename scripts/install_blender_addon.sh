#!/usr/bin/env bash
# Prepare the pinned upstream addon for manual installation in Blender.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(dirname "$SCRIPT_DIR")"
ADDON_DIR="$ROOT/tmp/blender-addon"

ADDON_REVISION=7636d13bded82eca58eb93c3f4cd8708dfdfbe8b
ADDON_SHA256=8a95c52fd0141a0e90943e96804845bd25b76c944f7355e422b96db971f50050
ADDON_URL="https://raw.githubusercontent.com/ahujasid/mcp-for-blender/$ADDON_REVISION/addon.py"
ADDON_FILE="$ADDON_DIR/blender_mcp.py"

matches_checksum() {
  local checksum
  checksum="$(shasum -a 256 < "$1")" && [[ "${checksum%% *}" == "$ADDON_SHA256" ]]
}

mkdir -p "$ADDON_DIR"
if [[ ! -f "$ADDON_FILE" ]] || ! matches_checksum "$ADDON_FILE"; then
  staging="$(mktemp "$ADDON_DIR/.download.XXXXXXXX")"
  trap 'rm -f "$staging"' EXIT
  curl -fsSL --proto '=https' "$ADDON_URL" -o "$staging"
  if ! matches_checksum "$staging"; then
    printf 'Blender MCP addon SHA-256 verification failed.\n' >&2
    exit 1
  fi
  mv -f "$staging" "$ADDON_FILE"
fi

printf '已校驗的 Blender MCP 外掛：%s\n' "$ADDON_FILE"
printf '%s\n' '在 Blender 的 Preferences > Add-ons 選擇 Install from Disk，選取上述檔案，再啟用 Blender MCP。'
