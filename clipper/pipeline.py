"""High level pipeline for downloading videos and creating highlight clips."""
from __future__ import annotations

import dataclasses
import tempfile
from pathlib import Path
from typing import Literal, Optional

from .downloader import download_youtube_video
from .scoring import choose_highlight_segment
from .video import extract_audio_track, render_highlight_clip, get_video_duration


HighlightMode = Literal["audio", "hybrid"]


@dataclasses.dataclass(slots=True)
class HighlightRequest:
    """Configuration describing a highlight generation request."""

    url: str
    duration: float
    mode: HighlightMode = "hybrid"
    output_path: Optional[Path] = None


@dataclasses.dataclass(slots=True)
class HighlightResult:
    """Metadata about the generated highlight clip."""

    source_video: Path
    audio_track: Path
    highlight_start: float
    highlight_end: float
    output_clip: Path


class HighlightError(RuntimeError):
    """Raised when highlight generation fails."""


DEFAULT_OUTPUT_NAME = "highlight.mp4"


def generate_highlight_clip(request: HighlightRequest) -> HighlightResult:
    """Run the end-to-end pipeline to generate a highlight clip.

    Parameters
    ----------
    request:
        Request object describing what clip to generate.
    """

    if request.duration <= 0:
        raise ValueError("Highlight duration must be positive")

    with tempfile.TemporaryDirectory(prefix="clipper30s_") as tmpdir:
        tmp_path = Path(tmpdir)
        video_path = download_youtube_video(request.url, tmp_path)
        audio_path = extract_audio_track(video_path, tmp_path / "audio.wav")

        start, end = choose_highlight_segment(
            video_path=video_path,
            audio_path=audio_path,
            duration=request.duration,
            mode=request.mode,
        )

        total_duration = get_video_duration(video_path)
        if total_duration <= 0:
            raise HighlightError("Não foi possível detectar a duração do vídeo original")

        if request.duration > total_duration:
            start = 0.0
            end = total_duration
        else:
            if end - start > request.duration:
                end = start + request.duration
            if end > total_duration:
                end = total_duration
                start = max(0.0, end - request.duration)
            if end - start < min(request.duration, total_duration):
                start = max(0.0, min(start, total_duration - request.duration))
                end = min(total_duration, start + request.duration)

        output_path = request.output_path or Path.cwd() / DEFAULT_OUTPUT_NAME
        output_path.parent.mkdir(parents=True, exist_ok=True)
        render_highlight_clip(video_path, start, end, output_path)

        return HighlightResult(
            source_video=video_path,
            audio_track=audio_path,
            highlight_start=start,
            highlight_end=end,
            output_clip=output_path,
        )
