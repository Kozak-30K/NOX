import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication

from core.engine import NOXEngine
from backend.data_provider import DataProvider
from frontend.main_window import MainWindow


# ============================================================
# 1. FUNCTION SECTION: APPLICATION ENTRY POINT
# ============================================================

def main():

    print("[*] Initializing NOX...")

    # --------------------------------------------------------
    # 1.1 BACKEND INITIALIZATION
    # --------------------------------------------------------

    data_provider = DataProvider(NOXEngine())

    # --------------------------------------------------------
    # 1.3 FRONTEND INITIALIZATION
    # --------------------------------------------------------

    app = QApplication(sys.argv)

    theme = Path(__file__).resolve().parent / "frontend" / "styles" / "theme.qss"
    app.setStyleSheet(theme.read_text(encoding="utf-8"))

    window = MainWindow(data_provider)
    window.show()

    sys.exit(app.exec())


# ============================================================
# 2. APPLICATION EXECUTION
# ============================================================

if __name__ == "__main__":
    main()