"""Obsidian Vault source — placeholder for future implementation."""

from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from .base import ContentSource, MarkdownFile, SourceMetadata


class ObsidianVaultSource(ContentSource):
    """Fetches content from an Obsidian Vault (not yet implemented)."""

    def fetch(self, since: Optional[datetime] = None) -> List[MarkdownFile]:
        raise NotImplementedError("ObsidianVaultSource is not yet implemented")

    def metadata(self) -> SourceMetadata:
        raise NotImplementedError("ObsidianVaultSource is not yet implemented")

    def slug(self) -> str:
        return "obsidian-vault"
