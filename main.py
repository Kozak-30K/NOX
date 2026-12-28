
import sys
from pathlib import Path

from PySide6.QtWidgets import QApplication
from frontend.main_window import MainWindow


# ============================================================
# 1. FUNCTION SECTION: APPLICATION ENTRY POINT
# ============================================================

def main():

    app = QApplication(sys.argv)

    stylesheet_path = (
    Path(__file__).resolve().parent
    / "frontend"
    / "styles"
    / "theme.qss"
    )

    with open(stylesheet_path, "r", encoding="utf-8") as stylesheet:
        app.setStyleSheet(stylesheet.read())


    window = MainWindow()
    window.show()

    sys.exit(app.exec())


# ============================================================
# 2. APPLICATION EXECUTION
# ============================================================

if __name__ == "__main__":
    main()
