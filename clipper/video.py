"""Video editing helpers."""
from __future__ import annotations

from pathlib import Path

from moviepy.editor import VideoFileClip


def get_video_duration(video_path: Path) -> float:
    """Return the duration of the video in seconds."""

    with VideoFileClip(str(video_path)) as clip:
        return float(clip.duration or 0.0)


def extract_audio_track(video_path: Path, output_path: Path) -> Path:
    """Extract the audio track from the video using ffmpeg via moviepy."""

    output_path = output_path.with_suffix(".wav")
    with VideoFileClip(str(video_path)) as clip:
        clip.audio.write_audiofile(
            str(output_path),
            fps=22050,
            nbytes=2,
            codec="pcm_s16le",
            verbose=False,
            logger=None,
        )
    return output_path


def render_highlight_clip(video_path: Path, start: float, end: float, output_path: Path) -> Path:
    """Render the requested highlight clip to disk."""

    output_path = output_path.with_suffix(".mp4")
    with VideoFileClip(str(video_path)) as clip:
        duration = clip.duration or 0
        start = max(0.0, min(start, max(duration - 0.01, 0.0)))
        end = min(end, duration)
        subclip = clip.subclip(start, end)
        subclip.write_videofile(
            str(output_path),
            codec="libx264",
            audio_codec="aac",
            temp_audiofile=str(output_path.with_suffix(".temp-audio.m4a")),
            remove_temp=True,
            verbose=False,
            logger=None,
        )
    return output_path
