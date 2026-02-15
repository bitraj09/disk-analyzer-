"""
Disk Analyzer - Storage Analyzer
Aggregates sizes, categorizes files, and finds largest items.
"""

import os
from typing import Optional, Callable
from config import FILE_CATEGORIES, LARGE_FILE_THRESHOLD
from core.scanner import FileNode
from logger import log


class StorageAnalyzer:
    """Analyzes scanned file data for categorization and size ranking."""

    def analyze(
        self,
        scan_result: dict,
        cancel_check: Optional[Callable[[], bool]] = None,
    ) -> dict:
        """
        Analyze the scan result and return:
          - categories: {category_name: {size, count, files}}
          - large_files: sorted list of files > threshold
          - top_folders: largest folders by size
          - extension_stats: {ext: {size, count}}
        """
        root: FileNode = scan_result["root"]
        all_files = self._get_all_files(root, cancel_check)
        log.info(f"Analyzing {len(all_files):,} files...")

        categories = self._categorize_files(all_files)
        large_files = self._find_large_files(all_files)
        top_folders = self._get_top_folders(root)
        extension_stats = self._get_extension_stats(all_files)

        return {
            "categories": categories,
            "large_files": large_files,
            "top_folders": top_folders,
            "extension_stats": extension_stats,
            "total_files": len(all_files),
        }

    def _get_all_files(self, node: FileNode,
                       cancel_check=None) -> list[FileNode]:
        """Flatten tree into file list."""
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

    def _categorize_files(self, files: list[FileNode]) -> dict:
        """Group files into categories by extension."""
        categories = {}
        for cat_name, extensions in FILE_CATEGORIES.items():
            categories[cat_name] = {"size": 0, "count": 0, "files": []}

        categories["Other"] = {"size": 0, "count": 0, "files": []}

        for f in files:
            matched = False
            for cat_name, extensions in FILE_CATEGORIES.items():
                if f.ext in extensions:
                    categories[cat_name]["size"] += f.size
                    categories[cat_name]["count"] += 1
                    categories[cat_name]["files"].append(f)
                    matched = True
                    break
            if not matched:
                categories["Other"]["size"] += f.size
                categories["Other"]["count"] += 1
                categories["Other"]["files"].append(f)

        # Remove empty categories
        return {k: v for k, v in categories.items() if v["count"] > 0}

    def _find_large_files(self, files: list[FileNode]) -> list[FileNode]:
        """Find files above the large file threshold, sorted by size desc."""
        large = [f for f in files if f.size >= LARGE_FILE_THRESHOLD]
        large.sort(key=lambda f: f.size, reverse=True)
        log.info(f"Found {len(large)} large files (>= {LARGE_FILE_THRESHOLD // (1024*1024)} MB)")
        return large

    def _get_top_folders(self, root: FileNode, top_n: int = 20) -> list[FileNode]:
        """Get the N largest folders, sorted by size desc."""
        folders = []
        stack = [root]
        while stack:
            node = stack.pop()
            if node.is_dir and node.size > 0:
                folders.append(node)
                stack.extend(
                    c for c in node.children if c.is_dir
                )
        folders.sort(key=lambda f: f.size, reverse=True)
        return folders[:top_n]

    def _get_extension_stats(self, files: list[FileNode]) -> dict:
        """Group file stats by extension."""
        stats = {}
        for f in files:
            ext = f.ext if f.ext else "(no ext)"
            if ext not in stats:
                stats[ext] = {"size": 0, "count": 0}
            stats[ext]["size"] += f.size
            stats[ext]["count"] += 1

        # Sort by total size descending
        return dict(
            sorted(stats.items(), key=lambda x: x[1]["size"], reverse=True)
        )
