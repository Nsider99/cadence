#!/bin/sh
#
# build-bundle.sh - build a distributable .flatpak bundle from the manifest.
#
# Produces cadence-<version>.flatpak in the repository root. The bundle records
# Flathub as its runtime source, so installing it pulls org.gnome.Platform
# automatically instead of failing with "runtime not installed".
#
# Usage: ./build-bundle.sh [version]
#
# The version defaults to the one in meson.build. The manifest builds the git tag
# of the upstream repository, so tag and push the release commit before running.

set -eu

APP_ID=io.github.nsider99.Cadence
MANIFEST="$APP_ID.json"
RUNTIME_REPO=https://flathub.org/repo/flathub.flatpakrepo
BRANCH=stable
BUILD_DIR=build-flatpak
REPO_DIR=repo

cd "$(dirname "$0")"

VERSION=${1:-$(sed -n "s/^ *version: '\([^']*\)',/\1/p" meson.build)}
if [ -z "$VERSION" ]; then
    echo "Could not read the version from meson.build; pass it explicitly." >&2
    exit 1
fi
BUNDLE=cadence-$VERSION.flatpak

if ! command -v flatpak >/dev/null 2>&1; then
    echo "flatpak not found." >&2
    exit 1
fi

# Prefer a host flatpak-builder; fall back to the sandboxed Flathub app, which
# bundles its own copy (the SDK still comes from the host installation).
USE_BUILDER_APP=0
if command -v flatpak-builder >/dev/null 2>&1; then
    :
elif flatpak info org.flatpak.Builder >/dev/null 2>&1; then
    USE_BUILDER_APP=1
    echo "flatpak-builder not found, using the org.flatpak.Builder app." >&2
else
    echo "flatpak-builder not found. Install it (e.g. 'sudo dnf install flatpak-builder'" >&2
    echo "or 'sudo apt install flatpak-builder'), or install org.flatpak.Builder from Flathub." >&2
    exit 1
fi

run_builder() {
    if [ "$USE_BUILDER_APP" = 1 ]; then
        flatpak run --command=flatpak-builder --share=network \
            --filesystem="$PWD" org.flatpak.Builder "$@"
    else
        flatpak-builder --user --install-deps-from=flathub "$@"
    fi
}

rm -rf "$BUILD_DIR" "$REPO_DIR"
run_builder \
    --force-clean \
    --default-branch="$BRANCH" \
    --repo="$REPO_DIR" \
    "$BUILD_DIR" \
    "$MANIFEST"

flatpak build-bundle \
    --runtime-repo="$RUNTIME_REPO" \
    "$REPO_DIR" \
    "$BUNDLE" \
    "$APP_ID" \
    "$BRANCH"

echo "Built $BUNDLE"
echo "Install it with: flatpak install --user ./$BUNDLE"
