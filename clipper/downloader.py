"""Utilities for downloading YouTube videos."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from yt_dlp import YoutubeDL


def download_youtube_video(url: str, output_dir: Path, filename: Optional[str] = None) -> Path:
    """Download the highest quality MP4 video with audio from YouTube."""

    output_dir.mkdir(parents=True, exist_ok=True)
    filename_template = filename or "%(id)s.%(ext)s"
    output_template = str(output_dir / filename_template)

    ydl_opts = {
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/mp4",
        "outtmpl": output_template,
        "merge_output_format": "mp4",
        "quiet": True,
    }

    with YoutubeDL(ydl_opts) as ydl:
        result = ydl.extract_info(url, download=True)
        if "requested_downloads" in result:
            # yt_dlp>=2023.11 returns a list of downloads; use the last merged file
            downloads = result["requested_downloads"]
            last = downloads[-1]
            filename = Path(last["filepath"]).name
        else:
            filename = ydl.prepare_filename(result)

    video_path = Path(output_dir / Path(filename).name)
    if not video_path.exists():
        # yt_dlp may append .mp4 when merging
        merged = video_path.with_suffix(".mp4")
        if merged.exists():
            video_path = merged
        else:
            raise FileNotFoundError(f"Failed to download video to {video_path}")

    return video_path
