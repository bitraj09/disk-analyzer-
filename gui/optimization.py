"""
Disk Analyzer - Optimization Suggestions Page
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QScrollArea,
    QFrame, QPushButton, QMessageBox, QProgressBar,
)
from PyQt6.QtCore import Qt, pyqtSignal
from gui.widgets import SectionHeader, StyledCard, SuggestionCard
from utils.formatting import format_size
from logger import log


class OptimizationPage(QWidget):
    """Displays optimization suggestions and allows applying them."""
    cleanup_requested = pyqtSignal(object)  # emits Suggestion object

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 20)
        layout.setSpacing(16)

        header = SectionHeader(
            "Smart Optimization",
            "AI-powered cleanup suggestions to reclaim disk space"
        )
        layout.addWidget(header)

        # Summary bar
        summary_frame = StyledCard(accent=True)
        summary_layout = QHBoxLayout(summary_frame)
        summary_layout.setContentsMargins(20, 16, 20, 16)

        self.summary_icon = QLabel("🧠")
        self.summary_icon.setStyleSheet("font-size: 28px;")
        summary_layout.addWidget(self.summary_icon)

        summary_text = QVBoxLayout()
        self.summary_title = QLabel("Scan a drive to generate suggestions")
        self.summary_title.setStyleSheet(
            "font-size: 16px; font-weight: bold; color: #E6EDF3;"
        )
        summary_text.addWidget(self.summary_title)

        self.summary_detail = QLabel("Suggestions will appear here after scanning.")
        self.summary_detail.setStyleSheet("font-size: 13px; color: #8B949E;")
        summary_text.addWidget(self.summary_detail)
        summary_layout.addLayout(summary_text, 1)

        self.total_savings_label = QLabel("")
        self.total_savings_label.setStyleSheet(
            "font-size: 22px; font-weight: bold; color: #3FB950;"
        )
        summary_layout.addWidget(self.total_savings_label)
        layout.addWidget(summary_frame)

        # Suggestions scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll_widget = QWidget()
        self.suggestions_layout = QVBoxLayout(scroll_widget)
        self.suggestions_layout.setContentsMargins(0, 0, 0, 0)
        self.suggestions_layout.setSpacing(12)
        self.suggestions_layout.addStretch()
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll, 1)

    def populate_suggestions(self, suggestions: list):
        """Load suggestion cards."""
        # Clear existing
        while self.suggestions_layout.count() > 1:
            item = self.suggestions_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not suggestions:
            self.summary_title.setText("No suggestions available")
            self.summary_detail.setText("Your storage looks clean! 🎉")
            self.total_savings_label.setText("")
            return

        total_savings = sum(s.savings for s in suggestions)
        self.summary_title.setText(
            f"{len(suggestions)} optimization suggestions found"
        )
        self.summary_detail.setText(
            f"Apply suggestions below to optimize your storage."
        )
        self.total_savings_label.setText(
            f"💰 {format_size(total_savings)}"
        )

        for i, suggestion in enumerate(suggestions):
            card = SuggestionCard(suggestion)
            card.apply_clicked.connect(self._on_apply)
            self.suggestions_layout.insertWidget(
                self.suggestions_layout.count() - 1, card
            )

    def _on_apply(self, suggestion):
        """Handle apply button click with confirmation."""
        reply = QMessageBox.warning(
            self,
            f"Apply: {suggestion.title}",
            f"This will delete {len(suggestion.files)} files to free "
            f"{format_size(suggestion.savings)}.\n\n"
            f"Risk Level: {suggestion.risk}\n\n"
            "Are you sure?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            # Double confirm for medium+ risk
            if suggestion.risk in ("MEDIUM", "HIGH", "CRITICAL"):
                reply2 = QMessageBox.critical(
                    self,
                    "⚠️ Final Confirmation",
                    f"This is a {suggestion.risk} risk operation.\n\n"
                    "Files will be PERMANENTLY deleted. Continue?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No,
                )
                if reply2 != QMessageBox.StandardButton.Yes:
                    return

            self.cleanup_requested.emit(suggestion)
