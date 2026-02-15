"""
Disk Analyzer - Formatting Utilities
"""

import time
from datetime import datetime


def format_size(size_bytes: int) -> str:
    """Convert bytes to human-readable string."""
    if size_bytes < 0:
        return "0 B"
    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    unit_index = 0
    size = float(size_bytes)
    while size >= 1024 and unit_index < len(units) - 1:
        size /= 1024
        unit_index += 1
    if unit_index == 0:
        return f"{int(size)} B"
    return f"{size:.2f} {units[unit_index]}"


def format_percentage(value: float, total: float) -> str:
    """Return 'XX.X%' string."""
    if total == 0:
        return "0.0%"
    return f"{(value / total) * 100:.1f}%"


def format_time_elapsed(seconds: float) -> str:
    """Convert seconds to a compact elapsed-time string."""
    if seconds < 60:
        return f"{seconds:.1f}s"
    minutes = int(seconds // 60)
    secs = seconds % 60
    if minutes < 60:
        return f"{minutes}m {secs:.0f}s"
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours}h {mins}m"


def format_count(count: int) -> str:
    """Format a large number with commas."""
    return f"{count:,}"


def format_timestamp(ts: float) -> str:
    """Convert a UNIX timestamp to human-readable datetime."""
    try:
        return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M")
    except (OSError, ValueError):
        return "Unknown"
