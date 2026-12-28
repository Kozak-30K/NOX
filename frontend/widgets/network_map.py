from PySide6.QtCore import Qt, QTimer, QRectF, QPointF
from PySide6.QtGui import QPainter, QPainterPath, QPen, QColor
from PySide6.QtWidgets import QWidget


class NetworkMap(QWidget):
    """This PC -> interfaces -> unicast neighbours. Moving lines mark links that are up."""

    def __init__(self):
        super().__init__()
        self.interfaces, self.devices, self.step = [], [], 0
        self.timer = QTimer(self, interval=60)
        self.timer.timeout.connect(self._tick)
        self.timer.start()

    def set_data(self, interfaces, devices):
        self.interfaces, self.devices = interfaces, devices
        self.setMinimumHeight(max(len(interfaces), len(devices), 3) * 62 + 20)
        self.update()

    def _tick(self):
        self.step = (self.step + 1) % 14000
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        box = min(190, w / 3 - 25)
        xs = (box / 2 + 2, w / 2, w - box / 2 - 2)

        def y(i, n):
            return h / 2 + (i - (n - 1) / 2) * 62

        def link(a, b, up):
            path = QPainterPath(a)
            mid = (a.x() + b.x()) / 2
            path.cubicTo(mid, a.y(), mid, b.y(), b.x(), b.y())
            pen = QPen(QColor("#A78BFA" if up else "#3F3F46"), 2)
            if up:
                pen.setDashPattern([3, 4])
                pen.setDashOffset(-(self.step % 14) / 2)
            p.strokePath(path, pen)
            if up:  # dot travelling along the link
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor("#E3D2FF"))
                p.drawEllipse(path.pointAtPercent((self.step % 35) / 35), 4, 4)

        def node(x, cy, title, sub, up=True):
            r = QRectF(x - box / 2, cy - 24, box, 48)
            p.setBrush(QColor("#1F1830"))
            p.setPen(QPen(QColor("#A78BFA" if up else "#3F3F46"), 1))
            p.drawRoundedRect(r, 10, 10)
            for text, rect, color in ((title, r.adjusted(6, 4, -6, -22), "#FFFFFF"),
                                      (sub, r.adjusted(6, 24, -6, -4), "#A1A1AA")):
                p.setPen(QColor(color))
                text = p.fontMetrics().elidedText(str(text), Qt.TextElideMode.ElideRight, int(rect.width()))
                p.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)

        n, m = len(self.interfaces), len(self.devices)
        state = {}
        for i, item in enumerate(self.interfaces):
            up = item["state"] == "Up"
            state[item["alias"]] = (i, up)
            link(QPointF(xs[0] + box / 2, h / 2), QPointF(xs[1] - box / 2, y(i, n)), up)
        for k, dev in enumerate(self.devices):
            if dev["interface"] in state:
                i, up = state[dev["interface"]]
                link(QPointF(xs[1] + box / 2, y(i, n)), QPointF(xs[2] - box / 2, y(k, m)), up)
        # Breathing glow behind "This PC".
        glow = abs((self.step % 40) - 20) / 20
        p.setPen(Qt.PenStyle.NoPen)
        for spread in (12, 8, 4):
            p.setBrush(QColor(167, 139, 250, int(15 + 30 * glow)))
            p.drawRoundedRect(QRectF(xs[0] - box / 2 - spread, h / 2 - 24 - spread,
                                     box + 2 * spread, 48 + 2 * spread), 10 + spread, 10 + spread)
        node(xs[0], h / 2, "This PC", f"{sum(u for _, u in state.values())} active links")
        for i, item in enumerate(self.interfaces):
            node(xs[1], y(i, n), item["alias"], item["state"], item["state"] == "Up")
        for k, dev in enumerate(self.devices):
            node(xs[2], y(k, m), dev.get("name", "Device"), dev["ip"])
