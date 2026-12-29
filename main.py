import sys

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
    # 1.1 BACKEND INITIALIZATION AND COLLECTION
    # --------------------------------------------------------

    engine = NOXEngine()

    print("[*] Collecting network information...")

    engine.run()

    # --------------------------------------------------------
    # 1.2 DATA PROVIDER INITIALIZATION
    # --------------------------------------------------------

    data_provider = DataProvider(
        engine.processed_output
    )

    # --------------------------------------------------------
    # 1.3 FRONTEND INITIALIZATION
    # --------------------------------------------------------

    app = QApplication(sys.argv)

    window = MainWindow(data_provider)
    window.show()

    sys.exit(app.exec())


# ============================================================
# 2. APPLICATION EXECUTION
# ============================================================

if __name__ == "__main__":
    main()