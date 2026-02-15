"""
Disk Analyzer - Matplotlib Charts Embedded in Qt
"""

import matplotlib
matplotlib.use("QtAgg")

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
from PyQt6.QtWidgets import QVBoxLayout, QWidget, QSizePolicy


# Dark theme for matplotlib
CHART_COLORS = [
    "#6366F1", "#8B5CF6", "#A78BFA", "#C084FC",
    "#58A6FF", "#3FB950", "#D29922", "#F85149",
    "#F97316", "#EC4899", "#14B8A6", "#64748B",
]

CHART_BG = "#0D1117"
CHART_TEXT = "#8B949E"
CHART_FACE = "#161B22"


class PieChartWidget(QWidget):
    """Interactive pie chart for disk usage categories."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.figure = Figure(figsize=(5, 4), facecolor=CHART_BG)
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.canvas)

    def update_chart(self, data: dict, title: str = "Storage by Category"):
        """
        data: {category_name: size_in_bytes, ...}
        """
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.set_facecolor(CHART_BG)

        if not data:
            ax.text(0.5, 0.5, "No data", ha="center", va="center",
                    color=CHART_TEXT, fontsize=14, transform=ax.transAxes)
            self.canvas.draw()
            return

        # Filter out tiny slices for readability
        total = sum(data.values())
        threshold = total * 0.02  # 2%
        filtered = {}
        other = 0
        for k, v in sorted(data.items(), key=lambda x: x[1], reverse=True):
            if v >= threshold:
                filtered[k] = v
            else:
                other += v
        if other > 0:
            filtered["Other"] = other

        labels = list(filtered.keys())
        sizes = list(filtered.values())
        colors = CHART_COLORS[:len(labels)]

        wedges, texts, autotexts = ax.pie(
            sizes, labels=None, autopct="%1.1f%%",
            colors=colors, startangle=90,
            pctdistance=0.82,
            wedgeprops=dict(width=0.45, edgecolor=CHART_BG, linewidth=2),
        )

        for t in autotexts:
            t.set_color("#E6EDF3")
            t.set_fontsize(9)
            t.set_fontweight("bold")

        ax.legend(
            wedges, labels,
            loc="center left", bbox_to_anchor=(1, 0, 0.5, 1),
            fontsize=9, frameon=False,
            labelcolor=CHART_TEXT,
        )

        ax.set_title(title, color="#E6EDF3", fontsize=14, fontweight="bold", pad=12)
        self.figure.subplots_adjust(left=0.05, right=0.70, top=0.90, bottom=0.05)
        self.canvas.draw()


class BarChartWidget(QWidget):
    """Horizontal bar chart for top folders / categories."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.figure = Figure(figsize=(6, 4), facecolor=CHART_BG)
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.canvas)

    def update_chart(self, names: list, sizes: list,
                     title: str = "Top Folders by Size"):
        """
        names: list of folder/category names
        sizes: list of sizes in bytes (same order)
        """
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        ax.set_facecolor(CHART_BG)

        if not names:
            ax.text(0.5, 0.5, "No data", ha="center", va="center",
                    color=CHART_TEXT, fontsize=14, transform=ax.transAxes)
            self.canvas.draw()
            return

        # Show top 10 max
        names = list(reversed(names[:10]))
        sizes = list(reversed(sizes[:10]))

        # Convert to GB for display
        sizes_gb = [s / (1024 ** 3) for s in sizes]

        # Truncate names
        short_names = [
            (n[:25] + "...") if len(n) > 28 else n for n in names
        ]

        colors = [CHART_COLORS[i % len(CHART_COLORS)] for i in range(len(names))]

        bars = ax.barh(short_names, sizes_gb, color=colors, height=0.6,
                       edgecolor=CHART_BG, linewidth=1)

        ax.set_xlabel("Size (GB)", color=CHART_TEXT, fontsize=10)
        ax.set_title(title, color="#E6EDF3", fontsize=14, fontweight="bold", pad=12)
        ax.tick_params(colors=CHART_TEXT, labelsize=9)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["bottom"].set_color("#30363D")
        ax.spines["left"].set_color("#30363D")
        ax.xaxis.label.set_color(CHART_TEXT)

        # Value labels on bars
        for bar, val in zip(bars, sizes_gb):
            ax.text(
                bar.get_width() + max(sizes_gb) * 0.02,
                bar.get_y() + bar.get_height() / 2,
                f"{val:.2f} GB",
                va="center", color="#E6EDF3", fontsize=9,
            )

        self.figure.subplots_adjust(left=0.30, right=0.88, top=0.90, bottom=0.12)
        self.canvas.draw()
