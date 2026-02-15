"""
DiskVision Pro — Intelligent Disk Storage Analyzer & Manager
Entry point with admin privilege handling.
"""

import sys
import os

# Ensure the project root is on the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication, QMessageBox, QSplashScreen
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QPixmap, QColor, QPainter

from gui.main_window import MainWindow
from gui.styles import DARK_STYLESHEET
from config import APP_NAME, APP_VERSION
from logger import log


def create_splash_pixmap() -> QPixmap:
    """Create a simple splash screen pixmap."""
    pixmap = QPixmap(480, 280)
    pixmap.fill(QColor("#0D1117"))

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    # Gradient accent bar
    from PyQt6.QtGui import QLinearGradient
    gradient = QLinearGradient(0, 0, 480, 0)
    gradient.setColorAt(0, QColor("#6366F1"))
    gradient.setColorAt(1, QColor("#8B5CF6"))
    painter.setBrush(gradient)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRect(0, 0, 480, 4)

    # Title
    font = QFont("Segoe UI", 28, QFont.Weight.Bold)
    painter.setFont(font)
    painter.setPen(QColor("#E6EDF3"))
    painter.drawText(40, 100, f"💎 {APP_NAME}")

    # Version
    font2 = QFont("Segoe UI", 12)
    painter.setFont(font2)
    painter.setPen(QColor("#8B949E"))
    painter.drawText(40, 130, f"v{APP_VERSION}")

    # Status
    font3 = QFont("Segoe UI", 11)
    painter.setFont(font3)
    painter.setPen(QColor("#6E7681"))
    painter.drawText(40, 220, "Initializing application...")

    # Bottom gradient bar
    painter.setBrush(gradient)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRect(0, 276, 480, 4)

    painter.end()
    return pixmap


def main():
    log.info(f"Starting {APP_NAME} v{APP_VERSION}")

    # Check admin (informational, not required for basic features)
    from utils.admin import is_admin
    if is_admin():
        log.info("Running with administrator privileges")
    else:
        log.info("Running without administrator privileges — some features limited")

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)

    # Set font
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # Apply dark stylesheet
    app.setStyleSheet(DARK_STYLESHEET)

    # Splash screen
    splash_pixmap = create_splash_pixmap()
    splash = QSplashScreen(splash_pixmap)
    splash.show()
    app.processEvents()

    # Create main window
    window = MainWindow()

    # Close splash and show window after a brief delay
    def show_main():
        splash.close()
        window.show()
        log.info("Application window displayed")

    QTimer.singleShot(1200, show_main)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
