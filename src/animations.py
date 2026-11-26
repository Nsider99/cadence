"""Replay one-shot CSS animations.

GTK only runs a CSS animation when the class that declares it is added, so
replaying it means removing and re-adding the class in separate frames.
"""

from gi.repository import GLib

# Must stay above the longest animation duration in style.css.
CLEAR_AFTER_MS = 150

# Live source IDs per (widget, css_class), as {"idle": id, "timeout": id}.
# A callback zeroes its own slot just before returning SOURCE_REMOVE: GLib has
# already dropped that source by the time it returns, and calling
# GLib.source_remove() on it again logs "Source ID N was not found when
# attempting to remove it" (which is what tapping really fast used to do).
_pending = {}


def replay(widget, css_class, clear_after_ms=CLEAR_AFTER_MS):
    """Restart the animation tied to `css_class` and clear it when finished."""
    key = (widget, css_class)
    previous = _pending.pop(key, None)
    if previous is not None:
        _cancel(previous)

    state = {"idle": 0, "timeout": 0}

    def add_class():
        # Schedule the cleanup first, then re-add the class so the animation
        # starts from the beginning even on rapid updates.
        state["idle"] = 0
        state["timeout"] = GLib.timeout_add(clear_after_ms, clear_class)
        widget.add_css_class(css_class)
        return GLib.SOURCE_REMOVE

    def clear_class():
        state["timeout"] = 0
        if _pending.get(key) is state:
            _pending.pop(key)
        widget.remove_css_class(css_class)
        return GLib.SOURCE_REMOVE

    widget.remove_css_class(css_class)
    state["idle"] = GLib.idle_add(add_class)
    _pending[key] = state


def _cancel(state):
    """Remove the steps of a replay that are still scheduled.

    Only sources whose IDs are still stored in `state` are removed; the ones
    that already ran have zeroed their slot and are gone from GLib's side.
    """
    for slot in ("idle", "timeout"):
        source_id = state[slot]
        if source_id:
            state[slot] = 0
            GLib.source_remove(source_id)

