# Cadence

A small libadwaita app for musicians: tap a tempo, or convert a pitch shift into a new BPM.

## Features

- **BPM Tapper** — averages your last taps, resets stale sessions after a configurable pause.
- **Calculator** — `new_bpm = bpm × 2^(semitones / 12)`, with adjustable decimals.
- Double-click the BPM or result to copy it.
- Syncs the tapped BPM into the calculator, remembers window size, follows the system theme.
- Keyboard shortcuts for everything (`Ctrl+K` lists them).

## Build and run

Requires Python 3, GTK 4, libadwaita ≥ 1.7, meson and ninja.

```sh
meson setup build --prefix="$HOME/.local"
meson install -C build
cadence
```

## Flatpak

```sh
flatpak install flathub org.gnome.Sdk//51 org.gnome.Platform//51
flatpak-builder --user --install --force-clean build-flatpak io.github.nsider99.Cadence.json
flatpak run io.github.nsider99.Cadence
```

The manifest builds the `v0.1.0` tag of the upstream repository, so push that tag
before building. For local development, replace the source with
`{"type": "dir", "path": "."}`.

## Publishing checklist

- The app ID is `io.github.nsider99.Cadence` — keep the file names in `data/` in sync if
  it ever changes.
- For each release: bump the version in `meson.build`, add a `<release>` entry to the
  metainfo file, tag the commit, and push the tag — the Flatpak manifest builds that tag.
- Add screenshots to the metainfo file.

## License

GPL-3.0-or-later. See [COPYING](COPYING).
