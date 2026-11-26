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
flatpak-builder --user --install --force-clean build-flatpak com.example.Cadence.json
flatpak run com.example.Cadence
```

The manifest builds the `v0.1.0` tag of the upstream repository, so push that tag
before building. For local development, replace the source with
`{"type": "dir", "path": "."}`.

## Publishing checklist

- Pick an app ID you own, e.g. `io.github.<username>.Cadence`, and replace the old one
  (`grep -rl com.example.Cadence . | xargs sed -i 's/com\.example\.Cadence/io.github.<username>.Cadence/g'`),
  then rename the files in `data/` that carry the ID in their name.
- Update `PROJECT_URL` / `ISSUE_URL` in `src/main.py`, the URLs in the metainfo file,
  and the git URL in the manifest.
- Add screenshots to the metainfo file and bump the `<releases>` entry for each tag.

## License

GPL-3.0-or-later. See [COPYING](COPYING).
