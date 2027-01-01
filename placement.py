"""Desktop coordinates are in Qt logical pixels, including on mixed-DPI desktops."""
from PyQt6.QtCore import QPoint


def bounds(area, scale):
    # The transparent widget is much bigger than the visible companion.
    # Leave room for wings, hats and a small gap above the taskbar.
    size = max(2, min(4, round(scale)))
    horizontal = min(20 * size + 8, (area.width() - 1) // 2)
    above = min(27 * size + 8, (area.height() - 1) // 2)
    below = min(17 * size + 8, (area.height() - 1) // 2)
    return area.adjusted(horizontal, above, -horizontal, -below)


def constrain(point, area, scale):
    safe = bounds(area, scale)
    return QPoint(max(safe.left(), min(point.x(), safe.right())),
                  max(safe.top(), min(point.y(), safe.bottom())))


def remember(point, screen, scale):
    safe = bounds(screen.availableGeometry(), scale)
    return {
        "display": screen.name(),
        "x": (point.x() - safe.left()) / max(1, safe.width() - 1),
        "y": (point.y() - safe.top()) / max(1, safe.height() - 1),
    }


def restore(saved, screens, primary, scale):
    if not isinstance(saved, dict) or not all(
            type(saved.get(k)) in (float, int) and 0 <= saved[k] <= 1 for k in ("x", "y")):
        saved = {"x": 1, "y": 1}
    screen = next((s for s in screens if s.name() == saved.get("display")), primary)
    safe = bounds(screen.availableGeometry(), scale)
    return QPoint(safe.left() + round(saved["x"] * (safe.width() - 1)),
                  safe.top() + round(saved["y"] * (safe.height() - 1)))
