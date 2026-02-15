"""
Disk Analyzer - Multithreaded Disk Scanner
Recursively walks the filesystem and builds a hierarchical size tree.
"""

import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable, Optional
from logger import log
from config import MAX_SCAN_DEPTH, SCAN_THREAD_COUNT


class FileNode:
    """Represents a file or folder in the scan tree."""
    __slots__ = ("name", "path", "size", "is_dir", "children",
                 "file_count", "ext", "mtime")

    def __init__(self, name: str, path: str, size: int = 0,
                 is_dir: bool = False, ext: str = "", mtime: float = 0.0):
        self.name = name
        self.path = path
        self.size = size
        self.is_dir = is_dir
        self.children: list["FileNode"] = []
        self.file_count = 0
        self.ext = ext.lower()
        self.mtime = mtime

    def to_dict(self) -> dict:
        d = {
            "name": self.name,
            "path": self.path,
            "size": self.size,
            "is_dir": self.is_dir,
            "file_count": self.file_count,
            "ext": self.ext,
            "mtime": self.mtime,
        }
        if self.children:
            d["children"] = [c.to_dict() for c in self.children]
        return d


class DiskScanner:
    """
    Scans a drive/folder and returns a tree of FileNode objects with sizes.
    Supports progress callbacks and cancellation.
    """

    def __init__(self):
        self.total_files = 0
        self.total_dirs = 0
        self.total_size = 0
        self.errors: list[str] = []
        self._start_time = 0.0

    def scan(
        self,
        root_path: str,
        progress_callback: Optional[Callable[[int, str], None]] = None,
        cancel_check: Optional[Callable[[], bool]] = None,
    ) -> dict:
        """
        Scan root_path and return a result dict containing:
          - root: FileNode tree
          - stats: summary statistics
          - errors: list of paths that couldn't be read
        """
        self.total_files = 0
        self.total_dirs = 0
        self.total_size = 0
        self.errors = []
        self._start_time = time.time()

        log.info(f"Starting scan of: {root_path}")

        if progress_callback:
            progress_callback(0, f"Scanning {root_path}...")

        root_node = self._scan_directory(
            root_path, depth=0,
            progress_callback=progress_callback,
            cancel_check=cancel_check,
        )

        elapsed = time.time() - self._start_time
        log.info(
            f"Scan complete: {self.total_files:,} files, "
            f"{self.total_dirs:,} dirs, {self.total_size:,} bytes "
            f"in {elapsed:.1f}s"
        )

        if progress_callback:
            progress_callback(100, "Scan complete!")

        return {
            "root": root_node,
            "stats": {
                "total_files": self.total_files,
                "total_dirs": self.total_dirs,
                "total_size": self.total_size,
                "elapsed": elapsed,
                "path": root_path,
            },
            "errors": self.errors,
        }

    def _scan_directory(
        self,
        dir_path: str,
        depth: int = 0,
        progress_callback=None,
        cancel_check=None,
    ) -> FileNode:
        """Recursively scan a directory."""
        dir_name = os.path.basename(dir_path) or dir_path
        node = FileNode(name=dir_name, path=dir_path, is_dir=True)
        self.total_dirs += 1

        if depth >= MAX_SCAN_DEPTH:
            return node

        if cancel_check and cancel_check():
            return node

        try:
            entries = list(os.scandir(dir_path))
        except PermissionError:
            self.errors.append(f"Permission denied: {dir_path}")
            log.debug(f"Permission denied: {dir_path}")
            return node
        except OSError as e:
            self.errors.append(f"OS error scanning {dir_path}: {e}")
            log.debug(f"OS error: {dir_path} - {e}")
            return node

        subdirs = []
        for entry in entries:
            if cancel_check and cancel_check():
                break
            try:
                if entry.is_file(follow_symlinks=False):
                    stat = entry.stat(follow_symlinks=False)
                    fnode = FileNode(
                        name=entry.name,
                        path=entry.path,
                        size=stat.st_size,
                        is_dir=False,
                        ext=os.path.splitext(entry.name)[1],
                        mtime=stat.st_mtime,
                    )
                    node.children.append(fnode)
                    node.size += stat.st_size
                    node.file_count += 1
                    self.total_files += 1
                    self.total_size += stat.st_size

                    # Periodic progress updates
                    if progress_callback and self.total_files % 500 == 0:
                        elapsed = time.time() - self._start_time
                        progress_callback(
                            min(95, self.total_files // 100),
                            f"Scanned {self.total_files:,} files "
                            f"({self.total_dirs:,} dirs) - {elapsed:.0f}s",
                        )

                elif entry.is_dir(follow_symlinks=False):
                    subdirs.append(entry.path)
            except (PermissionError, OSError):
                self.errors.append(f"Cannot read: {entry.path}")

        # Scan subdirectories - use threading at depth 0/1 only
        if depth <= 1 and len(subdirs) > 2:
            self._scan_subdirs_threaded(
                node, subdirs, depth, progress_callback, cancel_check
            )
        else:
            for sd in subdirs:
                if cancel_check and cancel_check():
                    break
                child = self._scan_directory(
                    sd, depth + 1, progress_callback, cancel_check
                )
                node.children.append(child)
                node.size += child.size
                node.file_count += child.file_count

        return node

    def _scan_subdirs_threaded(self, parent_node, subdirs, depth,
                                progress_callback, cancel_check):
        """Scan subdirectories in parallel using a thread pool."""
        with ThreadPoolExecutor(max_workers=SCAN_THREAD_COUNT) as pool:
            futures = {}
            for sd in subdirs:
                if cancel_check and cancel_check():
                    break
                fut = pool.submit(
                    self._scan_directory, sd, depth + 1,
                    progress_callback, cancel_check,
                )
                futures[fut] = sd

            for fut in as_completed(futures):
                try:
                    child = fut.result()
                    parent_node.children.append(child)
                    parent_node.size += child.size
                    parent_node.file_count += child.file_count
                except Exception as e:
                    self.errors.append(f"Thread error for {futures[fut]}: {e}")

    def get_all_files(self, node: FileNode) -> list[FileNode]:
        """Flatten the tree to a list of file nodes."""
        files = []
        if not node.is_dir:
            files.append(node)
        for child in node.children:
            files.extend(self.get_all_files(child))
        return files
