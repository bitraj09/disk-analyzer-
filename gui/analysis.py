"""
Disk Analyzer - Analysis Page
Tree view for file hierarchy + tabs for large files, duplicates, junk.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTreeWidget, QTreeWidgetItem,
    QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView, QPushButton,
    QMessageBox, QCheckBox, QFrame, QProgressBar, QScrollArea, QAbstractItemView,
    QSizePolicy,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QBrush
from gui.widgets import SectionHeader, StyledCard
from utils.formatting import format_size, format_percentage, format_timestamp
from logger import log


class AnalysisPage(QWidget):
    """Hierarchical tree view + analysis tabs."""
    delete_requested = pyqtSignal(list)  # emits list of file paths

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 20)
        layout.setSpacing(16)

        header = SectionHeader(
            "Storage Analysis",
            "Explore your file hierarchy and identify cleanup targets"
        )
        layout.addWidget(header)

        # Status bar
        self.status_label = QLabel("Scan a drive to start analysis")
        self.status_label.setStyleSheet("font-size: 13px; color: #8B949E;")
        layout.addWidget(self.status_label)

        # Tab widget
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs, 1)

        # Tab 1: File Tree
        self.tree_tab = QWidget()
        tree_layout = QVBoxLayout(self.tree_tab)
        tree_layout.setContentsMargins(0, 8, 0, 0)

        self.file_tree = QTreeWidget()
        self.file_tree.setHeaderLabels(["Name", "Size", "% of Parent", "Files", "Type"])
        self.file_tree.setAlternatingRowColors(True)
        self.file_tree.setAnimated(True)
        self.file_tree.setSortingEnabled(True)
        header_view = self.file_tree.header()
        header_view.setStretchLastSection(False)
        header_view.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for i in range(1, 5):
            header_view.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        tree_layout.addWidget(self.file_tree)
        self.tabs.addTab(self.tree_tab, "📁  File Tree")

        # Tab 2: Large Files
        self.large_tab = QWidget()
        large_layout = QVBoxLayout(self.large_tab)
        large_layout.setContentsMargins(0, 8, 0, 0)
        self.large_table = self._create_file_table(
            ["", "Name", "Size", "Path", "Modified"]
        )
        large_layout.addWidget(self.large_table)

        large_actions = QHBoxLayout()
        large_actions.addStretch()
        self.large_count_label = QLabel("0 files")
        self.large_count_label.setStyleSheet("color: #8B949E;")
        large_actions.addWidget(self.large_count_label)
        delete_large_btn = QPushButton("  🗑  Delete Selected  ")
        delete_large_btn.setObjectName("dangerBtn")
        delete_large_btn.clicked.connect(lambda: self._delete_selected(self.large_table))
        large_actions.addWidget(delete_large_btn)
        large_layout.addLayout(large_actions)
        self.tabs.addTab(self.large_tab, "📦  Large Files")

        # Tab 3: Duplicates
        self.dup_tab = QWidget()
        dup_layout = QVBoxLayout(self.dup_tab)
        dup_layout.setContentsMargins(0, 8, 0, 0)
        self.dup_table = self._create_file_table(
            ["", "Name", "Size", "Path", "Hash Group"]
        )
        dup_layout.addWidget(self.dup_table)

        dup_actions = QHBoxLayout()
        dup_actions.addStretch()
        self.dup_count_label = QLabel("0 duplicates")
        self.dup_count_label.setStyleSheet("color: #8B949E;")
        dup_actions.addWidget(self.dup_count_label)
        delete_dup_btn = QPushButton("  🗑  Delete Selected  ")
        delete_dup_btn.setObjectName("dangerBtn")
        delete_dup_btn.clicked.connect(lambda: self._delete_selected(self.dup_table))
        dup_actions.addWidget(delete_dup_btn)
        dup_layout.addLayout(dup_actions)
        self.tabs.addTab(self.dup_tab, "📂  Duplicates")

        # Tab 4: Junk Files
        self.junk_tab = QWidget()
        junk_layout = QVBoxLayout(self.junk_tab)
        junk_layout.setContentsMargins(0, 8, 0, 0)
        self.junk_table = self._create_file_table(
            ["", "Name", "Size", "Path", "Category"]
        )
        junk_layout.addWidget(self.junk_table)

        junk_actions = QHBoxLayout()
        junk_actions.addStretch()
        self.junk_count_label = QLabel("0 junk files")
        self.junk_count_label.setStyleSheet("color: #8B949E;")
        junk_actions.addWidget(self.junk_count_label)
        delete_junk_btn = QPushButton("  🗑  Delete Selected  ")
        delete_junk_btn.setObjectName("dangerBtn")
        delete_junk_btn.clicked.connect(lambda: self._delete_selected(self.junk_table))
        junk_actions.addWidget(delete_junk_btn)
        junk_layout.addLayout(junk_actions)
        self.tabs.addTab(self.junk_tab, "🗑  Junk Files")

    def _create_file_table(self, headers: list) -> QTableWidget:
        table = QTableWidget()
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setSortingEnabled(True)
        table.horizontalHeader().setStretchLastSection(True)
        table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Fixed
        )
        table.setColumnWidth(0, 40)
        table.verticalHeader().setVisible(False)
        return table

    def populate_tree(self, root_node, total_size: int = 0):
        """Build tree from FileNode."""
        self.file_tree.clear()
        if root_node is None:
            return
        if total_size == 0:
            total_size = root_node.size or 1

        self._add_tree_node(self.file_tree.invisibleRootItem(),
                            root_node, total_size)
        self.file_tree.expandToDepth(0)

    def _add_tree_node(self, parent_item, node, total_size: int, depth: int = 0):
        """Recursively add nodes to tree."""
        if depth > 3 and not node.is_dir:
            return  # limit depth for files

        icon = "📁" if node.is_dir else self._file_icon(node.ext)
        item = QTreeWidgetItem(parent_item)
        item.setText(0, f"{icon}  {node.name}")
        item.setText(1, format_size(node.size))
        item.setText(2, format_percentage(node.size, total_size))
        item.setText(3, str(node.file_count) if node.is_dir else "")
        item.setText(4, "Folder" if node.is_dir else node.ext.upper().lstrip("."))
        item.setData(0, Qt.ItemDataRole.UserRole, node.path)

        # Color-code size
        if node.size > 1024 ** 3:  # >1GB
            item.setForeground(1, QBrush(QColor("#F85149")))
        elif node.size > 100 * 1024 ** 2:  # >100MB
            item.setForeground(1, QBrush(QColor("#D29922")))

        if node.is_dir:
            # Sort children by size desc
            sorted_children = sorted(
                node.children, key=lambda x: x.size, reverse=True
            )
            for child in sorted_children[:50]:  # Limit children for perf
                self._add_tree_node(item, child, total_size, depth + 1)

    def _file_icon(self, ext: str) -> str:
        icons = {
            ".py": "🐍", ".js": "📜", ".html": "🌐", ".css": "🎨",
            ".jpg": "🖼", ".png": "🖼", ".gif": "🖼",
            ".mp4": "🎬", ".avi": "🎬", ".mkv": "🎬",
            ".mp3": "🎵", ".wav": "🎵",
            ".pdf": "📄", ".doc": "📄", ".docx": "📄",
            ".zip": "📦", ".rar": "📦", ".7z": "📦",
            ".exe": "⚙️", ".dll": "⚙️",
        }
        return icons.get(ext.lower(), "📄")

    def populate_large_files(self, large_files: list):
        """Fill the large files table."""
        self.large_table.setRowCount(0)
        self.large_table.setSortingEnabled(False)

        for f in large_files:
            row = self.large_table.rowCount()
            self.large_table.insertRow(row)

            cb = QCheckBox()
            cb_widget = QWidget()
            cb_layout = QHBoxLayout(cb_widget)
            cb_layout.addWidget(cb)
            cb_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            cb_layout.setContentsMargins(0, 0, 0, 0)
            self.large_table.setCellWidget(row, 0, cb_widget)

            self.large_table.setItem(row, 1, QTableWidgetItem(f.name))
            size_item = QTableWidgetItem(format_size(f.size))
            size_item.setData(Qt.ItemDataRole.UserRole, f.size)
            self.large_table.setItem(row, 2, size_item)
            self.large_table.setItem(row, 3, QTableWidgetItem(f.path))
            self.large_table.setItem(
                row, 4, QTableWidgetItem(format_timestamp(f.mtime))
            )

        self.large_table.setSortingEnabled(True)
        self.large_count_label.setText(f"{len(large_files)} files")
        self.status_label.setText(f"Analysis: {len(large_files)} large files found")

    def populate_duplicates(self, duplicates: list):
        """Fill the duplicates table."""
        self.dup_table.setRowCount(0)
        self.dup_table.setSortingEnabled(False)
        total = 0
        for group in duplicates:
            for i, f in enumerate(group["files"]):
                row = self.dup_table.rowCount()
                self.dup_table.insertRow(row)

                cb = QCheckBox()
                if i > 0:
                    cb.setChecked(True)  # Pre-check duplicates to delete
                cb_widget = QWidget()
                cb_layout = QHBoxLayout(cb_widget)
                cb_layout.addWidget(cb)
                cb_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
                cb_layout.setContentsMargins(0, 0, 0, 0)
                self.dup_table.setCellWidget(row, 0, cb_widget)

                name_item = QTableWidgetItem(f.name)
                if i == 0:
                    name_item.setForeground(QBrush(QColor("#3FB950")))
                self.dup_table.setItem(row, 1, name_item)
                self.dup_table.setItem(row, 2, QTableWidgetItem(format_size(f.size)))
                self.dup_table.setItem(row, 3, QTableWidgetItem(f.path))
                self.dup_table.setItem(
                    row, 4, QTableWidgetItem(group["hash"][:12])
                )
                total += 1

        self.dup_table.setSortingEnabled(True)
        wasted = sum(d["total_wasted"] for d in duplicates)
        self.dup_count_label.setText(
            f"{total} files in {len(duplicates)} groups · "
            f"Wasted: {format_size(wasted)}"
        )

    def populate_junk(self, junk: dict):
        """Fill the junk files table."""
        self.junk_table.setRowCount(0)
        self.junk_table.setSortingEnabled(False)
        total = 0
        cat_labels = {
            "temp_files": "Temporary",
            "cache_files": "Cache",
            "log_files": "Log",
            "build_artifacts": "Build Artifact",
            "junk_files": "Junk",
        }
        for key, files in junk.items():
            if not isinstance(files, list):
                continue
            for f in files:
                row = self.junk_table.rowCount()
                self.junk_table.insertRow(row)

                cb = QCheckBox()
                cb.setChecked(True)
                cb_widget = QWidget()
                cb_layout = QHBoxLayout(cb_widget)
                cb_layout.addWidget(cb)
                cb_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
                cb_layout.setContentsMargins(0, 0, 0, 0)
                self.junk_table.setCellWidget(row, 0, cb_widget)

                self.junk_table.setItem(row, 1, QTableWidgetItem(f.name))
                self.junk_table.setItem(row, 2, QTableWidgetItem(format_size(f.size)))
                self.junk_table.setItem(row, 3, QTableWidgetItem(f.path))
                self.junk_table.setItem(
                    row, 4, QTableWidgetItem(cat_labels.get(key, key))
                )
                total += 1

        self.junk_table.setSortingEnabled(True)
        self.junk_count_label.setText(
            f"{total} junk files · {format_size(junk.get('total_size', 0))}"
        )

    def _delete_selected(self, table: QTableWidget):
        """Collect checked files and emit delete signal."""
        paths = []
        for row in range(table.rowCount()):
            cb_widget = table.cellWidget(row, 0)
            if cb_widget:
                cb = cb_widget.findChild(QCheckBox)
                if cb and cb.isChecked():
                    path_item = table.item(row, 3)
                    if path_item:
                        paths.append(path_item.text())

        if not paths:
            QMessageBox.information(
                self, "No Selection",
                "No files selected for deletion."
            )
            return

        reply = QMessageBox.warning(
            self, "Confirm Deletion",
            f"Are you sure you want to delete {len(paths)} selected files?\n\n"
            "This action cannot be undone!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.delete_requested.emit(paths)
