"""
Disk Analyzer - Configuration & Constants
"""

import os
import tempfile

# ─── Scan Settings ────────────────────────────────────────────────
LARGE_FILE_THRESHOLD = 100 * 1024 * 1024  # 100 MB
HASH_CHUNK_SIZE = 8192  # 8 KB for initial hash comparison
MAX_SCAN_DEPTH = 50  # Maximum recursion depth
SCAN_THREAD_COUNT = 4  # Number of parallel scan threads

# ─── File Categories ─────────────────────────────────────────────
FILE_CATEGORIES = {
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".xls",
                  ".xlsx", ".ppt", ".pptx", ".csv", ".md"],
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".ico",
               ".webp", ".tiff", ".raw", ".psd"],
    "Videos": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv", ".webm",
               ".m4v", ".mpg", ".mpeg"],
    "Audio": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"],
    "Code": [".py", ".js", ".ts", ".html", ".css", ".java", ".cpp", ".c",
             ".h", ".cs", ".go", ".rs", ".rb", ".php", ".swift", ".kt"],
    "Executables": [".exe", ".msi", ".dll", ".bat", ".cmd", ".ps1", ".sh"],
    "Databases": [".db", ".sqlite", ".sql", ".mdb", ".accdb"],
    "Fonts": [".ttf", ".otf", ".woff", ".woff2"],
    "System": [".sys", ".ini", ".cfg", ".reg", ".dat"],
}

# ─── Junk / Temp / Cache Patterns ────────────────────────────────
JUNK_EXTENSIONS = [
    ".tmp", ".temp", ".log", ".bak", ".old", ".swp", ".swo",
    ".pyc", ".pyo", ".class", ".o", ".obj", ".cache",
    ".dmp", ".dump", ".err", ".crash",
]

JUNK_FILENAMES = [
    "Thumbs.db", "desktop.ini", ".DS_Store", "thumbcache_*.db",
    "~$*", "*.~*",
]

JUNK_DIRECTORIES = [
    "__pycache__", ".cache", ".tmp", "node_modules", ".tox",
    "build", "dist", "*.egg-info", ".pytest_cache", ".mypy_cache",
    ".sass-cache",
]

TEMP_DIRECTORIES = [
    tempfile.gettempdir(),
    os.path.join(os.environ.get("LOCALAPPDATA", ""), "Temp"),
    os.path.join(os.environ.get("APPDATA", ""), "Local", "Temp"),
]

BROWSER_CACHE_PATHS = [
    os.path.join(os.environ.get("LOCALAPPDATA", ""),
                 "Google", "Chrome", "User Data", "Default", "Cache"),
    os.path.join(os.environ.get("LOCALAPPDATA", ""),
                 "Microsoft", "Edge", "User Data", "Default", "Cache"),
    os.path.join(os.environ.get("APPDATA", ""),
                 "Mozilla", "Firefox", "Profiles"),
]

# ─── Risk Levels ─────────────────────────────────────────────────
RISK_LEVELS = {
    "LOW": {"label": "Low Risk", "color": "#4CAF50"},
    "MEDIUM": {"label": "Medium Risk", "color": "#FF9800"},
    "HIGH": {"label": "High Risk", "color": "#F44336"},
    "CRITICAL": {"label": "Critical", "color": "#9C27B0"},
}

# ─── UI Colors (Dark Theme) ──────────────────────────────────────
COLORS = {
    "bg_primary": "#0D1117",
    "bg_secondary": "#161B22",
    "bg_card": "#1C2333",
    "bg_hover": "#252D3A",
    "accent_primary": "#58A6FF",
    "accent_secondary": "#7C3AED",
    "accent_gradient_start": "#6366F1",
    "accent_gradient_end": "#8B5CF6",
    "text_primary": "#E6EDF3",
    "text_secondary": "#8B949E",
    "text_muted": "#6E7681",
    "border": "#30363D",
    "success": "#3FB950",
    "warning": "#D29922",
    "error": "#F85149",
    "info": "#58A6FF",
}

# ─── Logging ─────────────────────────────────────────────────────
LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
LOG_FILE = os.path.join(LOG_DIR, "app.log")
LOG_MAX_BYTES = 5 * 1024 * 1024  # 5 MB
LOG_BACKUP_COUNT = 3

# ─── App Metadata ────────────────────────────────────────────────
APP_NAME = "DiskVision Pro"
APP_VERSION = "1.0.0"
APP_AUTHOR = "DiskVision"
WINDOW_MIN_WIDTH = 1200
WINDOW_MIN_HEIGHT = 750
