

from pathlib import Path

from PySide6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QLabel
)

from PySide6.QtCore import Qt, QByteArray, QSize
from PySide6.QtGui import QPixmap, QPainter
from PySide6.QtSvg import QSvgRenderer


# ============================================================
# 1. MAJOR SECTION: STAT CARD
# ============================================================

class StatCard(QFrame):

    # --------------------------------------------------------
    # 1.1 INITIALIZATION
    # --------------------------------------------------------

    def __init__(self, title, value="—", icon_path=None):
        super().__init__()

        self.title = title
        self.value = value
        self.icon_path = icon_path

        self._setup_ui()

    # --------------------------------------------------------
    # 1.2 SVG ICON RENDERING
    # --------------------------------------------------------

    def _render_icon(self, icon_path):

        if not icon_path:
            return QPixmap()

        path = Path(icon_path)

        if not path.is_file():
            return QPixmap()

        svg_data = path.read_bytes()

        # Replace SVG currentColor with NOX purple.
        svg_data = svg_data.replace(
            b"currentColor",
            b"#A78BFA"
        )

        renderer = QSvgRenderer(QByteArray(svg_data))

        if not renderer.isValid():
            return QPixmap()

        pixmap = QPixmap(28, 28)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        renderer.render(painter)
        painter.end()

        return pixmap

    # --------------------------------------------------------
    # 1.3 UI SETUP
    # --------------------------------------------------------

    def _setup_ui(self):

        self.setObjectName("stat_card")
        self.setMinimumHeight(125)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 14, 16, 14)
        main_layout.setSpacing(8)

        # Title and icon row
        header_layout = QHBoxLayout()

        self.title_label = QLabel(self.title)
        self.title_label.setObjectName("stat_title")

        self.icon_label = QLabel()
        self.icon_label.setObjectName("stat_icon")
        self.icon_label.setFixedSize(28, 28)

        if self.icon_path:
            self.icon_label.setPixmap(
                self._render_icon(self.icon_path)
            )

        header_layout.addWidget(self.title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.icon_label)

        # Value
        self.value_label = QLabel(str(self.value))
        self.value_label.setObjectName("stat_value")

        main_layout.addLayout(header_layout)
        main_layout.addWidget(self.value_label)
        main_layout.addStretch()

    # --------------------------------------------------------
    # 1.4 VALUE UPDATE
    # --------------------------------------------------------

    def set_value(self, value):

        self.value = value
        self.value_label.setText(str(value))
