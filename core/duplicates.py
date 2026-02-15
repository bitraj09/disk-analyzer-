"""
Disk Analyzer - Duplicate File Detector
Uses size grouping + MD5 hashing to find duplicate files efficiently.
"""

import hashlib
import os
from collections import defaultdict
from typing import Optional, Callable
from config import HASH_CHUNK_SIZE
from core.scanner import FileNode
from logger import log


class DuplicateDetector:
    """Finds duplicate files by comparing sizes, then hashes."""

    def find_duplicates(
        self,
        scan_result: dict,
        cancel_check: Optional[Callable[[], bool]] = None,
    ) -> list[dict]:
        """
        Find duplicate files. Returns list of duplicate groups:
        [{"hash": str, "size": int, "files": [FileNode, ...]}]
        """
        root: FileNode = scan_result["root"]
        all_files = self._flatten_files(root, cancel_check)
        log.info(f"Checking {len(all_files):,} files for duplicates...")

        # Step 1: Group by file size
        size_groups = defaultdict(list)
        for f in all_files:
            if cancel_check and cancel_check():
                return []
            if f.size > 0:  # skip empty files
                size_groups[f.size].append(f)

        # Keep only groups with >1 file (potential duplicates)
        potential = {s: files for s, files in size_groups.items() if len(files) > 1}
        log.info(f"Found {len(potential)} size groups with potential duplicates")

        # Step 2: Partial hash (first chunk)
        partial_groups = defaultdict(list)
        for size, files in potential.items():
            if cancel_check and cancel_check():
                return []
            for f in files:
                h = self._hash_file(f.path, partial=True)
                if h:
                    partial_groups[(size, h)].append(f)

        # Step 3: Full hash for groups that still have >1
        duplicates = []
        full_hash_groups = defaultdict(list)
        for key, files in partial_groups.items():
            if len(files) < 2:
                continue
            if cancel_check and cancel_check():
                return []
            for f in files:
                h = self._hash_file(f.path, partial=False)
                if h:
                    full_hash_groups[h].append(f)

        for hash_val, files in full_hash_groups.items():
            if len(files) >= 2:
                duplicates.append({
                    "hash": hash_val,
                    "size": files[0].size,
                    "count": len(files),
                    "total_wasted": files[0].size * (len(files) - 1),
                    "files": files,
                })

        duplicates.sort(key=lambda d: d["total_wasted"], reverse=True)
        total_wasted = sum(d["total_wasted"] for d in duplicates)
        log.info(
            f"Found {len(duplicates)} duplicate groups, "
            f"wasting {total_wasted:,} bytes"
        )
        return duplicates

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

    def _hash_file(self, filepath: str, partial: bool = False) -> Optional[str]:
        """Compute MD5 hash. If partial=True, hash only the first chunk."""
        try:
            md5 = hashlib.md5()
            with open(filepath, "rb") as f:
                if partial:
                    chunk = f.read(HASH_CHUNK_SIZE)
                    if chunk:
                        md5.update(chunk)
                else:
                    while True:
                        chunk = f.read(HASH_CHUNK_SIZE)
                        if not chunk:
                            break
                        md5.update(chunk)
            return md5.hexdigest()
        except (PermissionError, OSError, IOError):
            return None
