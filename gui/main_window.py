"""
Disk Analyzer - Main Window
Sidebar navigation + stacked pages + scan orchestration.
"""

import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QStackedWidget, QStatusBar, QProgressBar,
    QMessageBox, QFrame, QSizePolicy, QApplication,
)
from PyQt6.QtCore import Qt, QSize, QTimer
from PyQt6.QtGui import QFont, QIcon

from gui.dashboard import DashboardPage
from gui.analysis import AnalysisPage
from gui.optimization import OptimizationPage
from gui.disk_mgmt import DiskManagementPage
from gui.styles import DARK_STYLESHEET
from core.scanner import DiskScanner
from core.analyzer import StorageAnalyzer
from core.duplicates import DuplicateDetector
from core.junk_detector import JunkDetector
from core.optimizer import OptimizerEngine
from core.disk_manager import DiskManager
from utils.threading import WorkerThread, ScanWorker
from utils.formatting import format_size, format_time_elapsed
from config import APP_NAME, APP_VERSION, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT
from logger import log


class MainWindow(QMainWindow):
    """Main application window with sidebar and stacked pages."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.resize(1400, 850)

        # Core engines
        self.scanner = DiskScanner()
        self.analyzer = StorageAnalyzer()
        self.dup_detector = DuplicateDetector()
        self.junk_detector = JunkDetector()
        self.optimizer = OptimizerEngine()
        self.disk_manager = DiskManager()

        # State
        self._scan_result = None
        self._analysis = None
        self._duplicates = None
        self._junk = None
        self._current_worker = None

        self._init_ui()
        self._connect_signals()

    def _init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ─── Sidebar ──────────────────────────────────────────
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        # Logo area
        logo_frame = QFrame()
        logo_layout = QVBoxLayout(logo_frame)
        logo_layout.setContentsMargins(0, 6, 0, 0)
        logo_layout.setSpacing(0)

        title = QLabel(f"  💎 {APP_NAME}")
        title.setObjectName("sidebarTitle")
        logo_layout.addWidget(title)

        subtitle = QLabel(f"    v{APP_VERSION}")
        subtitle.setObjectName("sidebarSubtitle")
        logo_layout.addWidget(subtitle)
        sidebar_layout.addWidget(logo_frame)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #30363D; margin: 8px 16px;")
        sidebar_layout.addWidget(sep)

        # Nav buttons
        self.nav_buttons = []
        nav_items = [
            ("📊  Dashboard", 0),
            ("🔍  Analysis", 1),
            ("🧠  Optimization", 2),
            ("💿  Disk Mgmt", 3),
        ]
        for label, idx in nav_items:
            btn = QPushButton(label)
            btn.setObjectName("navBtn")
            btn.setCheckable(True)
            btn.setProperty("page_index", idx)
            btn.clicked.connect(lambda checked, i=idx: self._switch_page(i))
            sidebar_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        sidebar_layout.addStretch()

        # Scan progress in sidebar
        self.sidebar_progress_frame = QFrame()
        sp_layout = QVBoxLayout(self.sidebar_progress_frame)
        sp_layout.setContentsMargins(16, 8, 16, 8)
        sp_layout.setSpacing(4)

        self.scan_status_label = QLabel("Ready")
        self.scan_status_label.setStyleSheet("font-size: 11px; color: #6E7681;")
        sp_layout.addWidget(self.scan_status_label)

        self.sidebar_progress = QProgressBar()
        self.sidebar_progress.setFixedHeight(6)
        self.sidebar_progress.setValue(0)
        sp_layout.addWidget(self.sidebar_progress)
        sidebar_layout.addWidget(self.sidebar_progress_frame)

        # Admin indicator
        from utils.admin import is_admin
        admin_label = QLabel(
            "  🔓 Admin" if is_admin() else "  🔒 Standard"
        )
        admin_label.setStyleSheet(
            "font-size: 11px; padding: 8px 16px; "
            f"color: {'#3FB950' if is_admin() else '#D29922'};"
        )
        sidebar_layout.addWidget(admin_label)

        main_layout.addWidget(sidebar)

        # ─── Content Area ─────────────────────────────────────
        self.stack = QStackedWidget()
        self.dashboard_page = DashboardPage()
        self.analysis_page = AnalysisPage()
        self.optimization_page = OptimizationPage()
        self.disk_mgmt_page = DiskManagementPage()

        self.stack.addWidget(self.dashboard_page)
        self.stack.addWidget(self.analysis_page)
        self.stack.addWidget(self.optimization_page)
        self.stack.addWidget(self.disk_mgmt_page)

        main_layout.addWidget(self.stack, 1)

        # Status bar
        self.statusBar().showMessage(f"{APP_NAME} — Ready")

        # Default to dashboard
        self._switch_page(0)

    def _connect_signals(self):
        self.dashboard_page.scan_requested.connect(self.start_scan)
        self.analysis_page.delete_requested.connect(self._delete_files)
        self.optimization_page.cleanup_requested.connect(self._apply_suggestion)

    def _switch_page(self, index: int):
        """Switch to a page and update nav button states."""
        self.stack.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)
            btn.setProperty("active", i == index)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def start_scan(self, drive_path: str):
        """Launch a background scan of the given drive."""
        if self._current_worker and self._current_worker.isRunning():
            reply = QMessageBox.question(
                self, "Scan in Progress",
                "A scan is already running. Cancel it and start a new one?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if reply == QMessageBox.StandardButton.Yes:
                self._current_worker.cancel()
                self._current_worker.wait(3000)
            else:
                return

        log.info(f"Starting scan: {drive_path}")
        self.scan_status_label.setText(f"Scanning {drive_path}...")
        self.sidebar_progress.setValue(0)
        self.statusBar().showMessage(f"Scanning {drive_path}...")

        worker = ScanWorker(self.scanner, drive_path, parent=self)
        worker.signals.progress.connect(self._on_scan_progress)
        worker.signals.result.connect(self._on_scan_complete)
        worker.signals.error.connect(self._on_scan_error)
        worker.signals.finished.connect(self._on_scan_finished)

        self._current_worker = worker
        worker.start()

    def _on_scan_progress(self, percent: int, message: str):
        self.sidebar_progress.setValue(percent)
        self.scan_status_label.setText(message)
        self.statusBar().showMessage(message)

    def _on_scan_complete(self, result: dict):
        """Process scan results."""
        self._scan_result = result
        stats = result["stats"]

        self.statusBar().showMessage(
            f"Scan of {stats['path']} complete: "
            f"{stats['total_files']:,} files, "
            f"{format_size(stats['total_size'])} "
            f"in {format_time_elapsed(stats['elapsed'])}"
        )
        self.scan_status_label.setText("Analyzing...")
        self.sidebar_progress.setValue(50)

        # Run analysis
        self._analysis = self.analyzer.analyze(result)
        self.sidebar_progress.setValue(65)
        self.scan_status_label.setText("Finding duplicates...")

        self._duplicates = self.dup_detector.find_duplicates(result)
        self.sidebar_progress.setValue(80)
        self.scan_status_label.setText("Detecting junk...")

        self._junk = self.junk_detector.detect(result)
        self.sidebar_progress.setValue(95)

        # Generate suggestions
        suggestions = self.optimizer.generate_suggestions(
            self._analysis, self._duplicates, self._junk
        )

        # Populate all pages
        root = result["root"]
        self.analysis_page.populate_tree(root, stats["total_size"])
        self.analysis_page.populate_large_files(self._analysis["large_files"])
        self.analysis_page.populate_duplicates(self._duplicates)
        self.analysis_page.populate_junk(self._junk)
        self.optimization_page.populate_suggestions(suggestions)
        self.dashboard_page.update_after_scan(self._analysis, stats)

        self.sidebar_progress.setValue(100)
        self.scan_status_label.setText("Analysis complete ✓")

        # Auto-switch to Analysis tab
        self._switch_page(1)

    def _on_scan_error(self, error_msg: str):
        log.error(f"Scan error: {error_msg}")
        QMessageBox.critical(
            self, "Scan Error",
            f"An error occurred during scanning:\n\n{error_msg}"
        )
        self.scan_status_label.setText("Scan failed")
        self.statusBar().showMessage("Scan failed")

    def _on_scan_finished(self):
        self._current_worker = None

    def _delete_files(self, paths: list):
        """Delete the given file paths."""
        result = self.disk_manager.delete_files(paths)
        QMessageBox.information(
            self, "Deletion Complete",
            f"Deleted: {result['deleted']} files\n"
            f"Freed: {format_size(result['freed'])}\n"
            f"Failed: {result['failed']}"
        )
        if result['errors']:
            log.warning(f"Delete errors: {result['errors'][:5]}")

    def _apply_suggestion(self, suggestion):
        """Apply an optimization suggestion by deleting its files."""
        paths = [f.path for f in suggestion.files]
        result = self.disk_manager.delete_files(paths)
        QMessageBox.information(
            self, "Cleanup Complete",
            f"✅ {suggestion.title}\n\n"
            f"Deleted: {result['deleted']} files\n"
            f"Freed: {format_size(result['freed'])}\n"
            f"Failed: {result['failed']}"
        )

    def closeEvent(self, event):
        """Clean up worker on close."""
        if self._current_worker and self._current_worker.isRunning():
            self._current_worker.cancel()
            self._current_worker.wait(2000)
        event.accept()
