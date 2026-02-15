"""
Disk Analyzer - QThread Worker Base Classes
"""

import traceback
from PyQt6.QtCore import QThread, pyqtSignal, QObject


class WorkerSignals(QObject):
    """Signals emitted by worker threads."""
    started = pyqtSignal()
    progress = pyqtSignal(int, str)          # percent, message
    result = pyqtSignal(object)              # any result payload
    error = pyqtSignal(str)                  # error message
    finished = pyqtSignal()


class WorkerThread(QThread):
    """
    Generic worker thread with signal-based reporting.
    Subclass and override `run_task()`.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.signals = WorkerSignals()
        self._is_cancelled = False

    def cancel(self):
        """Request cancellation."""
        self._is_cancelled = True

    @property
    def is_cancelled(self) -> bool:
        return self._is_cancelled

    def run(self):
        self.signals.started.emit()
        try:
            result = self.run_task()
            if not self._is_cancelled:
                self.signals.result.emit(result)
        except Exception as e:
            tb = traceback.format_exc()
            self.signals.error.emit(f"{e}\n{tb}")
        finally:
            self.signals.finished.emit()

    def run_task(self):
        """Override in subclass. Return the result object."""
        raise NotImplementedError


class ScanWorker(WorkerThread):
    """Worker thread for disk scanning."""

    def __init__(self, scanner, drive_path: str, parent=None):
        super().__init__(parent)
        self.scanner = scanner
        self.drive_path = drive_path

    def run_task(self):
        return self.scanner.scan(
            self.drive_path,
            progress_callback=self._on_progress,
            cancel_check=lambda: self.is_cancelled,
        )

    def _on_progress(self, percent: int, message: str):
        self.signals.progress.emit(percent, message)


class AnalysisWorker(WorkerThread):
    """Worker thread for post-scan analysis (duplicates, junk, etc.)."""

    def __init__(self, analysis_func, scan_data, parent=None):
        super().__init__(parent)
        self.analysis_func = analysis_func
        self.scan_data = scan_data

    def run_task(self):
        return self.analysis_func(
            self.scan_data,
            cancel_check=lambda: self.is_cancelled,
        )
