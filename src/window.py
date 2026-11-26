"""Main window: page switching, actions and the calculator."""

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gettext import gettext as _

from gi.repository import Adw, Gio, Gtk

from .animations import replay
from .engine import calculate_new_bpm
from .tapper import BpmTapper


@Gtk.Template(resource_path="/io/github/nsider99/Cadence/window.ui")
class CadenceWindow(Adw.ApplicationWindow):
    __gtype_name__ = "CadenceWindow"

    stack = Gtk.Template.Child()
    toast_overlay = Gtk.Template.Child()
    app_menu_button = Gtk.Template.Child()
    tapper_container = Gtk.Template.Child()
    bpm_spin = Gtk.Template.Child()
    pitch_spin = Gtk.Template.Child()
    result_label = Gtk.Template.Child()

    def __init__(self, **kwargs):
        self.settings = kwargs.pop("settings")
        super().__init__(**kwargs)

        self.restore_window_state()

        # The tapper keeps its own state and lives on its own page.
        self.tapper_page = BpmTapper(settings=self.settings)
        self.tapper_container.append(self.tapper_page)

        # Double-click a readout to copy its value.
        self.add_copy_gesture(self.tapper_page.bpm_label, self.tapper_bpm_text)
        self.add_copy_gesture(self.result_label, self.result_label.get_label)

        self.stack.connect("notify::visible-child", self.on_tab_switch)
        self.connect("close-request", self.on_close_request)
        self.settings.connect("changed::decimal-places", lambda *_: self.update_result())

        self.create_actions()
        self.update_result()

    def set_app_menu_model(self, menu_model):
        self.app_menu_button.set_menu_model(menu_model)

    # Actions

    def create_actions(self):
        self.add_simple_action(
            "show-tapper", lambda: self.stack.set_visible_child_name("tapper")
        )
        self.add_simple_action(
            "show-calculator", lambda: self.stack.set_visible_child_name("calculator")
        )
        self.add_simple_action("tap", self.on_tap_action)
        self.add_simple_action("reset-tapper", self.tapper_page.reset)
        self.add_simple_action("pitch-up", lambda: self.adjust_pitch(1))
        self.add_simple_action("pitch-down", lambda: self.adjust_pitch(-1))

    def add_simple_action(self, name, callback):
        action = Gio.SimpleAction.new(name, None)
        action.connect("activate", lambda *_args: callback())
        self.add_action(action)

    def on_tap_action(self):
        # Space is only meaningful while the tapper is on screen.
        if self.stack.get_visible_child_name() == "tapper":
            self.tapper_page.tap()

    def adjust_pitch(self, direction):
        self.stack.set_visible_child_name("calculator")
        adjustment = self.pitch_spin.get_adjustment()
        step = adjustment.get_step_increment() or 1
        value = self.pitch_spin.get_value() + direction * step
        value = max(adjustment.get_lower(), min(adjustment.get_upper(), value))
        self.pitch_spin.set_value(value)

    def on_tab_switch(self, stack, _pspec):
        tapped_bpm = self.tapper_page.current_bpm
        if (
            tapped_bpm > 0
            and stack.get_visible_child_name() == "calculator"
            and self.settings.get_boolean("sync-tapper-to-calculator")
        ):
            self.bpm_spin.set_value(tapped_bpm)

    # Copy to clipboard

    def add_copy_gesture(self, widget, get_text):
        widget.set_cursor_from_name("pointer")
        gesture = Gtk.GestureClick()
        gesture.set_button(1)
        gesture.connect("pressed", self.on_readout_pressed, get_text)
        widget.add_controller(gesture)

    def on_readout_pressed(self, _gesture, n_press, _x, _y, get_text):
        if n_press != 2:
            return
        text = get_text()
        if not text:
            return
        self.get_display().get_clipboard().set(text)
        self.show_toast(_("Copied to clipboard"))

    def tapper_bpm_text(self):
        bpm = self.tapper_page.current_bpm
        return str(bpm) if bpm > 0 else ""

    def show_toast(self, message):
        toast = Adw.Toast.new(message)
        toast.set_timeout(2)
        self.toast_overlay.add_toast(toast)

    # Window state

    def restore_window_state(self):
        width = max(self.settings.get_int("window-width"), 300)
        height = max(self.settings.get_int("window-height"), 300)
        self.set_default_size(width, height)
        if self.settings.get_boolean("window-maximized"):
            self.maximize()

    def on_close_request(self, *_args):
        # Maximized geometry is not a useful default size, so keep the old one.
        if not self.is_maximized() and not self.is_fullscreen():
            self.settings.set_int("window-width", self.get_width())
            self.settings.set_int("window-height", self.get_height())
        self.settings.set_boolean("window-maximized", self.is_maximized())
        return False

    # Calculator

    @Gtk.Template.Callback()
    def on_input_changed(self, *_args):
        self.update_result()

    def update_result(self):
        new_bpm = calculate_new_bpm(
            self.bpm_spin.get_value(), self.pitch_spin.get_value()
        )
        precision = self.settings.get_int("decimal-places")
        text = f"{new_bpm:.{precision}f}"
        if text == self.result_label.get_label():
            return
        self.result_label.set_label(text)
        replay(self.result_label, "value-changed")
