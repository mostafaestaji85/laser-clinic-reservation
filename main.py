#!/usr/bin/env python3
"""Application entry point."""
import sys

from PyQt5.QtWidgets import QApplication

from main_window import MainWindow
from style import STYLE


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
