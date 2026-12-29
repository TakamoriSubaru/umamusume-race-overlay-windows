"""The frame of the app window: the sidebar with the pages, and the live preview of the tower."""

import os

from PyQt6.QtCore import QRectF, QSize, Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QPainter, QPainterPath, QPixmap
from PyQt6.QtWidgets import (QAbstractButton, QFrame, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QStackedWidget,
                             QVBoxLayout, QWidget)

from . import broadcast
from .constants import APP_VERSION, FOOT_PAD, PLATFORM, SCRIPT_DIR
from .pointsui import paint_icon
from .theme import THEME

ICONS = {"Home": "home", "Data": "sheet", "Look": "sliders", "People": "person", "Scoring System": "cup",
         "Draft": "team", "Help": "help"}
HINTS = {"Home": "Start here: status, version and what to do next", "Data": "Spreadsheets of skills and races",
         "Look": "Colours, tower and boards", "People": "Pictures for your players and umas",
         "Scoring System": "Points, standings and your Google Sheet", "Draft": "Team match: two teams, one score",
         "Help": "Checks and the log"}


def page_name(text):
    return text.replace(" (WIP)", "")


class NavButton(QAbstractButton):
    def __init__(self, text):
        super().__init__()
        self.setText(text)
        self.setCheckable(True)
        self.setAutoExclusive(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def sizeHint(self):
        return QSize(180, 40)

    def enterEvent(self, ev):
        self.update()
        super().enterEvent(ev)

    def leaveEvent(self, ev):
        self.update()
        super().leaveEvent(ev)

    def paintEvent(self, _ev):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        on, over = self.isChecked(), self.underMouse() or self.hasFocus()
        r = QRectF(self.rect()).adjusted(0, 1, 0, -1)
        if on or over:
            path = QPainterPath()
            path.addRoundedRect(r, 8, 8)
            p.fillPath(path, QColor(THEME["card2"] if on else THEME["card"]))
        if on:
            bar = QPainterPath()
            bar.addRoundedRect(QRectF(0, r.top() + 9, 3.5, r.height() - 18), 1.7, 1.7)
            p.fillPath(bar, QColor(THEME["pink"]))
        col = THEME["pink"] if on else THEME["sub"]
        paint_icon(p, ICONS.get(page_name(self.text()), "screen"), QRectF(14, r.center().y() - 10, 20, 20), col, col)
        f = QFont(self.font())
        f.setPixelSize(14)
        f.setBold(on)
        p.setFont(f)
        p.setPen(QColor(THEME["text"] if on or over else THEME["sub"]))
        p.drawText(QRectF(46, r.top(), r.width() - 50, r.height()), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                   self.text())


class SidePages(QWidget):
    """Pages with a sidebar. It has the same functions as a QTabWidget, so the rest of the window need not know."""
    currentChanged = pyqtSignal(int)

    def __init__(self, on_quit):
        super().__init__()
        self.buttons = []
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)
        side = QFrame()
        side.setObjectName("sidebar")
        side.setFixedWidth(204)
        v = QVBoxLayout(side)
        v.setContentsMargins(12, 16, 12, 12)
        v.setSpacing(2)
        top = QHBoxLayout()
        top.setSpacing(10)
        icon = QPixmap(os.path.join(SCRIPT_DIR, "icon.png"))
        if not icon.isNull():
            pic = QLabel()
            pic.setPixmap(icon.scaled(38, 38, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
            top.addWidget(pic)
        name = QLabel("Race Overlay")
        f = QFont(broadcast.font_family() or self.font().family())
        f.setBold(True)
        name.setFont(f)
        name.setStyleSheet("font-family:'%s'; font-size:22px; font-weight:700;" % f.family())
        top.addWidget(name, 1)
        v.addLayout(top)
        v.addSpacing(16)
        self.nav = QVBoxLayout()
        self.nav.setSpacing(2)
        v.addLayout(self.nav)
        v.addStretch(1)
        self.lbl_status = QLabel()
        self.lbl_status.setWordWrap(True)
        self.lbl_status.setStyleSheet("font-size:12px; padding:2px 6px;")
        v.addWidget(self.lbl_status)
        ver = QLabel("Version %s for %s" % (APP_VERSION, PLATFORM))
        ver.setStyleSheet("color:%s; font-size:11px; padding:0 6px 6px 6px;" % THEME["sub"])
        v.addWidget(ver)
        quit_btn = QPushButton("Quit")
        quit_btn.setObjectName("quiet")
        quit_btn.setToolTip("Closes the whole program. Closing only this window keeps the overlay running.")
        quit_btn.clicked.connect(on_quit)
        v.addWidget(quit_btn)
        row.addWidget(side)
        body = QVBoxLayout()
        body.setContentsMargins(22, 16, 20, 16)
        body.setSpacing(2)
        self.lbl_title = QLabel()
        self.lbl_title.setStyleSheet("font-size:22px; font-weight:800;")
        self.lbl_hint = QLabel()
        self.lbl_hint.setStyleSheet("color:%s;" % THEME["sub"])
        body.addWidget(self.lbl_title)
        body.addWidget(self.lbl_hint)
        body.addSpacing(10)
        self.stack = QStackedWidget()
        self.stack.setMinimumWidth(320)
        body.addWidget(self.stack, 1)
        row.addLayout(body, 1)

    def set_status(self, color, text):
        self.lbl_status.setText('<span style="color:%s">&#9679;</span> %s' % (color, text))

    def addTab(self, widget, text):
        i = self.stack.addWidget(widget)
        b = NavButton(text)
        b.clicked.connect(lambda _c=False, i=i: self.setCurrentIndex(i))
        self.buttons.append(b)
        self.nav.addWidget(b)
        if i == 0:
            self.setCurrentIndex(0)
        return i

    def count(self):
        return self.stack.count()

    def tabText(self, i):
        return self.buttons[i].text()

    def setTabVisible(self, i, on):
        self.buttons[i].setVisible(on)

    def isTabVisible(self, i):
        return not self.buttons[i].isHidden()

    def currentIndex(self):
        return self.stack.currentIndex()

    def currentWidget(self):
        return self.stack.currentWidget()

    def setCurrentIndex(self, i):
        if not 0 <= i < len(self.buttons):
            return
        self.stack.setCurrentIndex(i)
        self.buttons[i].setChecked(True)
        name = page_name(self.tabText(i))
        self.lbl_title.setText(name)
        self.lbl_hint.setText(HINTS.get(name, ""))
        self.currentChanged.emit(i)


class TowerPreview(QWidget):
    """The tower as it looks with the settings of this moment, with a made-up race. The real overlay draws it, so it is
    always right; what the overlay knows about a real race is put back straight after drawing."""

    STATE = ("horses", "times", "frames", "results", "course_shape", "course_data", "course_info", "race_total",
             "lead_dist", "terrain_text", "clock_text", "clock_active", "_gaps_at")
    AT = 26.0                   # the second of the race that is shown

    def __init__(self, ov):
        super().__init__()
        self.ov = ov
        self.seen = None
        self.setMinimumWidth(200)
        self.setFixedHeight(360)
        sim, payload, rmap, _fins = ov.build_preview_race()
        self.mine = {"horses": ov.build_horses(payload, rmap), "times": sim["times"], "frames": sim["frames"],
                     "results": sim["results"], "course_shape": payload["courseShape"], "course_data": payload["courseData"],
                     "course_info": payload["courseInfo"], "race_total": 0.0, "lead_dist": 0.0, "terrain_text": "",
                     "clock_text": "", "clock_active": False, "_gaps_at": -1.0}
        self.with_race(lambda: ov.compute(self.AT))
        self.timer = QTimer(self)               # looks four times a second whether a setting or a picture changed
        self.timer.timeout.connect(self.check)
        self.timer.start(250)

    def with_race(self, fn):
        ov = self.ov
        real = {k: getattr(ov, k) for k in self.STATE}
        try:
            for k, v in self.mine.items():
                setattr(ov, k, v)
            return fn()
        finally:
            self.mine = {k: getattr(ov, k) for k in self.STATE}
            for k, v in real.items():
                setattr(ov, k, v)

    def check(self):
        now = (self.ov._look_rev, sum(1 for v in self.ov.pix.values() if v))
        if self.isVisible() and now != self.seen:
            self.seen = now
            self.fit()
            self.update()

    def fit(self):
        """As tall as the tower is: fewer rows or the small tower make it shorter."""
        ov = self.ov
        rows = self.with_race(ov.visible_rows)
        self.setFixedHeight(min(560, int(round((ov.hh + rows * ov.rh + FOOT_PAD) * self.width() / float(ov.bw)))))

    def resizeEvent(self, ev):
        super().resizeEvent(ev)
        self.seen = None

    def paintEvent(self, _ev):
        p = QPainter(self)
        p.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.TextAntialiasing
                         | QPainter.RenderHint.SmoothPixmapTransform)
        self.with_race(lambda: self.draw(p))
        p.end()

    def draw(self, p):
        ov = self.ov
        ov._gaps_at = -1.0
        ov.compute(self.AT)
        rows = ov.visible_rows()
        w, h = float(ov.bw), float(ov.hh + rows * ov.rh + FOOT_PAD)
        k = min(self.width() / w, self.height() / h)
        p.translate((self.width() - w * k) / 2.0, 0)
        p.scale(k, k)
        frame = QPainterPath()
        frame.addRoundedRect(QRectF(0, 0, w, h), 6, 6)
        p.setClipPath(frame)
        p.fillPath(frame, QColor(ov.s["bg"]))
        ov.draw_top(p, w)
        for horse in ov.horses:
            if not horse.hidden and horse.rank < rows:
                ov._role = "row"
                p.save()
                ov.draw_row_inner(p, horse, w, ov.hh + horse.rank * ov.rh)
                p.restore()
                ov._role = ""


def preview_card(ov):
    """The preview with a title, for the right side of a page."""
    card = QFrame()
    card.setObjectName("card")
    card.setFixedWidth(270)
    v = QVBoxLayout(card)
    v.setContentsMargins(12, 10, 12, 12)
    v.setSpacing(8)
    t = QLabel("Preview")
    t.setToolTip("The tower with your settings and a made-up race.")
    t.setStyleSheet("font-weight:700;")
    v.addWidget(t)
    v.addWidget(TowerPreview(ov))
    v.addStretch(1)
    card.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Maximum)
    return card
