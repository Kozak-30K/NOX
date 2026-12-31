from datetime import datetime

from PySide6.QtCore import Qt, QPropertyAnimation, QTimer, QThread, Signal
from PySide6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QPushButton,
                               QLabel, QStackedWidget, QScrollArea, QGraphicsOpacityEffect)

from frontend.pages.home import HomePage
from frontend.pages.table_page import TablePage
from frontend.widgets.animations import FlowPanel, Background, Grid, info_card, slide_in

PAGE_KEYS = ["home", "interfaces", "routes", "neighbors", "dns"]


def status_of(interface):
    # Supports status kept under "status" or, in older output, under "identity".
    return interface.get("status") or interface.get("identity", {})


def addresses(items):
    return ", ".join(f"{a['address']}/{a['prefix_length']}" for a in items)


class CollectThread(QThread):
    """Runs the backend off the UI thread so the window stays responsive."""
    collected = Signal(object)
    failed = Signal(str)

    def __init__(self, data_provider, parent=None):
        super().__init__(parent)
        self.data_provider = data_provider

    def run(self):
        try:
            self.collected.emit(self.data_provider.refresh())
        except Exception as error:
            self.failed.emit(str(error))


class MainWindow(QMainWindow):

    def __init__(self, data_provider):
        super().__init__()
        self.collector = CollectThread(data_provider, self)
        self.collector.collected.connect(self._on_collected)
        self.collector.failed.connect(self._on_failed)
        self.collector.finished.connect(lambda: self.refresh_button.setEnabled(True))
        self.setWindowTitle("NOX - Network Observation Explorer")
        self.setMinimumSize(900, 600)
        self.resize(1200, 750)
        central = Background()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        self.pages = QStackedWidget()
        layout.addWidget(self._create_sidebar())
        layout.addWidget(self.pages, stretch=1)
        self._create_pages()
        self._refresh_snapshot()

    def _create_sidebar(self):
        sidebar = QWidget(objectName="sidebar")
        sidebar.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        sidebar.setFixedWidth(220)
        layout = QVBoxLayout(sidebar)
        for name, text in (("app_title", 'NOX<span style="color:#B58BFF">.</span>'), ("app_subtitle", "Network Observation Explorer")):
            layout.addWidget(QLabel(text, objectName=name, alignment=Qt.AlignmentFlag.AlignCenter,
                                    textFormat=Qt.TextFormat.RichText))
        layout.addSpacing(30)
        self.navigation_buttons = []
        for index, name in enumerate(["Home", "Interfaces", "Routes", "Neighbours", "DNS"]):
            button = QPushButton(name, checkable=True)
            button.clicked.connect(lambda checked=False, i=index: self._change_page(i))
            self.navigation_buttons.append(button)
            layout.addWidget(button)
        layout.addStretch()
        self.flow = FlowPanel()
        layout.addWidget(self.flow)
        layout.addStretch()
        self.refresh_button = QPushButton("↻ Refresh", objectName="primary_button")
        self.refresh_button.clicked.connect(self._refresh_snapshot)
        layout.addWidget(self.refresh_button)
        return sidebar

    def _create_pages(self):
        self.home_page = HomePage()
        self.home_page.navigate_requested.connect(self._navigate_to_page)
        self.interface_grid = Grid(360, 3)
        interfaces = QWidget()
        column = QVBoxLayout(interfaces)
        column.setContentsMargins(28, 24, 28, 24)
        column.addWidget(QLabel("Interfaces", objectName="page_heading"))
        column.addWidget(self.interface_grid)
        column.addStretch()
        for page in (self.home_page, interfaces):
            self.pages.addWidget(QScrollArea(widgetResizable=True))
            self.pages.widget(self.pages.count() - 1).setWidget(page)
            page.setAutoFillBackground(False)
        self.tables = {
            "routes": TablePage("Routes", ["Destination", "Family", "Next hop", "Interface", "Metric", "Kind"], 1),
            "neighbors": TablePage("Neighbours", ["IP address", "MAC address", "Family", "Interface", "State",
                                                  "Type", "Scope", "Device?"], 5, "unicast"),
            "dns": TablePage("DNS", ["Interface", "Index", "IPv4 servers", "IPv6 servers", "Suffix"]),
        }
        for page in self.tables.values():
            self.pages.addWidget(page)
        self._change_page(0)

    def _change_page(self, index):
        self.pages.setCurrentIndex(index)
        for i, button in enumerate(self.navigation_buttons):
            button.setChecked(i == index)
        page = self.pages.widget(index)
        effect = QGraphicsOpacityEffect(page)
        page.setGraphicsEffect(effect)
        self.fade = QPropertyAnimation(effect, b"opacity", self, duration=350, startValue=0.0, endValue=1.0)
        self.fade.finished.connect(lambda: page.setGraphicsEffect(None))
        self.fade.start()
        QTimer.singleShot(0, self._animate_cards)

    def _animate_cards(self):
        index = self.pages.currentIndex()
        if index == 0:
            slide_in(self.home_page.stats.items)
        elif index == 1:
            slide_in(self.interface_grid.items)

    def _navigate_to_page(self, page_key):
        self._change_page(PAGE_KEYS.index(page_key))

    def _refresh_snapshot(self):
        self.refresh_button.setEnabled(False)
        self.collector.start()

    def _on_collected(self, data):
        try:
            self._show(data, datetime.now().strftime("%d %b %Y, %H:%M:%S"))
        except (ValueError, KeyError, TypeError, AttributeError) as error:
            self._on_failed(repr(error))

    def _on_failed(self, message):
        self.flow.set_steps([])
        print(f"Could not collect network data: {message}")

    def _show(self, data, collected):
        def valid(items):
            # Records the backend rejected have a different shape, so skip them.
            return [x for x in items if x.get("validation", {}).get("is_valid", True)]

        interfaces = valid(data.get("interfaces", []))
        neighbors = {key: valid(group) for key, group in data.get("neighbors", {}).items()}
        entries = [n for group in neighbors.values() for n in group]
        unicast = neighbors.get("unicast", [])
        routes = valid(data.get("routes", []))
        dns = data.get("dns", {})
        servers = valid(dns.get("servers", []))
        up = [i for i in interfaces if status_of(i).get("operational_status") == "Up"]

        def gateways(i):
            g = i["configuration"]["gateways"]
            return [str(x) for x in g["ipv4"] + g["ipv6"]]

        def placeholder(address):
            return address.startswith("fec0:0:0:ffff::")

        def dns_of(alias, family=None):
            return [a["address"] + (" (Windows default)" if placeholder(a["address"]) else "")
                    for s in servers if s["interface"]["alias"] == alias
                    and family in (None, s.get("address_family")) for a in s["servers"]]

        def card(i):
            ident, conf, status = i["identity"], i["configuration"], status_of(i)
            return info_card(i["alias"], status.get("operational_status"), i in up, [
                ("Adapter", ident.get("description")), ("Type", ident.get("interface_type")),
                ("Index", ident.get("index")), ("MAC", ident.get("mac_address")),
                ("IPv4", addresses(conf["ipv4"])), ("IPv6", addresses(conf["ipv6"]).replace(", ", "\n")),
                ("Gateway", ", ".join(gateways(i))),
                ("Admin status", "Enabled" if status.get("admin_status") == 1 else status.get("admin_status")),
                ("Media", {1: "Connected", 2: "Disconnected"}.get(status.get("media_connection_state"))),
                ("DNS", ", ".join(a for a in dns_of(i["alias"]) if not placeholder(a.split()[0])))])

        all_gateways = [g for i in interfaces for g in gateways(i)]
        home = self.home_page
        unique = {a["address"] for s in servers for a in s["servers"] if not placeholder(a["address"])}
        home.cards["interfaces"].set_value(len(interfaces), f"{len(up)} up")
        home.cards["routes"].set_value(len(routes), f"{sum(r['destination'].get('is_default', False) for r in routes)} default")
        home.cards["neighbors"].set_value(len(entries), f"{len(unicast)} unicast")
        home.cards["dns"].set_value(len(unique), "configured")
        home.network_map.set_data(
            [{"alias": i["alias"], "state": status_of(i).get("operational_status")} for i in interfaces],
            [{"ip": n["identity"]["ip_address"], "interface": n["interface"]["alias"],
              "name": "Router" if n["identity"]["ip_address"] in all_gateways else "Device"} for n in unicast])
        main = next((i for i in up if gateways(i)), None)
        home.set_connection(card(main) if main else info_card("No gateway", "—", False, []))
        home.set_devices([[n["identity"]["ip_address"], n["identity"].get("mac_address"), n["interface"]["alias"],
                           (n["state"].get("current"), n["state"].get("current") == "reachable")] for n in unicast])
        self.interface_grid.set_items([card(i) for i in interfaces])

        def kind(d):
            names = [("is_default", "Default"), ("is_host_route", "Host"), ("is_multicast", "Multicast"),
                     ("is_loopback", "Loopback"), ("is_link_local", "Link-local")]
            return ", ".join(label for key, label in names if d.get(key)) or "Network"

        ordered = sorted(routes, key=lambda r: not r["destination"].get("is_default"))
        self.tables["routes"].set_rows([
            [r["destination"]["cidr"], r["destination"].get("address_family"), r["path"].get("address") or "On-link",
             r["path"].get("interface"), r.get("attributes", {}).get("metric"), kind(r["destination"])]
            for r in ordered])
        self.tables["neighbors"].set_rows([
            [n["identity"]["ip_address"], n["identity"].get("mac_address"), n["identity"].get("address_family"),
             n["interface"]["alias"], (n["state"].get("current"), n["state"].get("current") == "reachable"),
             n["classification"].get("ip_type"), n["classification"].get("ip_scope"),
             "Yes" if n["classification"].get("is_device_candidate") else "No"] for n in entries])
        suffixes = {x["interface"]["alias"]: x.get("connection_specific_suffix") for x in valid(dns.get("suffixes", []))}
        aliases = {s["interface"]["alias"]: s["interface"].get("index") for s in servers}
        self.tables["dns"].set_rows([
            [a, index, ", ".join(dns_of(a, "IPv4")), "\n".join(dns_of(a, "IPv6")), suffixes.get(a)]
            for a, index in aliases.items()])
        self.tables["dns"].table.resizeRowsToContents()
        self.flow.set_steps([
            ("Collected", collected),
            ("Processed", f"{len(interfaces)} interfaces · {len(routes)} routes"),
            ("Displayed", f"{len(entries)} neighbour entries")])
        for button, (name, count) in zip(self.navigation_buttons[1:4], (
                ("Interfaces", len(interfaces)), ("Routes", len(routes)), ("Neighbours", len(entries)))):
            button.setText(f"{name}   ({count})")
        QTimer.singleShot(0, self._animate_cards)
