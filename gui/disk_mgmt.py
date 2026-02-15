"""
Disk Analyzer - Disk Management Page
Partition overview and management operations.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QPushButton, QSpinBox, QMessageBox, QTableWidget,
    QTableWidgetItem, QHeaderView, QFrame, QGroupBox,
    QGridLayout, QScrollArea, QProgressBar, QSizePolicy,
)
from PyQt6.QtCore import Qt, pyqtSignal
from gui.widgets import SectionHeader, StyledCard, StatCard
from utils.formatting import format_size, format_percentage
from utils.admin import is_admin
from core.disk_manager import DiskManager
from logger import log


class DiskManagementPage(QWidget):
    """Disk partition management UI."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.disk_mgr = DiskManager()
        self._init_ui()
        self.refresh_partitions()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(28, 24, 28, 20)
        main_layout.setSpacing(16)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll_widget = QWidget()
        layout = QVBoxLayout(scroll_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll)

        header = SectionHeader(
            "Disk Management",
            "View and manage disk partitions"
        )
        layout.addWidget(header)

        # Admin warning
        if not is_admin():
            warn = StyledCard()
            warn_layout = QHBoxLayout(warn)
            warn_layout.setContentsMargins(16, 12, 16, 12)
            icon = QLabel("⚠️")
            icon.setStyleSheet("font-size: 20px;")
            warn_layout.addWidget(icon)
            msg = QLabel(
                "Some operations require Administrator privileges. "
                "Restart as Administrator for full access."
            )
            msg.setStyleSheet("color: #D29922; font-size: 13px;")
            msg.setWordWrap(True)
            warn_layout.addWidget(msg, 1)
            layout.addWidget(warn)

        # Partition table
        table_header = QHBoxLayout()
        table_title = QLabel("Partitions")
        table_title.setStyleSheet("font-size: 17px; font-weight: bold; color: #E6EDF3;")
        table_header.addWidget(table_title)
        table_header.addStretch()
        refresh_btn = QPushButton("  ↻ Refresh  ")
        refresh_btn.setObjectName("secondaryBtn")
        refresh_btn.clicked.connect(self.refresh_partitions)
        table_header.addWidget(refresh_btn)
        layout.addLayout(table_header)

        self.partition_table = QTableWidget()
        self.partition_table.setColumnCount(6)
        self.partition_table.setHorizontalHeaderLabels([
            "Drive", "File System", "Total", "Used", "Free", "Usage"
        ])
        self.partition_table.setAlternatingRowColors(True)
        self.partition_table.verticalHeader().setVisible(False)
        self.partition_table.horizontalHeader().setStretchLastSection(True)
        self.partition_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.partition_table.setMinimumHeight(200)
        layout.addWidget(self.partition_table)

        # Visual partition bar
        self.bar_container = QVBoxLayout()
        bar_title = QLabel("Visual Disk Layout")
        bar_title.setStyleSheet("font-size: 15px; font-weight: 600; color: #E6EDF3; margin-top: 8px;")
        self.bar_container.addWidget(bar_title)

        self.partition_bars_layout = QVBoxLayout()
        self.bar_container.addLayout(self.partition_bars_layout)
        layout.addLayout(self.bar_container)

        # Operations group
        ops_group = QGroupBox("Operations")
        ops_grid = QGridLayout(ops_group)
        ops_grid.setSpacing(12)

        # Drive selector
        ops_grid.addWidget(QLabel("Select Drive:"), 0, 0)
        self.drive_combo = QComboBox()
        self.drive_combo.setMinimumWidth(120)
        ops_grid.addWidget(self.drive_combo, 0, 1)

        # Shrink
        ops_grid.addWidget(QLabel("Shrink (MB):"), 1, 0)
        self.shrink_spin = QSpinBox()
        self.shrink_spin.setRange(1, 500000)
        self.shrink_spin.setValue(1024)
        ops_grid.addWidget(self.shrink_spin, 1, 1)
        shrink_btn = QPushButton("  Shrink Partition  ")
        shrink_btn.setObjectName("secondaryBtn")
        shrink_btn.clicked.connect(self._on_shrink)
        ops_grid.addWidget(shrink_btn, 1, 2)

        # Extend
        ops_grid.addWidget(QLabel("Extend (MB):"), 2, 0)
        self.extend_spin = QSpinBox()
        self.extend_spin.setRange(1, 500000)
        self.extend_spin.setValue(1024)
        ops_grid.addWidget(self.extend_spin, 2, 1)
        extend_btn = QPushButton("  Extend Partition  ")
        extend_btn.setObjectName("secondaryBtn")
        extend_btn.clicked.connect(self._on_extend)
        ops_grid.addWidget(extend_btn, 2, 2)

        # Format
        ops_grid.addWidget(QLabel("Format As:"), 3, 0)
        self.format_combo = QComboBox()
        self.format_combo.addItems(["NTFS", "FAT32", "exFAT"])
        ops_grid.addWidget(self.format_combo, 3, 1)
        format_btn = QPushButton("  ⚠ Format Partition  ")
        format_btn.setObjectName("dangerBtn")
        format_btn.clicked.connect(self._on_format)
        ops_grid.addWidget(format_btn, 3, 2)

        layout.addWidget(ops_group)

        # Disk info text
        self.disk_info = QLabel("")
        self.disk_info.setStyleSheet(
            "font-size: 12px; color: #6E7681; font-family: 'Consolas', monospace; "
            "background: #161B22; border-radius: 8px; padding: 12px;"
        )
        self.disk_info.setWordWrap(True)
        self.disk_info.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        layout.addWidget(self.disk_info)
        layout.addStretch()

    def refresh_partitions(self):
        """Reload partition table."""
        partitions = self.disk_mgr.get_partitions()
        self.partition_table.setRowCount(0)
        self.drive_combo.clear()

        # Clear visual bars
        while self.partition_bars_layout.count():
            item = self.partition_bars_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        colors = ["#6366F1", "#8B5CF6", "#58A6FF", "#3FB950",
                  "#D29922", "#F85149", "#EC4899", "#14B8A6"]

        for i, p in enumerate(partitions):
            row = self.partition_table.rowCount()
            self.partition_table.insertRow(row)
            self.partition_table.setItem(row, 0, QTableWidgetItem(p.mountpoint))
            self.partition_table.setItem(row, 1, QTableWidgetItem(p.fstype))
            self.partition_table.setItem(row, 2, QTableWidgetItem(format_size(p.total)))
            self.partition_table.setItem(row, 3, QTableWidgetItem(format_size(p.used)))
            self.partition_table.setItem(row, 4, QTableWidgetItem(format_size(p.free)))

            usage_bar = QProgressBar()
            usage_bar.setValue(int(p.percent))
            usage_bar.setFixedHeight(18)
            usage_bar.setFormat(f"{p.percent:.1f}%")
            usage_bar.setStyleSheet(f"""
                QProgressBar {{
                    text-align: center; color: #E6EDF3; font-size: 11px;
                    background: #21262D; border-radius: 4px;
                }}
                QProgressBar::chunk {{
                    background: {colors[i % len(colors)]};
                    border-radius: 4px;
                }}
            """)
            self.partition_table.setCellWidget(row, 5, usage_bar)

            drive_letter = p.mountpoint.rstrip("\\").rstrip(":")
            self.drive_combo.addItem(f"{p.mountpoint} ({p.fstype})", drive_letter)

            # Visual bar
            bar_frame = QFrame()
            bar_frame.setStyleSheet(
                f"background: {colors[i % len(colors)]}; border-radius: 4px;"
            )
            bar_layout = QHBoxLayout(bar_frame)
            bar_layout.setContentsMargins(10, 6, 10, 6)
            bar_label = QLabel(
                f"{p.mountpoint}   {format_size(p.used)} / {format_size(p.total)}"
            )
            bar_label.setStyleSheet("color: white; font-weight: bold; font-size: 12px;")
            bar_layout.addWidget(bar_label)
            self.partition_bars_layout.addWidget(bar_frame)

        # Load disk layout info
        info = self.disk_mgr.get_disk_layout()
        self.disk_info.setText(info)

    def _get_selected_drive(self) -> str:
        idx = self.drive_combo.currentIndex()
        if idx < 0:
            return ""
        return self.drive_combo.itemData(idx)

    def _on_shrink(self):
        drive = self._get_selected_drive()
        if not drive:
            QMessageBox.warning(self, "No Drive", "Select a drive first.")
            return

        mb = self.shrink_spin.value()
        reply = QMessageBox.warning(
            self, "Confirm Shrink",
            f"Shrink volume {drive}: by {mb} MB?\n\n"
            "This may take a while and cannot be undone easily.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            try:
                result = self.disk_mgr.shrink_partition(drive, mb)
                QMessageBox.information(self, "Result", result)
                self.refresh_partitions()
            except PermissionError as e:
                QMessageBox.critical(self, "Permission Error", str(e))

    def _on_extend(self):
        drive = self._get_selected_drive()
        if not drive:
            QMessageBox.warning(self, "No Drive", "Select a drive first.")
            return

        mb = self.extend_spin.value()
        reply = QMessageBox.warning(
            self, "Confirm Extend",
            f"Extend volume {drive}: by {mb} MB?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            try:
                result = self.disk_mgr.extend_partition(drive, mb)
                QMessageBox.information(self, "Result", result)
                self.refresh_partitions()
            except PermissionError as e:
                QMessageBox.critical(self, "Permission Error", str(e))

    def _on_format(self):
        drive = self._get_selected_drive()
        if not drive:
            QMessageBox.warning(self, "No Drive", "Select a drive first.")
            return

        fs = self.format_combo.currentText()

        # First confirmation
        reply = QMessageBox.critical(
            self, "⚠️ WARNING: Format Partition",
            f"You are about to FORMAT volume {drive}: as {fs}.\n\n"
            "⚠️ ALL DATA ON THIS PARTITION WILL BE PERMANENTLY DELETED!\n\n"
            "Are you absolutely sure?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        # Second confirmation
        reply2 = QMessageBox.critical(
            self, "🔥 FINAL CONFIRMATION",
            f"LAST CHANCE: Format {drive}: as {fs}?\n\n"
            "There is NO UNDO for this operation.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply2 == QMessageBox.StandardButton.Yes:
            try:
                result = self.disk_mgr.format_partition(drive, fs)
                QMessageBox.information(self, "Result", result)
                self.refresh_partitions()
            except PermissionError as e:
                QMessageBox.critical(self, "Permission Error", str(e))
