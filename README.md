<p align="center">
  <img src="data/icons/hicolor/scalable/apps/io.github.nsider99.Cadence.svg" width="128" height="128" alt="Cadence icon">
</p>

<h1 align="center">Cadence</h1>

<p align="left">
  A small app for musicians and producers. Tap along to a song to work out its
  tempo, or turn a pitch shift in semitones into a new BPM.
</p>

![The BPM tapper](data/screenshots/tapper-light.png)

## Features

- **BPM tapper** — averages your last taps and resets stale sessions after a
  configurable pause; `Space` taps, `Ctrl+R` resets.
- **Calculator** — `new_bpm = bpm × 2^(semitones / 12)`, with adjustable decimal places.
- Syncs the tapped BPM into the calculator, remembers window size and maximized
  state, and follows the system theme or forces light/dark in the preferences.
- Double-click the BPM or the result to copy it.
- Keyboard shortcuts for everything (`Ctrl+K` lists them).

## Install

### Released bundle

Every tagged release publishes a self-contained `.flatpak` on the
[releases page](https://github.com/Nsider99/cadence/releases):

```sh
flatpak install --user ./cadence-0.1.1.flatpak
flatpak run io.github.nsider99.Cadence
```

The bundle ships only the app: Python, GTK 4 and libadwaita come from the GNOME
runtime it depends on, which Flatpak fetches from Flathub during installation. Cadence
itself is not published to Flathub. Remove it again with
`flatpak uninstall io.github.nsider99.Cadence`.

### From source

Requires Python 3, GTK 4, libadwaita ≥ 1.7, meson and ninja — that means Fedora 42+,
Arch or Debian 13+. Distributions still on libadwaita 1.5, such as Ubuntu 24.04, have
to use the bundle above.

```sh
meson setup build --prefix="$HOME/.local"
meson install -C build
cadence
```

`ninja -C build uninstall` removes it again.

## Screenshots

| Light | Dark |
| --- | --- |
| ![Tapping a tempo](data/screenshots/tapper-light.png) | ![Tapping a tempo in the dark style](data/screenshots/tapper-dark.png) |
| ![Converting a pitch shift into a new tempo](data/screenshots/calculator-light.png) | ![The calculator in the dark style](data/screenshots/calculator-dark.png) |

## Building the Flatpak bundle

Run these from the root of a clone of this repository — the manifest path and the script
are relative:

```sh
flatpak install flathub org.gnome.Sdk//51 org.gnome.Platform//51
./build-bundle.sh                              # -> cadence-0.1.1.flatpak
flatpak install --user ./cadence-0.1.1.flatpak
```

The script takes the version from `meson.build` (override with
`./build-bundle.sh 0.2.0`), builds the manifest's git source on the `stable` branch, and
records Flathub as the bundle's runtime source so `flatpak install` can resolve the GNOME
runtime by itself. It needs the GNOME SDK, plus either `flatpak-builder` or the Flathub
app `org.flatpak.Builder`, which the script falls back to.
The manifest builds the `v0.1.1` tag of the upstream repository, so tag and push the
release commit before building. For a development build of the working tree, replace the
manifest source with `{"type": "dir", "path": "."}` and run
`flatpak-builder --user --install --force-clean --default-branch=stable build-flatpak
io.github.nsider99.Cadence.json` (the explicit `--default-branch=stable` keeps the ref
matching the released one; otherwise the build lands on a branch named after the app ID);
`flatpak run io.github.nsider99.Cadence` then starts it from `stable`.

## License

GPL-3.0-or-later. See [COPYING](COPYING).
