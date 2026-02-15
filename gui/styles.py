"""
Disk Analyzer - Dark Mode QSS Stylesheet
Premium dark theme with accent gradients and modern styling.
"""

DARK_STYLESHEET = """
/* ─── Global ──────────────────────────────────────────────────── */
QWidget {
    background-color: #0D1117;
    color: #E6EDF3;
    font-family: 'Segoe UI', 'Inter', 'Roboto', sans-serif;
    font-size: 13px;
}

QMainWindow {
    background-color: #0D1117;
}

/* ─── Sidebar ─────────────────────────────────────────────────── */
#sidebar {
    background-color: #0D1117;
    border-right: 1px solid #30363D;
    min-width: 220px;
    max-width: 220px;
}

#sidebarTitle {
    font-size: 20px;
    font-weight: bold;
    color: #58A6FF;
    padding: 20px 15px 10px 15px;
}

#sidebarSubtitle {
    font-size: 11px;
    color: #6E7681;
    padding: 0px 15px 15px 15px;
}

QPushButton#navBtn {
    background-color: transparent;
    color: #8B949E;
    border: none;
    border-radius: 8px;
    padding: 12px 18px;
    text-align: left;
    font-size: 14px;
    font-weight: 500;
    margin: 2px 10px;
}

QPushButton#navBtn:hover {
    background-color: #161B22;
    color: #E6EDF3;
}

QPushButton#navBtn:checked,
QPushButton#navBtn[active="true"] {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(99, 102, 241, 0.25),
        stop:1 rgba(139, 92, 246, 0.15));
    color: #A78BFA;
    border-left: 3px solid #8B5CF6;
}

/* ─── Cards ───────────────────────────────────────────────────── */
QFrame#card {
    background-color: #161B22;
    border: 1px solid #30363D;
    border-radius: 12px;
    padding: 16px;
}

QFrame#card:hover {
    border-color: #484F58;
    background-color: #1C2333;
}

QFrame#accentCard {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 rgba(99, 102, 241, 0.15),
        stop:1 rgba(139, 92, 246, 0.10));
    border: 1px solid rgba(139, 92, 246, 0.3);
    border-radius: 12px;
    padding: 16px;
}

/* ─── Buttons ─────────────────────────────────────────────────── */
QPushButton#primaryBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #6366F1, stop:1 #8B5CF6);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 24px;
    font-weight: 600;
    font-size: 13px;
}

QPushButton#primaryBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #7C3AED, stop:1 #A78BFA);
}

QPushButton#primaryBtn:pressed {
    background: #4F46E5;
}

QPushButton#primaryBtn:disabled {
    background: #30363D;
    color: #6E7681;
}

QPushButton#dangerBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #DC2626, stop:1 #EF4444);
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 24px;
    font-weight: 600;
}

QPushButton#dangerBtn:hover {
    background: #B91C1C;
}

QPushButton#secondaryBtn {
    background-color: #21262D;
    color: #E6EDF3;
    border: 1px solid #30363D;
    border-radius: 8px;
    padding: 10px 24px;
    font-weight: 500;
}

QPushButton#secondaryBtn:hover {
    background-color: #30363D;
    border-color: #484F58;
}

/* ─── Tree View ───────────────────────────────────────────────── */
QTreeView, QTableView {
    background-color: #0D1117;
    alternate-background-color: #161B22;
    border: 1px solid #30363D;
    border-radius: 8px;
    gridline-color: #21262D;
    outline: none;
}

QTreeView::item, QTableView::item {
    padding: 6px 8px;
    border-bottom: 1px solid #21262D;
}

QTreeView::item:selected, QTableView::item:selected {
    background: rgba(99, 102, 241, 0.2);
    color: #E6EDF3;
}

QTreeView::item:hover, QTableView::item:hover {
    background: rgba(88, 166, 255, 0.08);
}

QTreeView::branch:has-children:!has-siblings:closed,
QTreeView::branch:closed:has-children:has-siblings {
    image: none;
    border-image: none;
}

QTreeView::branch:open:has-children:!has-siblings,
QTreeView::branch:open:has-children:has-siblings {
    image: none;
    border-image: none;
}

QHeaderView {
    background-color: #161B22;
    border: none;
}

QHeaderView::section {
    background-color: #161B22;
    color: #8B949E;
    padding: 8px 12px;
    border: none;
    border-bottom: 2px solid #30363D;
    font-weight: 600;
    font-size: 12px;
    text-transform: uppercase;
}

/* ─── Scroll Bars ─────────────────────────────────────────────── */
QScrollBar:vertical {
    background-color: #0D1117;
    width: 10px;
    margin: 0;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background-color: #30363D;
    min-height: 30px;
    border-radius: 5px;
}

QScrollBar::handle:vertical:hover {
    background-color: #484F58;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    background-color: #0D1117;
    height: 10px;
    margin: 0;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background-color: #30363D;
    min-width: 30px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #484F58;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
}

/* ─── Tab Widget ──────────────────────────────────────────────── */
QTabWidget::pane {
    border: 1px solid #30363D;
    border-radius: 8px;
    background-color: #0D1117;
    top: -1px;
}

QTabBar::tab {
    background-color: transparent;
    color: #8B949E;
    padding: 10px 20px;
    border: none;
    border-bottom: 2px solid transparent;
    font-weight: 500;
    margin-right: 4px;
}

QTabBar::tab:selected {
    color: #A78BFA;
    border-bottom: 2px solid #8B5CF6;
}

QTabBar::tab:hover:!selected {
    color: #E6EDF3;
    border-bottom: 2px solid #484F58;
}

/* ─── Progress Bar ────────────────────────────────────────────── */
QProgressBar {
    background-color: #21262D;
    border: none;
    border-radius: 6px;
    height: 12px;
    text-align: center;
    color: transparent;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #6366F1, stop:1 #8B5CF6);
    border-radius: 6px;
}

/* ─── Labels ──────────────────────────────────────────────────── */
QLabel#heading {
    font-size: 22px;
    font-weight: bold;
    color: #E6EDF3;
}

QLabel#subheading {
    font-size: 14px;
    color: #8B949E;
}

QLabel#statValue {
    font-size: 28px;
    font-weight: bold;
    color: #E6EDF3;
}

QLabel#statLabel {
    font-size: 11px;
    color: #6E7681;
    text-transform: uppercase;
    letter-spacing: 1px;
}

QLabel#accentLabel {
    color: #A78BFA;
    font-weight: 600;
}

/* ─── ComboBox ────────────────────────────────────────────────── */
QComboBox {
    background-color: #21262D;
    border: 1px solid #30363D;
    border-radius: 8px;
    padding: 8px 12px;
    color: #E6EDF3;
    min-width: 120px;
}

QComboBox:hover {
    border-color: #484F58;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
}

QComboBox QAbstractItemView {
    background-color: #161B22;
    border: 1px solid #30363D;
    color: #E6EDF3;
    selection-background-color: rgba(99, 102, 241, 0.3);
    outline: none;
}

/* ─── Line Edit ───────────────────────────────────────────────── */
QLineEdit {
    background-color: #21262D;
    border: 1px solid #30363D;
    border-radius: 8px;
    padding: 8px 12px;
    color: #E6EDF3;
}

QLineEdit:focus {
    border-color: #8B5CF6;
}

/* ─── SpinBox ──────────────────────────────────────────────────── */
QSpinBox {
    background-color: #21262D;
    border: 1px solid #30363D;
    border-radius: 8px;
    padding: 8px 12px;
    color: #E6EDF3;
}

/* ─── Check Box ────────────────────────────────────────────────── */
QCheckBox {
    spacing: 8px;
    color: #E6EDF3;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid #484F58;
    background-color: #21262D;
}

QCheckBox::indicator:checked {
    background-color: #8B5CF6;
    border-color: #8B5CF6;
}

/* ─── Status Bar ──────────────────────────────────────────────── */
QStatusBar {
    background-color: #0D1117;
    border-top: 1px solid #21262D;
    color: #6E7681;
    font-size: 12px;
}

/* ─── Tool Tip ────────────────────────────────────────────────── */
QToolTip {
    background-color: #1C2333;
    color: #E6EDF3;
    border: 1px solid #30363D;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12px;
}

/* ─── Message Box ─────────────────────────────────────────────── */
QMessageBox {
    background-color: #161B22;
}

QMessageBox QLabel {
    color: #E6EDF3;
}

/* ─── Group Box ───────────────────────────────────────────────── */
QGroupBox {
    border: 1px solid #30363D;
    border-radius: 8px;
    margin-top: 16px;
    padding-top: 20px;
    font-weight: 600;
    color: #8B949E;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 16px;
    padding: 0 8px;
}

/* ─── Splitter ────────────────────────────────────────────────── */
QSplitter::handle {
    background-color: #30363D;
    height: 2px;
}
"""
