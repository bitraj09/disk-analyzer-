"""
Disk Analyzer - Junk / Temp / Cache File Detector
"""

import os
import fnmatch
from typing import Optional, Callable
from config import (
    JUNK_EXTENSIONS, JUNK_FILENAMES, JUNK_DIRECTORIES,
    TEMP_DIRECTORIES, BROWSER_CACHE_PATHS,
)
from core.scanner import FileNode
from logger import log


class JunkDetector:
    """Detects temp, cache, log, and junk files."""

    def detect(
        self,
        scan_result: dict,
        cancel_check: Optional[Callable[[], bool]] = None,
    ) -> dict:
        """
        Analyze files and return categorized junk:
        {
            "temp_files": [...],
            "cache_files": [...],
            "log_files": [...],
            "junk_files": [...],
            "build_artifacts": [...],
            "total_size": int,
            "total_count": int,
        }
        """
        root: FileNode = scan_result["root"]
        all_files = self._flatten_files(root, cancel_check)
        log.info(f"Scanning {len(all_files):,} files for junk...")

        result = {
            "temp_files": [],
            "cache_files": [],
            "log_files": [],
            "junk_files": [],
            "build_artifacts": [],
        }

        for f in all_files:
            if cancel_check and cancel_check():
                break

            category = self._classify(f)
            if category:
                result[category].append(f)

        result["total_count"] = sum(len(v) for v in result.values() if isinstance(v, list))
        result["total_size"] = sum(
            f.size
            for key, files in result.items()
            if isinstance(files, list)
            for f in files
        )

        log.info(
            f"Found {result['total_count']:,} junk files "
            f"totaling {result['total_size']:,} bytes"
        )
        return result

    def _classify(self, f: FileNode) -> Optional[str]:
        """Classify a file into a junk category, or None if not junk."""
        name_lower = f.name.lower()
        path_lower = f.path.lower()

        # temp files
        if f.ext in (".tmp", ".temp"):
            return "temp_files"
        if any(td.lower() in path_lower for td in TEMP_DIRECTORIES if td):
            return "temp_files"

        # log files
        if f.ext == ".log":
            return "log_files"

        # cache files
        if ".cache" in path_lower or "cache" in name_lower:
            return "cache_files"
        if any(bp.lower() in path_lower for bp in BROWSER_CACHE_PATHS if bp):
            return "cache_files"

        # build artifacts
        if f.ext in (".pyc", ".pyo", ".o", ".obj", ".class"):
            return "build_artifacts"
        if any(jd in path_lower for jd in
               ["__pycache__", "node_modules", ".tox", ".pytest_cache",
                ".mypy_cache", ".sass-cache"]):
            return "build_artifacts"

        # general junk
        if f.ext in JUNK_EXTENSIONS:
            return "junk_files"
        for pattern in JUNK_FILENAMES:
            if fnmatch.fnmatch(name_lower, pattern.lower()):
                return "junk_files"

        return None

    def _flatten_files(self, node: FileNode, cancel_check=None) -> list[FileNode]:
        files = []
        stack = [node]
        while stack:
            if cancel_check and cancel_check():
                break
            current = stack.pop()
            if not current.is_dir:
                files.append(current)
            else:
                stack.extend(current.children)
        return files

    def get_summary(self, junk_result: dict) -> list[dict]:
        """Return a summary of junk categories."""
        categories = [
            ("Temporary Files", "temp_files", "🕐"),
            ("Cache Files", "cache_files", "💾"),
            ("Log Files", "log_files", "📋"),
            ("Build Artifacts", "build_artifacts", "🔨"),
            ("Junk Files", "junk_files", "🗑️"),
        ]
        summary = []
        for label, key, icon in categories:
            files = junk_result.get(key, [])
            if files:
                summary.append({
                    "label": label,
                    "icon": icon,
                    "count": len(files),
                    "size": sum(f.size for f in files),
                    "key": key,
                })
        return summary
