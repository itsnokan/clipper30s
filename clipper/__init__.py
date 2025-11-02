"""Core package for generating highlight clips from YouTube videos."""

from .pipeline import generate_highlight_clip, HighlightRequest, HighlightResult

__all__ = [
    "generate_highlight_clip",
    "HighlightRequest",
    "HighlightResult",
]
