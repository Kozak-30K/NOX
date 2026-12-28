
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QLabel,
    QStackedWidget
)
from frontend.pages.home import HomePage
from PySide6.QtCore import Qt


# ============================================================
# 1. MAJOR SECTION: MAIN WINDOW
# ============================================================

class MainWindow(QMainWindow):

    # --------------------------------------------------------
    # 1.1 INITIALIZATION
    # --------------------------------------------------------

    def __init__(self):
        super().__init__()

        self.setWindowTitle("NOX - Network Observation Explorer")
        self.setMinimumSize(1100, 700)

        self._setup_ui()

    # --------------------------------------------------------
    # 1.2 MAIN UI SETUP
    # --------------------------------------------------------

    def _setup_ui(self):

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)

        # Sidebar
        self.sidebar = self._create_sidebar()

        # Page container
        self.pages = QStackedWidget()

        self._create_pages()

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.pages, stretch=1)

    # --------------------------------------------------------
    # 1.3 SIDEBAR CREATION
    # --------------------------------------------------------

    def _create_sidebar(self):

        
        sidebar = QWidget()
        sidebar.setFixedWidth(220)

        sidebar.setObjectName("sidebar")
        
        layout = QVBoxLayout(sidebar)

        # Application branding
        title = QLabel("NOX")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("Network Observation Explorer")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(title)
        layout.addWidget(subtitle)

        title.setObjectName("app_title")
        subtitle.setObjectName("app_subtitle")

        layout.addSpacing(30)

        # Navigation buttons
        self.navigation_buttons = []

        navigation_items = [
            "Home",
            "Interfaces",
            "Routes",
            "Neighbours",
            "DNS"
        ]

        for index, name in enumerate(navigation_items):

            button = QPushButton(name)
            button.setCheckable(True)

            button.clicked.connect(
                lambda checked=False, i=index: self._change_page(i)
            )

            self.navigation_buttons.append(button)
            layout.addWidget(button)

        layout.addStretch()

        return sidebar

    # --------------------------------------------------------
    # 1.4 PAGE CREATION
    # --------------------------------------------------------

    def _create_pages(self):

        # 1. Home page
        self.home_page = HomePage()

        self.home_page.refresh_requested.connect(
        self._refresh_snapshot)

        self.home_page.navigate_requested.connect(
        self._navigate_to_page
    )

        self.pages.addWidget(self.home_page)

    # 2. Remaining placeholder pages
        page_names = [
        "Interfaces",
        "Routes",
        "Neighbours",
        "DNS"
    ]

        for name in page_names:

            page = QWidget()
            page.setObjectName("page_content")

            layout = QVBoxLayout(page)

            heading = QLabel(name)
            heading.setObjectName("page_heading")
            heading.setAlignment(Qt.AlignmentFlag.AlignCenter)

            layout.addWidget(heading)

            self.pages.addWidget(page)

    # Open Home by default
        self._change_page(0)

    # --------------------------------------------------------
    # 1.5 PAGE NAVIGATION
    # --------------------------------------------------------

    def _change_page(self, index):

        self.pages.setCurrentIndex(index)

        for button_index, button in enumerate(
            self.navigation_buttons
        ):
            button.setChecked(button_index == index)

# --------------------------------------------------------
# 1.6 HOME PAGE CONNECTIONS
# --------------------------------------------------------

    def _refresh_snapshot(self):
        print("Refresh requested")


    def _navigate_to_page(self, page_key):
        print(f"Navigation requested: {page_key}")