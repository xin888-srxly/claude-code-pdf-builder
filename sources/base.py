"""Content source abstraction layer."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class Asset:
    url: str
    local_path: Optional[str] = None
    mime_type: Optional[str] = None


@dataclass
class MarkdownFile:
    slug: str
    title: str
    source: str        # e.g. "claude-code-docs", "x-bookmarks"
    tags: List[str] = field(default_factory=list)
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    body: str = ""
    assets: List[Asset] = field(default_factory=list)


@dataclass
class SourceMetadata:
    name: str
    description: str
    last_updated: Optional[str] = None


class ContentSource(ABC):
    @abstractmethod
    def fetch(self, since: Optional[datetime] = None) -> List[MarkdownFile]:
        """Fetch content, optionally only items updated since *since*."""

    @abstractmethod
    def metadata(self) -> SourceMetadata:
        """Return source name, description, and last update time."""

    @abstractmethod
    def slug(self) -> str:
        """Return the source identifier (e.g. 'claude-code-docs')."""
