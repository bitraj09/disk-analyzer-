"""
Disk Analyzer - Optimization Suggestion Engine
Generates prioritized cleanup recommendations.
"""

from typing import Optional
from utils.formatting import format_size
from logger import log


class Suggestion:
    """A single optimization suggestion."""
    __slots__ = ("title", "description", "risk", "savings",
                 "category", "icon", "files")

    def __init__(self, title: str, description: str, risk: str,
                 savings: int, category: str, icon: str, files: list = None):
        self.title = title
        self.description = description
        self.risk = risk           # LOW, MEDIUM, HIGH, CRITICAL
        self.savings = savings     # bytes reclaimable
        self.category = category
        self.icon = icon
        self.files = files or []


class OptimizerEngine:
    """Generates intelligent cleanup suggestions from analysis data."""

    def generate_suggestions(
        self,
        analysis: Optional[dict] = None,
        duplicates: Optional[list] = None,
        junk: Optional[dict] = None,
    ) -> list[Suggestion]:
        """Generate a prioritized list of optimization suggestions."""
        suggestions = []

        # ── Junk file suggestions ──────────────────────────────
        if junk:
            suggestions.extend(self._junk_suggestions(junk))

        # ── Duplicate file suggestions ─────────────────────────
        if duplicates:
            suggestions.extend(self._duplicate_suggestions(duplicates))

        # ── Large file suggestions ─────────────────────────────
        if analysis and analysis.get("large_files"):
            suggestions.extend(self._large_file_suggestions(analysis["large_files"]))

        # Sort by savings (highest first)
        suggestions.sort(key=lambda s: s.savings, reverse=True)
        log.info(f"Generated {len(suggestions)} optimization suggestions")
        return suggestions

    def _junk_suggestions(self, junk: dict) -> list[Suggestion]:
        suggestions = []

        # Temp files
        temp = junk.get("temp_files", [])
        if temp:
            size = sum(f.size for f in temp)
            suggestions.append(Suggestion(
                title=f"Delete {len(temp):,} Temporary Files",
                description=f"Remove temp files to free {format_size(size)}. "
                            "These are safe to delete.",
                risk="LOW",
                savings=size,
                category="temp",
                icon="🕐",
                files=temp,
            ))

        # Cache files
        cache = junk.get("cache_files", [])
        if cache:
            size = sum(f.size for f in cache)
            suggestions.append(Suggestion(
                title=f"Clear {len(cache):,} Cache Files",
                description=f"Remove cached data to free {format_size(size)}. "
                            "Caches will be regenerated automatically.",
                risk="LOW",
                savings=size,
                category="cache",
                icon="💾",
                files=cache,
            ))

        # Log files
        logs = junk.get("log_files", [])
        if logs:
            size = sum(f.size for f in logs)
            suggestions.append(Suggestion(
                title=f"Clean Up {len(logs):,} Log Files",
                description=f"Remove old logs to free {format_size(size)}. "
                            "Review before deleting if debugging is needed.",
                risk="MEDIUM",
                savings=size,
                category="logs",
                icon="📋",
                files=logs,
            ))

        # Build artifacts
        build = junk.get("build_artifacts", [])
        if build:
            size = sum(f.size for f in build)
            suggestions.append(Suggestion(
                title=f"Remove {len(build):,} Build Artifacts",
                description=f"Delete compiled/build files to free {format_size(size)}. "
                            "They can be regenerated with a rebuild.",
                risk="LOW",
                savings=size,
                category="build",
                icon="🔨",
                files=build,
            ))

        # General junk
        general = junk.get("junk_files", [])
        if general:
            size = sum(f.size for f in general)
            suggestions.append(Suggestion(
                title=f"Remove {len(general):,} Junk Files",
                description=f"Delete miscellaneous junk to free {format_size(size)}.",
                risk="LOW",
                savings=size,
                category="junk",
                icon="🗑️",
                files=general,
            ))

        return suggestions

    def _duplicate_suggestions(self, duplicates: list) -> list[Suggestion]:
        if not duplicates:
            return []

        total_wasted = sum(d["total_wasted"] for d in duplicates)
        total_groups = len(duplicates)
        total_copies = sum(d["count"] - 1 for d in duplicates)

        all_dup_files = []
        for d in duplicates:
            all_dup_files.extend(d["files"][1:])  # Keep first, suggest rest

        return [Suggestion(
            title=f"Remove {total_copies:,} Duplicate Copies ({total_groups} groups)",
            description=f"You have {total_groups:,} sets of duplicate files. "
                        f"Removing extra copies would free {format_size(total_wasted)}.",
            risk="MEDIUM",
            savings=total_wasted,
            category="duplicates",
            icon="📂",
            files=all_dup_files,
        )]

    def _large_file_suggestions(self, large_files: list) -> list[Suggestion]:
        if not large_files:
            return []

        total_size = sum(f.size for f in large_files)
        return [Suggestion(
            title=f"Review {len(large_files):,} Large Files",
            description=f"Found {len(large_files):,} files larger than 100 MB "
                        f"totaling {format_size(total_size)}. "
                        "Consider moving or archiving them.",
            risk="MEDIUM",
            savings=total_size,
            category="large",
            icon="📦",
            files=large_files,
        )]
