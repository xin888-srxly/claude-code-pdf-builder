"""YouTube Watch Later source — reads data.json from a git checkout."""

from __future__ import annotations

import json
import subprocess
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from .base import Asset, ContentSource, MarkdownFile, SourceMetadata

REPO_URL = "https://github.com/nxs9bg24js-tech/youtube-watch-later.git"


def _clone_or_pull(repo_dir: Path) -> Path:
    """Ensure the youtube-watch-later repo is checked out and up to date."""
    if (repo_dir / ".git").exists():
        subprocess.run(["git", "pull", "--ff-only"], cwd=repo_dir,
                       capture_output=True, check=True)
    else:
        subprocess.run(["git", "clone", REPO_URL, str(repo_dir)],
                       capture_output=True, check=True)
    return repo_dir


class YouTubeWatchLaterSource(ContentSource):
    """Reads YouTube Watch Later videos from data.json in the GitHub repo."""

    def __init__(self, data_dir: Optional[str] = None):
        self._data_dir = Path(data_dir) if data_dir else None

    def _get_data_path(self) -> Path:
        if self._data_dir:
            return self._data_dir / "data.json"
        cache = Path("cache/youtube-watch-later")
        _clone_or_pull(cache)
        return cache / "data.json"

    def fetch(self, since: Optional[datetime] = None) -> List[MarkdownFile]:
        data_path = self._get_data_path()
        with open(data_path, encoding="utf-8") as f:
            data = json.load(f)

        videos = data.get("videos", [])
        files: List[MarkdownFile] = []

        for v in videos:
            added_at = v.get("added_at", "")
            if since and added_at:
                try:
                    added_dt = datetime.strptime(added_at, "%Y-%m-%d")
                    if added_dt <= since:
                        continue
                except ValueError:
                    pass

            video_id = v.get("videoId", "")
            title = v.get("title", "Untitled")
            channel = v.get("channel", "")
            duration = v.get("duration", "")
            category = v.get("category", "")
            url = v.get("url", "")
            first_seen = v.get("first_seen", "")
            tags_list = v.get("tags", [])

            slug = f"yt-{video_id}" if video_id else f"yt-unknown-{hash(title)}"

            body = (
                f"# {title}\n\n"
                f"- 频道：{channel}\n"
                f"- 时长：{duration}\n"
                f"- 分类：{category}\n\n"
                f"[观看链接]({url})"
            )

            tags = [category] if category else []
            tags.extend(tags_list)

            files.append(MarkdownFile(
                slug=slug,
                title=title,
                source="youtube-watch-later",
                tags=tags,
                created_at=added_at,
                updated_at=first_seen or added_at,
                body=body,
                assets=[],
            ))

        return files

    def metadata(self) -> SourceMetadata:
        data_path = self._get_data_path()
        with open(data_path, encoding="utf-8") as f:
            data = json.load(f)
        return SourceMetadata(
            name="YouTube Watch Later",
            description="稍后观看列表视频数据",
            last_updated=data.get("last_updated"),
        )

    def slug(self) -> str:
        return "youtube-watch-later"
