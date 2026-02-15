"""
Disk Analyzer - Admin Privilege Helper (Windows)
"""

import sys
import ctypes
import os
from logger import log


def is_admin() -> bool:
    """Check if the current process has admin privileges."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def run_as_admin(argv=None):
    """Re-launch the current script with admin privileges via UAC prompt."""
    if argv is None:
        argv = sys.argv
    executable = sys.executable
    params = " ".join(f'"{arg}"' for arg in argv)
    log.info("Requesting admin elevation...")
    try:
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", executable, params, None, 1
        )
    except Exception as e:
        log.error(f"Failed to elevate privileges: {e}")
        return False
    return True


def requires_admin(func):
    """Decorator – warns and blocks if the operation needs admin but doesn't have it."""
    def wrapper(*args, **kwargs):
        if not is_admin():
            log.warning(f"Operation '{func.__name__}' requires admin privileges.")
            raise PermissionError(
                f"'{func.__name__}' requires administrator privileges. "
                "Please restart the application as administrator."
            )
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    wrapper.__doc__ = func.__doc__
    return wrapper
