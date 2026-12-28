from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QBoxLayout, QLabel, QFrame

from frontend.widgets.stat_card import StatCard
from frontend.widgets.network_map import NetworkMap
from frontend.widgets.animations import ShimmerLabel, Grid
from frontend.pages.table_page import make_table, fill


class HomePage(QWidget):

    navigate_requested = Signal(str)

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(14)
        heading = ShimmerLabel("Overview")
        heading.setObjectName("page_heading")
        layout.addWidget(heading)

        self.cards = {}
        for key, title in (("interfaces", "Interfaces"), ("routes", "Routes"),
                           ("neighbors", "Neighbours"), ("dns", "DNS servers")):
            card = StatCard(title)
            card.clicked.connect(lambda k=key: self.navigate_requested.emit(k))
            self.cards[key] = card
        self.stats = Grid(190, 4)
        self.stats.set_items(list(self.cards.values()))
        layout.addWidget(self.stats)

        # Map beside the active connection.
        self.split = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        self.split.setSpacing(12)
        map_panel = QFrame(objectName="panel")
        self.network_map = NetworkMap()
        QVBoxLayout(map_panel).addWidget(self.network_map)
        self.connection = QVBoxLayout()
        self.split.addWidget(map_panel, 17)
        self.split.addLayout(self.connection, 10)
        layout.addLayout(self.split)

        layout.addWidget(QLabel("Devices seen", objectName="section_heading"))
        self.devices = make_table(["IP address", "MAC address", "Interface", "State"])
        layout.addWidget(self.devices)
        layout.addStretch()

    def set_connection(self, card):
        while self.connection.count():
            self.connection.takeAt(0).widget().deleteLater()
        self.connection.addWidget(card)

    def set_devices(self, rows):
        fill(self.devices, rows)
        self.devices.setFixedHeight(44 + 36 * max(len(rows), 1))

    def resizeEvent(self, event):
        narrow = self.width() < 850
        self.split.setDirection(QBoxLayout.Direction.TopToBottom if narrow
                                else QBoxLayout.Direction.LeftToRight)
