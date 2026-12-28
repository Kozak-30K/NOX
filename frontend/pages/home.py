
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QFrame
)

from PySide6.QtCore import Qt, Signal

from frontend.widgets.stat_card import StatCard


# ============================================================
# 1. MAJOR SECTION: HOME PAGE
# ============================================================

class HomePage(QWidget):

    # --------------------------------------------------------
    # 1.1 SIGNALS
    # --------------------------------------------------------

    refresh_requested = Signal()
    navigate_requested = Signal(str)

    # --------------------------------------------------------
    # 1.2 INITIALIZATION
    # --------------------------------------------------------

    def __init__(self):
        super().__init__()

        self._setup_ui()

    # --------------------------------------------------------
    # 1.3 MAIN UI SETUP
    # --------------------------------------------------------

    def _setup_ui(self):

        self.setObjectName("page_content")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 25, 30, 25)
        main_layout.setSpacing(22)

        # Page header
        main_layout.addWidget(self._create_header())

        # Statistics cards
        main_layout.addLayout(self._create_statistics())

        # Network overview
        main_layout.addWidget(self._create_network_overview())

        # Navigation shortcuts
        main_layout.addWidget(self._create_shortcuts())

        main_layout.addStretch()

    # --------------------------------------------------------
    # 1.4 PAGE HEADER
    # --------------------------------------------------------

    def _create_header(self):

        header = QWidget()
        layout = QHBoxLayout(header)
        layout.setContentsMargins(0, 0, 0, 0)

        title_section = QVBoxLayout()

        self.heading = QLabel("Network Overview")
        self.heading.setObjectName("page_heading")

        description = QLabel(
            "Monitor your current network configuration."
        )
        description.setObjectName("page_description")

        title_section.addWidget(self.heading)
        title_section.addWidget(description)

        self.refresh_button = QPushButton("Refresh Snapshot")
        self.refresh_button.setObjectName("primary_button")

        self.refresh_button.clicked.connect(
            lambda: self.refresh_requested.emit()
        )

        layout.addLayout(title_section)
        layout.addStretch()
        layout.addWidget(self.refresh_button)

        return header

    # --------------------------------------------------------
    # 1.5 STATISTICS CARDS
    # --------------------------------------------------------

    def _create_statistics(self):

        layout = QGridLayout()
        layout.setSpacing(16)

        # Resolve icon paths relative to this module.
        from pathlib import Path

        icon_dir = (
            Path(__file__).resolve().parent.parent
            / "assets"
            / "icons"
        )

        self.interface_card = StatCard(
            "Interfaces",
            "—",
            icon_dir / "network.svg"
        )

        self.route_card = StatCard(
            "Routes",
            "—",
            icon_dir / "route.svg"
        )

        self.neighbor_card = StatCard(
            "Neighbour Entries",
            "—",
            icon_dir / "neighbors.svg"
        )

        self.dns_card = StatCard(
            "DNS Servers",
            "—",
            icon_dir / "dns.svg"
        )

        layout.addWidget(self.interface_card, 0, 0)
        layout.addWidget(self.route_card, 0, 1)
        layout.addWidget(self.neighbor_card, 1, 0)
        layout.addWidget(self.dns_card, 1, 1)

        return layout

    # --------------------------------------------------------
    # 1.6 NETWORK OVERVIEW PANEL
    # --------------------------------------------------------

    def _create_network_overview(self):

        panel = QFrame()
        panel.setObjectName("panel")

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(14)

        heading = QLabel("Network Information")
        heading.setObjectName("section_heading")

        layout.addWidget(heading)

        # Default gateway
        self.gateway_value = QLabel("Not collected")
        self.gateway_value.setObjectName("overview_value")

        layout.addLayout(
            self._create_information_row(
                "Default Gateway",
                self.gateway_value
            )
        )

        # Active interfaces
        self.active_interfaces_value = QLabel("—")
        self.active_interfaces_value.setObjectName("overview_value")

        layout.addLayout(
            self._create_information_row(
                "Active Interfaces",
                self.active_interfaces_value
            )
        )

        # Last snapshot
        self.snapshot_value = QLabel("Not yet collected")
        self.snapshot_value.setObjectName("overview_value")

        layout.addLayout(
            self._create_information_row(
                "Last Snapshot",
                self.snapshot_value
            )
        )

        return panel

    # --------------------------------------------------------
    # 1.7 INFORMATION ROW HELPER
    # --------------------------------------------------------

    @staticmethod
    def _create_information_row(title, value_label):

        layout = QHBoxLayout()

        title_label = QLabel(title)
        title_label.setObjectName("overview_label")

        layout.addWidget(title_label)
        layout.addStretch()
        layout.addWidget(value_label)

        return layout

    # --------------------------------------------------------
    # 1.8 NAVIGATION SHORTCUTS
    # --------------------------------------------------------

    def _create_shortcuts(self):

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        heading = QLabel("Explore Network Information")
        heading.setObjectName("section_heading")

        layout.addWidget(heading)

        shortcuts_layout = QHBoxLayout()
        shortcuts_layout.setSpacing(12)

        pages = [
            ("Interfaces", "interfaces"),
            ("Routes", "routes"),
            ("Neighbours", "neighbors"),
            ("DNS", "dns")
        ]

        for title, page_key in pages:

            button = QPushButton(title)
            button.setObjectName("shortcut_button")

            button.clicked.connect(
                lambda checked=False, key=page_key:
                self.navigate_requested.emit(key)
            )

            shortcuts_layout.addWidget(button)

        layout.addLayout(shortcuts_layout)

        return container

    # --------------------------------------------------------
    # 1.9 SNAPSHOT UPDATE
    # --------------------------------------------------------

    def set_snapshot(self, data, collected_at=None):

        if not isinstance(data, dict):
            raise TypeError("Processed data must be a dictionary.")

        interfaces = data.get("interfaces", [])
        routes = data.get("routes", [])
        neighbors = data.get("neighbors", {})
        dns = data.get("dns", {})

        if not isinstance(interfaces, list):
            interfaces = []

        if not isinstance(routes, list):
            routes = []

        if not isinstance(neighbors, dict):
            neighbors = {}

        if not isinstance(dns, dict):
            dns = {}

        # Update statistics
        self.interface_card.set_value(len(interfaces))
        self.route_card.set_value(len(routes))

        neighbor_count = sum(
            len(records)
            for records in neighbors.values()
            if isinstance(records, list)
        )

        self.neighbor_card.set_value(neighbor_count)

        dns_count = 0

        for record in dns.get("servers", []):

            if isinstance(record, dict):
                servers = record.get("servers", [])

                if isinstance(servers, list):
                    dns_count += len(servers)

        self.dns_card.set_value(dns_count)

        # Update network overview
        self.gateway_value.setText(
            self._get_default_gateway(routes)
        )

        active_count = self._count_active_interfaces(interfaces)

        self.active_interfaces_value.setText(
            f"{active_count} / {len(interfaces)}"
        )

        self.snapshot_value.setText(
            collected_at or "Timestamp unavailable"
        )

    # --------------------------------------------------------
    # 1.10 DEFAULT GATEWAY EXTRACTION
    # --------------------------------------------------------

    @staticmethod
    def _get_default_gateway(routes):

        for route in routes:

            if not isinstance(route, dict):
                continue

            destination = route.get("destination", {})
            path = route.get("path", {})

            if not isinstance(destination, dict):
                continue

            if not isinstance(path, dict):
                continue

            if destination.get("is_default"):

                if path.get("type") == "direct":
                    return "Directly connected"

                gateway = path.get("address")

                if gateway:
                    return str(gateway)

        return "Not observed"

    # --------------------------------------------------------
    # 1.11 ACTIVE INTERFACE COUNT
    # --------------------------------------------------------

    @staticmethod
    def _count_active_interfaces(interfaces):

        count = 0

        for interface in interfaces:

            if not isinstance(interface, dict):
                continue

            status = interface.get("status", {})

            if not isinstance(status, dict):
                continue

            operational_status = status.get(
                "operational_status"
            )

            if (
                isinstance(operational_status, str)
                and operational_status.lower() == "up"
            ):
                count += 1

        return count

    # --------------------------------------------------------
    # 1.12 REFRESH STATE
    # --------------------------------------------------------

    def set_refreshing(self, refreshing):

        self.refresh_button.setEnabled(not refreshing)

        self.refresh_button.setText(
            "Collecting..." if refreshing
            else "Refresh Snapshot"
        )
