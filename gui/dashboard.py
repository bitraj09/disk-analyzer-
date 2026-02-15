"""
Disk Analyzer - Dashboard Page
Drive overview with stats cards and pie chart.
"""

import psutil
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout,
    QPushButton, QScrollArea, QSizePolicy, QFrame, QProgressBar,
)
from PyQt6.QtCore import Qt, pyqtSignal
from gui.widgets import StatCard, DriveCard, SectionHeader, StyledCard
from gui.charts import PieChartWidget, BarChartWidget
from utils.formatting import format_size, format_count, format_time_elapsed
from logger import log


class DashboardPage(QWidget):
    """Main dashboard showing drive cards, summary stats, and charts."""
    scan_requested = pyqtSignal(str)  # emits drive path to scan

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
        self.load_drives()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(28, 24, 28, 20)
        main_layout.setSpacing(20)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll_widget = QWidget()
        self.layout_inner = QVBoxLayout(scroll_widget)
        self.layout_inner.setContentsMargins(0, 0, 0, 0)
        self.layout_inner.setSpacing(20)
        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll)

        # Header
        header = SectionHeader("Dashboard", "Overview of your storage drives")
        self.layout_inner.addWidget(header)

        # Stats row
        self.stats_layout = QHBoxLayout()
        self.stats_layout.setSpacing(14)
        self.stat_total = StatCard("TOTAL STORAGE", "—", "💾")
        self.stat_used = StatCard("USED SPACE", "—", "📊")
        self.stat_free = StatCard("FREE SPACE", "—", "✅")
        self.stat_drives = StatCard("DRIVES", "—", "💿")
        self.stats_layout.addWidget(self.stat_total)
        self.stats_layout.addWidget(self.stat_used)
        self.stats_layout.addWidget(self.stat_free)
        self.stats_layout.addWidget(self.stat_drives)
        self.layout_inner.addLayout(self.stats_layout)

        # Drives section
        drives_header = QHBoxLayout()
        drives_title = QLabel("Storage Drives")
        drives_title.setStyleSheet(
            "font-size: 17px; font-weight: bold; color: #E6EDF3;"
        )
        drives_header.addWidget(drives_title)
        drives_header.addStretch()

        refresh_btn = QPushButton("  ↻ Refresh  ")
        refresh_btn.setObjectName("secondaryBtn")
        refresh_btn.clicked.connect(self.load_drives)
        drives_header.addWidget(refresh_btn)
        self.layout_inner.addLayout(drives_header)

        self.drives_grid = QGridLayout()
        self.drives_grid.setSpacing(14)
        self.layout_inner.addLayout(self.drives_grid)

        # Charts section
        charts_title = QLabel("Storage Overview")
        charts_title.setStyleSheet(
            "font-size: 17px; font-weight: bold; color: #E6EDF3; margin-top: 8px;"
        )
        self.layout_inner.addWidget(charts_title)

        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(14)

        self.pie_chart = PieChartWidget()
        self.bar_chart = BarChartWidget()
        charts_layout.addWidget(self.pie_chart, 1)
        charts_layout.addWidget(self.bar_chart, 1)
        self.layout_inner.addLayout(charts_layout)

        self.layout_inner.addStretch()

    def load_drives(self):
        """Discover and display all drives."""
        # Clear existing drive cards
        while self.drives_grid.count():
            item = self.drives_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        partitions = psutil.disk_partitions(all=False)
        total_total = 0
        total_used = 0
        total_free = 0
        drive_data = {}

        row, col = 0, 0
        for p in partitions:
            try:
                usage = psutil.disk_usage(p.mountpoint)
                card = DriveCard(
                    drive_letter=p.mountpoint,
                    total=usage.total,
                    used=usage.used,
                    free=usage.free,
                    percent=usage.percent,
                    fstype=p.fstype,
                )
                card.clicked.connect(self._on_drive_clicked)
                self.drives_grid.addWidget(card, row, col)
                col += 1
                if col >= 3:
                    col = 0
                    row += 1

                total_total += usage.total
                total_used += usage.used
                total_free += usage.free
                drive_data[p.mountpoint] = usage.used
            except (PermissionError, OSError) as e:
                log.warning(f"Cannot read {p.mountpoint}: {e}")

        # Update stats
        self.stat_total.set_value(format_size(total_total))
        self.stat_used.set_value(format_size(total_used))
        self.stat_free.set_value(format_size(total_free))
        self.stat_drives.set_value(str(len(partitions)))

        # Update charts
        self.pie_chart.update_chart(drive_data, "Used Space by Drive")
        names = list(drive_data.keys())
        sizes = list(drive_data.values())
        self.bar_chart.update_chart(names, sizes, "Drive Usage Comparison")

    def _on_drive_clicked(self, drive_path: str):
        """Handle drive card click — request scan."""
        log.info(f"Drive clicked: {drive_path}")
        self.scan_requested.emit(drive_path)

    def update_after_scan(self, analysis: dict, scan_stats: dict):
        """Update charts with scan results."""
        if analysis and "categories" in analysis:
            cat_sizes = {k: v["size"] for k, v in analysis["categories"].items()}
            self.pie_chart.update_chart(cat_sizes, "Storage by File Type")

        if analysis and "top_folders" in analysis:
            folders = analysis["top_folders"][:10]
            names = [f.name for f in folders]
            sizes = [f.size for f in folders]
            self.bar_chart.update_chart(names, sizes, "Top 10 Largest Folders")
