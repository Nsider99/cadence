"""Tap-tempo widget: turns tap intervals into a BPM estimate."""

import time
from gettext import gettext as _

from gi.repository import Gtk

from .animations import replay

# Number of taps averaged into the BPM estimate (last N taps, N - 1 intervals).
TAP_WINDOW = 5


class BpmTapper(Gtk.Box):
    def __init__(self, **kwargs):
        self.settings = kwargs.pop("settings")
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=24, **kwargs)
        self.set_halign(Gtk.Align.CENTER)
        self.set_valign(Gtk.Align.CENTER)

        self.taps = []  # monotonic timestamps of recent taps
        self.last_tap = 0.0
        self.current_bpm = 0
        self.total_taps = 0

        # Readout and hint share a box so they stay close together.
        readout = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        self.bpm_label = Gtk.Label(label="--")
        self.bpm_label.add_css_class("result-label")
        readout.append(self.bpm_label)

        # Fixed width keeps the layout from jumping as the text changes.
        self.guidance_label = Gtk.Label(label=_("Tap to start"))
        self.guidance_label.add_css_class("result-caption")
        self.guidance_label.set_width_chars(26)
        readout.append(self.guidance_label)
        self.append(readout)

        self.tap_btn = Gtk.Button(label=_("TAP"))
        self.tap_btn.add_css_class("pill")
        self.tap_btn.add_css_class("suggested-action")
        self.tap_btn.add_css_class("tap-btn")
        self.tap_btn.set_size_request(140, 80)
        self.tap_btn.set_tooltip_text(_("Tap along with the beat"))
        self.tap_btn.connect("clicked", self.on_tap)
        self.append(self.tap_btn)

        self.reset_btn = Gtk.Button(label=_("Reset"))
        self.reset_btn.add_css_class("flat")
        self.reset_btn.connect("clicked", self.reset)
        self.append(self.reset_btn)

    def tap(self):
        """Entry point for the `win.tap` action."""
        self.on_tap()

    def on_tap(self, _btn=None):
        now = time.monotonic()

        # Forget the session once the user stops tapping for a while.
        reset_after = self.settings.get_double("tap-reset-seconds")
        if self.taps and now - self.last_tap > reset_after:
            self.reset()

        replay(self.tap_btn, "pulse")

        self.last_tap = now
        self.taps = (self.taps + [now])[-TAP_WINDOW:]
        self.total_taps += 1

        if len(self.taps) < 2:
            self.bpm_label.set_label("--")
            self.guidance_label.set_label(_("First tap!"))
            return

        intervals = [b - a for a, b in zip(self.taps, self.taps[1:])]
        average = sum(intervals) / len(intervals)
        if average <= 0:
            return

        self.current_bpm = round(60.0 / average)
        self.bpm_label.set_label(str(self.current_bpm))
        replay(self.bpm_label, "value-changed")

        if self.total_taps >= TAP_WINDOW:
            self.guidance_label.set_label(_("Double-click the number to copy it"))
        else:
            self.guidance_label.set_label(_("Keep tapping…"))

    def reset(self, _btn=None):
        self.taps = []
        self.last_tap = 0.0
        self.current_bpm = 0
        self.total_taps = 0
        self.bpm_label.set_label("--")
        self.guidance_label.set_label(_("Tap to start"))
