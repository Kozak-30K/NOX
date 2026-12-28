from PySide6.QtCore import Qt, QTimer, QRectF, QVariantAnimation, QPoint, Signal
from PySide6.QtGui import QPainter, QColor, QPen, QLinearGradient, QPainterPath
from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel


class StatCard(QFrame):
    """Summary card: counts up, sweeps with light, lifts on hover, opens a page."""

    clicked = Signal()

    def __init__(self, title):
        super().__init__(objectName="stat_card")
        self.setMinimumHeight(130)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        layout = QVBoxLayout(self)
        self.value_label = QLabel("—", objectName="stat_value")
        self.note = QLabel("", objectName="stat_title")
        for label in (QLabel(title), self.value_label, self.note):
            layout.addWidget(label, alignment=Qt.AlignmentFlag.AlignCenter)
        self.sweep, self.base = 0, None
        QTimer(self, interval=40, timeout=self._tick).start()

    def set_value(self, value, note=""):
        self.note.setText(note)
        self.animation = QVariantAnimation(self, startValue=0, endValue=value, duration=900)
        self.animation.valueChanged.connect(lambda v: self.value_label.setText(str(v)))
        self.animation.start()

    def enterEvent(self, event):
        self.base = self.pos()
        self.move(self.base - QPoint(0, 4))

    def leaveEvent(self, event):
        if self.base is not None:
            self.move(self.base)

    def mousePressEvent(self, event):
        self.clicked.emit()

    def _tick(self):
        self.sweep = (self.sweep + 1) % 100
        self.update()

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(self.rect()), 12, 12)
        p.setClipPath(clip)
        if self.sweep < 50:
            x = -self.width() + self.sweep / 50 * 2 * self.width()
            light = QLinearGradient(x, 0, x + self.width() * 0.6, self.height() * 0.6)
            for stop, alpha in ((0, 0), (0.5, 50), (1, 0)):
                light.setColorAt(stop, QColor(181, 139, 255, alpha))
            p.fillRect(self.rect(), light)
        if self.underMouse():
            p.setPen(QPen(QColor("#B58BFF"), 3))
            p.drawPath(clip)
