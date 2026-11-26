"""Application entry point: CSS, actions, preferences and dialogs."""

import sys

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gettext import gettext as _

from gi.repository import Adw, Gdk, Gio, Gtk

from .window import CadenceWindow

APP_ID = "com.example.Cadence"
APP_NAME = "Cadence"
CSS_RESOURCE_PATH = "/com/example/Cadence/style.css"

COLOR_SCHEMES = ("system", "light", "dark")

# TODO: point these at the real repository before publishing.
PROJECT_URL = "https://example.org"
ISSUE_URL = "https://example.org/issues"


class CadenceApp(Adw.Application):
    def __init__(self, version="0.0.0"):
        super().__init__(
            application_id=APP_ID,
            flags=Gio.ApplicationFlags.FLAGS_NONE,
        )
        self.settings = Gio.Settings.new(APP_ID)
        self._version = version
        self._prefs_dialog = None
        self._shortcuts_window = None

    def do_startup(self):
        Adw.Application.do_startup(self)
        self.load_css()
        self.create_actions()
        self.apply_color_scheme()

    def do_activate(self):
        win = self.get_active_window()
        if win is None:
            win = CadenceWindow(application=self, settings=self.settings)
            win.set_app_menu_model(self.build_app_menu())
        win.present()

    # Actions

    def create_actions(self):
        handlers = {
            "quit": self.on_quit_action,
            "about": self.on_about_action,
            "shortcuts": self.on_shortcuts_action,
            "preferences": self.on_preferences_action,
        }
        for name, handler in handlers.items():
            action = Gio.SimpleAction.new(name, None)
            action.connect("activate", handler)
            self.add_action(action)

        accels = {
            "app.quit": ["<primary>q"],
            "app.preferences": ["<primary>comma"],
            "app.shortcuts": ["<primary>k"],
            "win.show-tapper": ["<primary>1"],
            "win.show-calculator": ["<primary>2"],
            "win.tap": ["space"],
            "win.reset-tapper": ["<primary>r"],
            "win.pitch-up": ["<primary>u"],
            "win.pitch-down": ["<primary>d"],
        }
        for action, keys in accels.items():
            self.set_accels_for_action(action, keys)

    def build_app_menu(self):
        menu = Gio.Menu()
        menu.append(_("Preferences"), "app.preferences")
        menu.append(_("Keyboard Shortcuts"), "app.shortcuts")
        menu.append(_("About Cadence"), "app.about")
        return menu

    def on_quit_action(self, *_args):
        self.quit()

    # Preferences

    def on_preferences_action(self, *_args):
        parent = self.get_active_window()
        if parent is None:
            return
        if self._prefs_dialog is None:
            self._prefs_dialog = self.create_preferences_dialog()
        self._prefs_dialog.present(parent)

    def create_preferences_dialog(self):
        dialog = Adw.PreferencesDialog(title=_("Preferences"))
        dialog.set_search_enabled(False)

        page = Adw.PreferencesPage(title=_("General"))
        self.populate_preferences_page(page)
        dialog.add(page)
        return dialog

    def populate_preferences_page(self, page):
        appearance = Adw.PreferencesGroup(title=_("Appearance"))
        page.add(appearance)

        stored = self.settings.get_string("color-scheme")
        color_row = Adw.ComboRow(
            title=_("Color Scheme"),
            subtitle=_("Choose the app appearance"),
            model=Gtk.StringList.new([_("Follow System"), _("Light"), _("Dark")]),
        )
        color_row.set_selected(
            COLOR_SCHEMES.index(stored) if stored in COLOR_SCHEMES else 0
        )
        color_row.connect("notify::selected", self.on_color_scheme_changed)
        appearance.add(color_row)

        behavior = Adw.PreferencesGroup(title=_("Behavior"))
        page.add(behavior)

        sync_row = Adw.SwitchRow(
            title=_("Sync Tapper to Calculator"),
            subtitle=_("Use the last tapped BPM in the Calculator tab"),
        )
        self.settings.bind(
            "sync-tapper-to-calculator",
            sync_row,
            "active",
            Gio.SettingsBindFlags.DEFAULT,
        )
        behavior.add(sync_row)

        timeout_row = Adw.SpinRow.new_with_range(1.0, 8.0, 0.1)
        timeout_row.set_title(_("Tap Timeout"))
        timeout_row.set_subtitle(_("Seconds before tap history resets"))
        timeout_row.set_digits(1)
        timeout_row.set_value(self.settings.get_double("tap-reset-seconds"))
        timeout_row.connect("notify::value", self.on_tap_timeout_changed)
        behavior.add(timeout_row)

        precision_row = Adw.SpinRow.new_with_range(0, 6, 1)
        precision_row.set_title(_("Calculator Precision"))
        precision_row.set_subtitle(_("Number of decimals in calculated BPM"))
        precision_row.set_digits(0)
        precision_row.set_value(self.settings.get_int("decimal-places"))
        precision_row.connect("notify::value", self.on_precision_changed)
        behavior.add(precision_row)

    def on_color_scheme_changed(self, row, _pspec):
        scheme = COLOR_SCHEMES[row.get_selected()]
        self.settings.set_string("color-scheme", scheme)
        self.apply_color_scheme()

    def on_tap_timeout_changed(self, row, _pspec):
        self.settings.set_double("tap-reset-seconds", row.get_value())

    def on_precision_changed(self, row, _pspec):
        self.settings.set_int("decimal-places", int(row.get_value()))

    # Dialogs

    def on_about_action(self, *_args):
        about = Adw.AboutDialog(
            application_name=APP_NAME,
            application_icon=APP_ID,
            version=self._version,
            developers=["Nikos"],
            copyright="© 2026 Nikos",
            translator_credits=_("translator-credits"),
            issue_url=ISSUE_URL,
            website=PROJECT_URL,
        )
        about.present(self.get_active_window())

    def on_shortcuts_action(self, *_args):
        if self._shortcuts_window is None:
            self._shortcuts_window = self.create_shortcuts_window()

        parent = self.get_active_window()
        if parent is not None and parent is not self._shortcuts_window:
            self._shortcuts_window.set_transient_for(parent)
            self._shortcuts_window.set_modal(True)
            self._shortcuts_window.set_destroy_with_parent(True)
        self._shortcuts_window.present()

    def create_shortcuts_window(self):
        builder = Gtk.Builder.new_from_resource(
            "/com/example/Cadence/shortcuts-dialog.ui"
        )
        shortcuts_window = builder.get_object("shortcuts_window")
        shortcuts_window.set_application(self)
        return shortcuts_window

    # Theme and CSS

    def apply_color_scheme(self):
        scheme = self.settings.get_string("color-scheme")
        if scheme == "light":
            color_scheme = Adw.ColorScheme.FORCE_LIGHT
        elif scheme == "dark":
            color_scheme = Adw.ColorScheme.FORCE_DARK
        else:
            color_scheme = Adw.ColorScheme.DEFAULT
        Adw.StyleManager.get_default().set_color_scheme(color_scheme)

    def load_css(self):
        provider = Gtk.CssProvider()
        provider.load_from_resource(CSS_RESOURCE_PATH)
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(),
            provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
        )


def main(version=""):
    app = CadenceApp(version=version or "0.0.0")
    return app.run(sys.argv)
