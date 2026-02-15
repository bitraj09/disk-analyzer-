"""
Disk Analyzer - Disk Management Operations
Wraps Windows diskpart / PowerShell commands with safety checks.
"""

import subprocess
import psutil
from typing import Optional
from utils.admin import requires_admin, is_admin
from logger import log


class PartitionInfo:
    """Represents a disk partition."""
    __slots__ = ("device", "mountpoint", "fstype", "total", "used",
                 "free", "percent", "disk_index")

    def __init__(self, device, mountpoint, fstype, total, used, free, percent, disk_index=0):
        self.device = device
        self.mountpoint = mountpoint
        self.fstype = fstype
        self.total = total
        self.used = used
        self.free = free
        self.percent = percent
        self.disk_index = disk_index


class DiskManager:
    """Provides disk management operations with safety checks."""

    def get_partitions(self) -> list[PartitionInfo]:
        """List all disk partitions with usage stats."""
        partitions = []
        for p in psutil.disk_partitions(all=False):
            try:
                usage = psutil.disk_usage(p.mountpoint)
                partitions.append(PartitionInfo(
                    device=p.device,
                    mountpoint=p.mountpoint,
                    fstype=p.fstype,
                    total=usage.total,
                    used=usage.used,
                    free=usage.free,
                    percent=usage.percent,
                ))
            except (PermissionError, OSError) as e:
                log.warning(f"Cannot read partition {p.mountpoint}: {e}")
        return partitions

    def get_disk_layout(self) -> str:
        """Get disk layout info via diskpart list disk."""
        if not is_admin():
            return "Administrator privileges required to view disk layout."
        try:
            script = "list disk\n"
            result = self._run_diskpart(script)
            return result
        except Exception as e:
            log.error(f"Failed to get disk layout: {e}")
            return f"Error: {e}"

    def get_partition_detail(self, disk_number: int) -> str:
        """Get partitions for a specific disk."""
        if not is_admin():
            return "Administrator privileges required."
        try:
            script = f"select disk {disk_number}\nlist partition\n"
            return self._run_diskpart(script)
        except Exception as e:
            return f"Error: {e}"

    @requires_admin
    def shrink_partition(self, drive_letter: str, shrink_mb: int) -> str:
        """Shrink a partition by shrink_mb megabytes."""
        if shrink_mb <= 0:
            return "Error: Shrink size must be positive."

        log.warning(f"Shrinking {drive_letter}: by {shrink_mb} MB")
        try:
            script = (
                f"select volume {drive_letter}\n"
                f"shrink desired={shrink_mb}\n"
            )
            return self._run_diskpart(script)
        except Exception as e:
            return f"Error shrinking partition: {e}"

    @requires_admin
    def extend_partition(self, drive_letter: str, extend_mb: Optional[int] = None) -> str:
        """Extend a partition. If extend_mb is None, uses all available space."""
        log.warning(f"Extending {drive_letter}: by {extend_mb or 'all available'} MB")
        try:
            extend_cmd = f"extend size={extend_mb}" if extend_mb else "extend"
            script = (
                f"select volume {drive_letter}\n"
                f"{extend_cmd}\n"
            )
            return self._run_diskpart(script)
        except Exception as e:
            return f"Error extending partition: {e}"

    @requires_admin
    def format_partition(self, drive_letter: str, fs_type: str = "NTFS",
                         quick: bool = True) -> str:
        """Format a partition. This is DESTRUCTIVE."""
        log.critical(f"FORMATTING {drive_letter}: as {fs_type} (quick={quick})")
        try:
            quick_str = "quick" if quick else ""
            script = (
                f"select volume {drive_letter}\n"
                f"format fs={fs_type} {quick_str} override\n"
            )
            return self._run_diskpart(script)
        except Exception as e:
            return f"Error formatting partition: {e}"

    def delete_files(self, file_paths: list[str]) -> dict:
        """Delete a list of files. Returns stats on success/failure."""
        import os
        deleted = 0
        failed = 0
        freed = 0
        errors = []

        for path in file_paths:
            try:
                size = os.path.getsize(path)
                os.remove(path)
                deleted += 1
                freed += size
            except Exception as e:
                failed += 1
                errors.append(f"{path}: {e}")

        log.info(f"Deleted {deleted} files, freed {freed:,} bytes. Failed: {failed}")
        return {
            "deleted": deleted,
            "failed": failed,
            "freed": freed,
            "errors": errors,
        }

    def _run_diskpart(self, script_content: str) -> str:
        """Run a diskpart script."""
        import tempfile, os
        script_path = os.path.join(tempfile.gettempdir(), "dp_script.txt")
        try:
            with open(script_path, "w") as f:
                f.write(script_content)
            result = subprocess.run(
                ["diskpart", "/s", script_path],
                capture_output=True, text=True, timeout=60,
            )
            return result.stdout + result.stderr
        finally:
            try:
                os.remove(script_path)
            except OSError:
                pass
