import sys
from PySide6.QtWidgets import QApplication
from clipforge.ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("ClipForge AI")
    app.setOrganizationName("ClipForge")
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
