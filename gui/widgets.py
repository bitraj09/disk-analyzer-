"""
Disk Analyzer - Reusable Styled Widgets
"""

from PyQt6.QtWidgets import (
    QFrame, QPushButton, QLabel, QVBoxLayout, QHBoxLayout,
    QProgressBar, QGraphicsDropShadowEffect, QWidget, QSizePolicy,
)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtSignal, QSize
from PyQt6.QtGui import QColor, QFont


class StyledCard(QFrame):
    """Rounded-corner card frame with subtle border."""

    def __init__(self, parent=None, accent: bool = False):
        super().__init__(parent)
        self.setObjectName("accentCard" if accent else "card")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)


class StatCard(StyledCard):
    """Card displaying a stat value with a label."""

    def __init__(self, label: str, value: str = "—", icon: str = "",
                 parent=None, accent: bool = False):
        super().__init__(parent, accent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(6)

        if icon:
            icon_label = QLabel(icon)
            icon_label.setStyleSheet("font-size: 24px;")
            layout.addWidget(icon_label)

        self.value_label = QLabel(value)
        self.value_label.setObjectName("statValue")
        layout.addWidget(self.value_label)

        self.label = QLabel(label)
        self.label.setObjectName("statLabel")
        layout.addWidget(self.label)

    def set_value(self, value: str):
        self.value_label.setText(value)


class DriveCard(QFrame):
    """Clickable card showing drive info with usage bar."""
    clicked = pyqtSignal(str)  # emits drive letter/path

    def __init__(self, drive_letter: str, total: int, used: int,
                 free: int, percent: float, fstype: str = "",
                 parent=None):
        super().__init__(parent)
        self.drive_letter = drive_letter
        self.setObjectName("card")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(130)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)

        # Header row
        header = QHBoxLayout()
        drive_icon = QLabel("💿")
        drive_icon.setStyleSheet("font-size: 22px;")
        header.addWidget(drive_icon)

        drive_name = QLabel(f"  {drive_letter}")
        drive_name.setStyleSheet("font-size: 17px; font-weight: bold; color: #E6EDF3;")
        header.addWidget(drive_name)

        fs_label = QLabel(fstype)
        fs_label.setStyleSheet("font-size: 11px; color: #6E7681; padding: 3px 8px; "
                               "background: #21262D; border-radius: 4px;")
        header.addStretch()
        header.addWidget(fs_label)
        layout.addLayout(header)

        # Usage bar
        self.progress = QProgressBar()
        self.progress.setValue(int(percent))
        self.progress.setFixedHeight(10)
        if percent > 90:
            self.progress.setStyleSheet(
                "QProgressBar::chunk { background: qlineargradient("
                "x1:0,y1:0,x2:1,y2:0, stop:0 #DC2626, stop:1 #EF4444); border-radius: 5px; }"
            )
        elif percent > 75:
            self.progress.setStyleSheet(
                "QProgressBar::chunk { background: qlineargradient("
                "x1:0,y1:0,x2:1,y2:0, stop:0 #D97706, stop:1 #F59E0B); border-radius: 5px; }"
            )
        layout.addWidget(self.progress)

        # Size info
        from utils.formatting import format_size
        info = QHBoxLayout()
        used_label = QLabel(f"Used: {format_size(used)}")
        used_label.setStyleSheet("font-size: 12px; color: #8B949E;")
        free_label = QLabel(f"Free: {format_size(free)}")
        free_label.setStyleSheet("font-size: 12px; color: #3FB950;")
        total_label = QLabel(f"Total: {format_size(total)}")
        total_label.setStyleSheet("font-size: 12px; color: #6E7681;")
        info.addWidget(used_label)
        info.addStretch()
        info.addWidget(free_label)
        info.addStretch()
        info.addWidget(total_label)
        layout.addLayout(info)

    def mousePressEvent(self, event):
        self.clicked.emit(self.drive_letter)
        super().mousePressEvent(event)


class SuggestionCard(StyledCard):
    """Card for optimization suggestions."""
    apply_clicked = pyqtSignal(object)  # emits the suggestion object

    def __init__(self, suggestion, parent=None):
        super().__init__(parent, accent=False)
        self.suggestion = suggestion
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)

        # Header
        header = QHBoxLayout()
        icon_lbl = QLabel(suggestion.icon)
        icon_lbl.setStyleSheet("font-size: 22px;")
        header.addWidget(icon_lbl)

        title_lbl = QLabel(f"  {suggestion.title}")
        title_lbl.setStyleSheet("font-size: 15px; font-weight: bold; color: #E6EDF3;")
        title_lbl.setWordWrap(True)
        header.addWidget(title_lbl, 1)

        # Risk badge
        risk_colors = {
            "LOW": ("#3FB950", "#0D1117"),
            "MEDIUM": ("#D29922", "#0D1117"),
            "HIGH": ("#F85149", "#FFFFFF"),
            "CRITICAL": ("#9C27B0", "#FFFFFF"),
        }
        bg, fg = risk_colors.get(suggestion.risk, ("#6E7681", "#E6EDF3"))
        risk_badge = QLabel(f" {suggestion.risk} ")
        risk_badge.setStyleSheet(
            f"font-size: 10px; font-weight: bold; color: {fg}; "
            f"background: {bg}; border-radius: 4px; padding: 3px 8px;"
        )
        header.addWidget(risk_badge)
        layout.addLayout(header)

        # Description
        desc = QLabel(suggestion.description)
        desc.setStyleSheet("font-size: 12px; color: #8B949E;")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        # Footer
        from utils.formatting import format_size
        footer = QHBoxLayout()
        savings_lbl = QLabel(f"💰 Potential savings: {format_size(suggestion.savings)}")
        savings_lbl.setStyleSheet("font-size: 13px; color: #3FB950; font-weight: 600;")
        footer.addWidget(savings_lbl)
        footer.addStretch()

        apply_btn = QPushButton("  Apply  ")
        apply_btn.setObjectName("primaryBtn")
        apply_btn.clicked.connect(lambda: self.apply_clicked.emit(self.suggestion))
        footer.addWidget(apply_btn)
        layout.addLayout(footer)


class SectionHeader(QWidget):
    """Page section header with title and optional action button."""

    def __init__(self, title: str, subtitle: str = "", parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 8)
        layout.setSpacing(2)

        title_lbl = QLabel(title)
        title_lbl.setObjectName("heading")
        layout.addWidget(title_lbl)

        if subtitle:
            sub_lbl = QLabel(subtitle)
            sub_lbl.setObjectName("subheading")
            layout.addWidget(sub_lbl)
