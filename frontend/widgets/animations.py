from PySide6.QtCore import Qt, QTimer, QRectF, QPointF
from PySide6.QtGui import QPainter, QPen, QColor, QLinearGradient, QBrush, QGradient
from PySide6.QtWidgets import QLabel, QWidget


class ShimmerLabel(QLabel):
    """Heading with a purple light moving across the text."""

    def __init__(self, text):
        super().__init__(text)
        self.position = 0
        QTimer(self, interval=40, timeout=self._tick).start()

    def _tick(self):
        self.position = (self.position + 4) % 500
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        gradient = QLinearGradient(self.position, 0, self.position + 250, 0)
        for stop, color in ((0, "#FFFFFF"), (0.5, "#A78BFA"), (1, "#FFFFFF")):
            gradient.setColorAt(stop, QColor(color))
        gradient.setSpread(QGradient.Spread.RepeatSpread)
        p.setPen(QPen(QBrush(gradient), 1))
        p.drawText(self.rect(), self.alignment(), self.text())


class FlowPanel(QWidget):
    """Collected -> Processed -> Displayed, with moving connectors."""

    def __init__(self):
        super().__init__()
        self.steps, self.offset = [], 0
        self.setFixedHeight(220)
        QTimer(self, interval=60, timeout=self._tick).start()

    def set_steps(self, steps):
        self.steps = steps
        self.update()

    def _tick(self):
        self.offset = (self.offset + 1) % 12
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        if not self.steps:
            p.setPen(QColor("#A1A1AA"))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter,
                       "No snapshot loaded.\nCheck output/processed_output.json")
            return
        for i, (title, detail) in enumerate(self.steps):
            box = QRectF(6, i * 80 + 2, self.width() - 12, 48)
            p.setPen(QPen(QColor("#3B2A63"), 1))
            p.setBrush(QColor("#1F1830"))
            p.drawRoundedRect(box, 9, 9)
            p.setPen(QColor("#FFFFFF"))
            p.drawText(box.adjusted(0, 6, 0, -22), Qt.AlignmentFlag.AlignCenter, title)
            p.setPen(QColor("#A1A1AA"))
            p.drawText(box.adjusted(0, 24, 0, -4), Qt.AlignmentFlag.AlignCenter, detail)
            if i < len(self.steps) - 1:
                pen = QPen(QColor("#A78BFA"), 2)
                pen.setDashPattern([3, 3])
                pen.setDashOffset(-self.offset / 2)
                p.setPen(pen)
                x = self.width() / 2
                p.drawLine(QPointF(x, box.bottom() + 2), QPointF(x, box.bottom() + 30))


from PySide6.QtCore import QPropertyAnimation, QSequentialAnimationGroup, QPoint, QEasingCurve
from PySide6.QtGui import QRadialGradient
from PySide6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QGridLayout


class Background(QWidget):
    """Dark background with a soft purple glow in the top right."""

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#09070E"))
        glow = QRadialGradient(self.width() * 0.85, 0, self.width() * 0.55)
        glow.setColorAt(0, QColor("#2B1650"))
        glow.setColorAt(1, QColor(43, 22, 80, 0))
        p.fillRect(self.rect(), glow)


class Tag(QLabel):
    """Status pill; pulses when the status is good."""

    def __init__(self, text, on=True):
        super().__init__(str(text))
        self.on, self.step = on, 0
        self.setMinimumSize(self.fontMetrics().horizontalAdvance(str(text)) + 34, 30)
        if on:
            QTimer(self, interval=60, timeout=self._tick).start()

    def _tick(self):
        self.step = (self.step + 1) % 30
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w = self.fontMetrics().horizontalAdvance(self.text()) + 18
        pill = QRectF(8, (self.height() - 20) / 2, w, 20)
        p.setPen(Qt.PenStyle.NoPen)
        if self.on:
            s = self.step / 30 * 7
            p.setBrush(QColor(181, 139, 255, int(120 * (1 - self.step / 30))))
            p.drawRoundedRect(pill.adjusted(-s, -s, s, s), 10 + s, 10 + s)
        p.setBrush(QColor("#2A1E42" if self.on else "#26232C"))
        p.drawRoundedRect(pill, 10, 10)
        p.setPen(QColor("#D6BBFF" if self.on else "#9C95B0"))
        p.drawText(pill, Qt.AlignmentFlag.AlignCenter, self.text())


class Grid(QWidget):
    """Equal columns; fewer columns when the window is narrow."""

    def __init__(self, min_width, max_columns):
        super().__init__()
        self.min_width, self.max_columns, self.items = min_width, max_columns, []; self.columns = 0
        self.grid = QGridLayout(self)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(12)

    def set_items(self, items):
        for old in self.items:
            old.deleteLater()
        self.items = items
        self.columns = 0
        self._arrange()

    def _arrange(self):
        columns = max(1, min(self.max_columns, self.width() // self.min_width))
        if columns == 3 and self.max_columns == 4:
            columns = 2
        if columns == self.columns:
            return
        self.columns = columns
        for i, item in enumerate(self.items):
            self.grid.addWidget(item, i // columns, i % columns)
        for c in range(self.max_columns):
            self.grid.setColumnStretch(c, 1 if c < columns else 0)

    def resizeEvent(self, event):
        self._arrange()


def info_card(title, status, on, rows):
    card = QFrame(objectName="panel")
    layout = QVBoxLayout(card)
    head = QHBoxLayout()
    head.addWidget(QLabel(title, objectName="section_heading"))
    head.addStretch()
    head.addWidget(Tag(status, on))
    layout.addLayout(head)
    for name, value in rows:
        row = QHBoxLayout()
        row.addWidget(QLabel(name, objectName="overview_label"), alignment=Qt.AlignmentFlag.AlignTop)
        text = QLabel(str(value) if value not in (None, "") else "—", wordWrap=True,
                      alignment=Qt.AlignmentFlag.AlignRight)
        row.addWidget(text, stretch=1)
        layout.addLayout(row)
    layout.addStretch()
    return card


def slide_in(widgets):
    """Cards rise into place one after another."""
    for i, widget in enumerate(widgets):
        end = widget.pos()
        start = end + QPoint(0, 18)
        group = QSequentialAnimationGroup(widget)
        group.addPause(i * 100)
        group.addAnimation(QPropertyAnimation(widget, b"pos", duration=500, startValue=start,
                                              endValue=end, easingCurve=QEasingCurve.Type.OutCubic))
        widget.move(start)
        group.start()
