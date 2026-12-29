"""Look of the settings window."""

import os
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PyQt6.QtWidgets import QWidget

from . import broadcast
from .constants import SCRIPT_DIR


THEME = {"bg": "#101119", "card": "#191b26", "card2": "#232634", "line": "#2d3142", "input": "#0c0d14",
         "text": "#f3f4f8", "sub": "#9ba1b5", "pink": "#ff6fae", "pink2": "#ff9a6f", "yellow": "#ffd24a",
         "mint": "#5de6c2", "violet": "#b56cff", "sky": "#6cb8ff"}


def make_check_icon():
    """Draws the little white tick for the check boxes and returns its file path ('' if it fails)."""
    try:
        import tempfile
        path = os.path.join(tempfile.gettempdir(), "race-overlay-native-check.png")
        pm = QPixmap(20, 20)
        pm.fill(Qt.GlobalColor.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(QColor("#2a1020"), 2.8)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        p.setPen(pen)
        p.drawPolyline([QPointF(5, 10.5), QPointF(8.5, 14), QPointF(15, 6.5)])
        p.end()
        return path if pm.save(path, "PNG") else ""
    except Exception:
        return ""


def build_theme_qss():
    t = THEME
    check = make_check_icon()
    check_rule = ("image: url(%s);" % check.replace("\\", "/")) if check else ""
    grad = t["pink"]
    return """
QDialog, QMessageBox, QInputDialog, QFileDialog, QColorDialog { background: %(bg)s; }
QWidget { color: %(text)s; font-size: 13px; }
QToolTip { background: %(card2)s; color: %(text)s; border: 1px solid %(pink)s; padding: 4px; }
QLabel { background: transparent; }
QFrame#sidebar { background: #0b0c12; border: none; border-right: 1px solid %(line)s; }
QFrame#card { background: %(card)s; border: 1px solid %(line)s; border-radius: 10px; }
QPushButton#quiet { background: transparent; border: 1px solid %(line)s; color: %(sub)s; padding: 6px; }
QPushButton#quiet:hover { color: #ffc2dc; border-color: %(pink)s; }
QScrollArea { background: transparent; border: none; }
QScrollArea > QWidget > QWidget { background: transparent; }
QTabWidget::pane { border: none; border-top: 1px solid %(line)s; background: transparent; top: -5px; padding-top: 6px; }
QTabBar { background: transparent; }
QTabBar::tab { background: transparent; color: %(sub)s; padding: 7px 11px; margin: 0 2px 4px 0;
               border: none; border-bottom: 3px solid transparent; font-weight: 700; font-size: 13px; }
QTabBar::tab:hover:!selected { color: #ffffff; border-bottom-color: %(line)s; }
QTabBar::tab:selected { color: #ffffff; border-bottom-color: %(pink)s; }
QGroupBox { background: %(card)s; border: 1px solid %(line)s; border-radius: 10px; margin-top: 26px;
            padding: 10px 12px 12px 12px; font-weight: 600; }
QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top left; left: 2px; padding: 3px 4px;
                   background: transparent; color: #ffffff; font-weight: 800; }
QPushButton { background: %(card2)s; border: 1px solid #3a3f54; border-radius: 8px; padding: 8px 16px;
              font-weight: 700; }
QPushButton:hover { background: #2d3144; border-color: %(pink)s; }
QPushButton:pressed { background: %(pink)s; color: #2a1020; }
QPushButton:disabled { color: #6b7085; background: %(card)s; border-color: %(line)s; }
QPushButton#primary { background: %(grad)s; color: #2a1020; border: none; }
QPushButton#primary:hover { background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #ff86bd, stop:1 #ff86bd); }
QPushButton#fold { text-align: left; background: transparent; border: none; color: #ffffff;
                   font-weight: 700; padding: 8px 4px; }
QPushButton#fold:hover { color: %(pink)s; }
QPushButton#danger { background: #3a1f33; border-color: #7a3a63; color: #ffc2dc; }
QPushButton#danger:hover { background: #5a2850; border-color: %(pink)s; }
QLineEdit, QComboBox, QFontComboBox, QSpinBox, QDoubleSpinBox { background: %(input)s; border: 1px solid #3a3f54; border-radius: 10px;
                                      padding: 6px 10px; selection-background-color: %(pink)s;
                                      selection-color: #2a1020; }
QLineEdit:focus, QComboBox:focus { border-color: %(pink)s; }
QLineEdit:read-only { color: %(sub)s; }
QComboBox::drop-down { border: none; width: 28px; }
QComboBox::down-arrow { width: 10px; height: 10px; }
QComboBox QAbstractItemView { background: %(card)s; border: 1px solid #3a3f54; outline: 0;
                              selection-background-color: %(pink)s; selection-color: #2a1020; }
QCheckBox { spacing: 10px; background: transparent; }
QCheckBox::indicator { width: 20px; height: 20px; border-radius: 7px; border: 2px solid #4a5068;
                       background: %(input)s; }
QCheckBox::indicator:hover { border-color: %(pink)s; }
QCheckBox::indicator:checked { background: %(mint)s; border-color: %(mint)s; %(check)s }
QSlider::groove:horizontal { height: 8px; background: %(input)s; border: 1px solid %(line)s; border-radius: 5px; }
QSlider::sub-page:horizontal { background: %(grad)s; border-radius: 5px; }
QSlider::handle:horizontal { background: #ffffff; border: 3px solid %(pink)s; width: 14px; height: 14px;
                             margin: -8px 0; border-radius: 10px; }
QPlainTextEdit { background: %(input)s; border: 1px solid %(line)s; border-radius: 12px; padding: 6px;
                 font-family: monospace; font-size: 11px; selection-background-color: rgba(255,111,174,95); }
QTableWidget { background: %(input)s; alternate-background-color: #11121b; border: 1px solid %(line)s;
               border-radius: 12px; gridline-color: transparent;
               selection-background-color: rgba(255,111,174,95); selection-color: #ffffff; outline: 0; }
QTableWidget::item { padding: 5px; }
QHeaderView::section { background: %(card2)s; color: %(sub)s; border: none; padding: 8px; font-weight: 700; }
QTableCornerButton::section { background: %(card2)s; border: none; }
QTreeView, QListView { background: %(input)s; border: 1px solid %(line)s; border-radius: 8px; outline: 0;
                       selection-background-color: rgba(255,111,174,95); }
QScrollBar:vertical { background: transparent; width: 12px; margin: 2px; }
QScrollBar::handle:vertical { background: #3a3f54; border-radius: 4px; min-height: 30px; }
QScrollBar::handle:vertical:hover { background: %(pink)s; }
QScrollBar:horizontal { background: transparent; height: 12px; margin: 2px; }
QScrollBar::handle:horizontal { background: #3a3f54; border-radius: 4px; min-width: 30px; }
QScrollBar::handle:horizontal:hover { background: %(pink)s; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
""" % dict(t, grad=grad, check=check_rule)


class Banner(QWidget):
    """The title strip at the top of the Settings window: the program's icon, its name in the font of the boards and
    slanted bars like the ones on the boards."""

    def __init__(self, title, subtitle):
        super().__init__()
        self.title, self.subtitle = title, subtitle
        self.setFixedHeight(76)
        icon = QPixmap(os.path.join(SCRIPT_DIR, "icon.png"))
        self.icon = None if icon.isNull() else icon.scaled(
            104, 104, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)

    def paintEvent(self, _ev):
        t = THEME
        p = QPainter(self)
        p.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
        w, h = float(self.width()), float(self.height())
        path = QPainterPath()
        path.addRoundedRect(QRectF(0, 0, w, h), 10, 10)
        p.fillPath(path, QColor(t["card"]))
        p.setClipPath(path)
        for i, (bar, alpha) in enumerate(((64, 255), (26, 150), (14, 80), (7, 40))):
            c = QColor(t["pink"])
            c.setAlpha(alpha)
            x = w - 50 - i * 26 - sum((0, 6, 12, 7)[:i + 1])
            p.fillPath(broadcast.slanted(QRectF(x, 0, bar, h), 26), c)
        x = 18.0
        if self.icon is not None:
            p.drawPixmap(QRectF(14, 12, 52, 52), self.icon, QRectF(self.icon.rect()))
            x = 80.0
        f = QFont(broadcast.font_family() or self.font().family())
        f.setPixelSize(29)
        f.setBold(True)
        p.setFont(f)
        p.setPen(QColor("#ffffff"))
        left = Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft
        p.drawText(QRectF(x, 10, w - x - 190, 34), left, self.title)
        f = QFont(self.font())
        f.setPixelSize(12)
        p.setFont(f)
        p.setPen(QColor(t["sub"]))
        p.drawText(QRectF(x, 43, w - x - 190, 20), left, self.subtitle)
        p.end()
