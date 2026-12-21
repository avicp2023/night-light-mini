#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
VERSION="${1:-0.4.0-1}"
BINARY="${2:-$ROOT_DIR/dist/NightLightMini}"
PACKAGE_ROOT="$ROOT_DIR/build/debroot"
OUTPUT_DIR="$ROOT_DIR/dist"
PACKAGE_NAME="night-light-mini_${VERSION}_amd64.deb"

if [[ ! -f "$BINARY" ]]; then
  echo "Executable not found: $BINARY" >&2
  exit 1
fi

rm -rf "$PACKAGE_ROOT"
mkdir -p \
  "$PACKAGE_ROOT/DEBIAN" \
  "$PACKAGE_ROOT/usr/bin" \
  "$PACKAGE_ROOT/usr/share/applications" \
  "$PACKAGE_ROOT/usr/share/icons/hicolor/scalable/apps" \
  "$OUTPUT_DIR"

install -m 0755 "$BINARY" "$PACKAGE_ROOT/usr/bin/night-light-mini"
install -m 0755 "$ROOT_DIR/packaging/linux/night-light-mini-uninstall" \
  "$PACKAGE_ROOT/usr/bin/night-light-mini-uninstall"
install -m 0644 "$ROOT_DIR/packaging/linux/night-light-mini.desktop" \
  "$PACKAGE_ROOT/usr/share/applications/night-light-mini.desktop"
install -m 0644 "$ROOT_DIR/packaging/linux/night-light-mini-uninstall.desktop" \
  "$PACKAGE_ROOT/usr/share/applications/night-light-mini-uninstall.desktop"
install -m 0644 "$ROOT_DIR/assets/night-light.svg" \
  "$PACKAGE_ROOT/usr/share/icons/hicolor/scalable/apps/night-light-mini.svg"

sed "s/@VERSION@/$VERSION/g" \
  "$ROOT_DIR/packaging/linux/control.in" \
  > "$PACKAGE_ROOT/DEBIAN/control"

install -m 0755 "$ROOT_DIR/packaging/linux/preinst" "$PACKAGE_ROOT/DEBIAN/preinst"
install -m 0755 "$ROOT_DIR/packaging/linux/prerm" "$PACKAGE_ROOT/DEBIAN/prerm"
install -m 0755 "$ROOT_DIR/packaging/linux/postinst" "$PACKAGE_ROOT/DEBIAN/postinst"
install -m 0755 "$ROOT_DIR/packaging/linux/postrm" "$PACKAGE_ROOT/DEBIAN/postrm"

dpkg-deb --build --root-owner-group "$PACKAGE_ROOT" "$OUTPUT_DIR/$PACKAGE_NAME"
dpkg-deb --info "$OUTPUT_DIR/$PACKAGE_NAME"
echo "Created: $OUTPUT_DIR/$PACKAGE_NAME"
