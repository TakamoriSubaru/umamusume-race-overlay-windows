"""The "Broadcast" look: the drawing pieces that the tower and the boards share (slanted place blocks, fading rows,
steady numbers, the race progress line) and the font that belongs to it."""

import os

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QBrush, QColor, QFontDatabase, QFontMetricsF, QLinearGradient, QPainterPath

from .constants import PACKAGE_DIR

SLANT = 5.0                 # how far the top of a slanted block leans to the right
PHASES = (1 / 6.0, 2 / 3.0, 5 / 6.0)        # where the race goes from early to mid to late to the last spurt
_family = None


def font_family():
    """The name of the built-in font, or "" when its files are missing (then the normal font is used)."""
    global _family
    if _family is None:
        _family = ""
        folder = os.path.join(PACKAGE_DIR, "fonts")
        for name in ("BarlowSemiCondensed-Regular.ttf", "BarlowSemiCondensed-Bold.ttf"):
            n = QFontDatabase.addApplicationFont(os.path.join(folder, name))
            if n >= 0:
                _family = (QFontDatabase.applicationFontFamilies(n) or [""])[0] or _family
    return _family


def fade(color, a0, a1, x0, x1):
    """A brush that goes from one strength of a colour to another, from left to right."""
    g = QLinearGradient(x0, 0, x1, 0)
    c0, c1 = QColor(color), QColor(color)
    c0.setAlpha(a0)
    c1.setAlpha(a1)
    g.setColorAt(0.0, c0)
    g.setColorAt(1.0, c1)
    return QBrush(g)


def slanted(rect, lean=SLANT):
    path = QPainterPath()
    path.moveTo(rect.left() + lean, rect.top())
    path.lineTo(rect.right() + lean, rect.top())
    path.lineTo(rect.right(), rect.bottom())
    path.lineTo(rect.left(), rect.bottom())
    path.closeSubpath()
    return path


def text_on(color):
    """Dark or white, whichever is easier to read on this colour."""
    c = QColor(color)
    return QColor("#14141c") if c.red() * 0.299 + c.green() * 0.587 + c.blue() * 0.114 > 140 else QColor("#ffffff")


def draw_row(p, rect, tc, lead=None):
    """What is behind a row: a strip that fades out to the right; the leader's has the accent colour in it."""
    path = QPainterPath()
    path.addRoundedRect(rect, 3, 3)
    p.fillPath(path, fade(tc, 34, 10, rect.left(), rect.right()))
    if lead is not None:
        p.fillPath(path, fade(lead, 95, 0, rect.left(), rect.left() + rect.width() * 0.8))


def draw_place(p, rect, place, font, tc, podium=None):
    """The place number in a slanted block: filled for the podium, quiet for everybody else."""
    path = slanted(rect)
    if podium is not None:
        p.fillPath(path, QColor(podium))
        p.setPen(text_on(podium))
    else:
        quiet = QColor(tc)
        quiet.setAlpha(26)
        p.fillPath(path, quiet)
        p.setPen(tc)
    p.setFont(font)
    p.drawText(rect.translated(SLANT / 2.0, 0), Qt.AlignmentFlag.AlignCenter, str(place))


def draw_number(p, rect, text, font):
    """Right-aligned text in which every digit is equally wide, so a running clock does not shake."""
    fm = QFontMetricsF(font)
    digit = max(fm.horizontalAdvance(d) for d in "0123456789")
    widths = [digit if ch.isdigit() else fm.horizontalAdvance(ch) for ch in text]
    p.setFont(font)
    x = rect.right() - sum(widths)
    for ch, w in zip(text, widths):
        p.drawText(QRectF(x - 2, rect.top(), w + 4, rect.height()), Qt.AlignmentFlag.AlignCenter, ch)
        x += w


def draw_progress(p, x, y, w, part, tc, ac):
    """The race as a line: how far the leader is, with a gap where a new phase starts."""
    h, track = 3.0, QColor(tc)
    track.setAlpha(40)
    part = max(0.0, min(1.0, part))
    edges = (0.0,) + PHASES + (1.0,)
    for a, b in zip(edges, edges[1:]):
        x0, x1 = x + a * w + (1.0 if a else 0.0), x + b * w - (1.0 if b < 1.0 else 0.0)
        p.fillRect(QRectF(x0, y, x1 - x0, h), track)
        done = min(x1, x + part * w)
        if done > x0:
            p.fillRect(QRectF(x0, y, done - x0, h), QColor(ac))
    if 0.0 < part < 1.0:
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(ac))
        p.drawEllipse(QPointF(x + part * w, y + h / 2.0), 3.2, 3.2)


def draw_title(p, lw, height, text, font, tc, ac, left):
    """The title strip of a board: slanted accent bars, then the title."""
    for i, alpha in enumerate((255, 120, 50)):
        c = QColor(ac)
        c.setAlpha(alpha)
        p.fillPath(slanted(QRectF(lw - 30 - i * 11, 14, 6, height - 31), 8), c)
    p.setFont(font)
    p.setPen(tc)
    p.drawText(QRectF(left, 0, lw - left - 66, height - 3), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, text)
