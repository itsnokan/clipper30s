"""Logic for finding the best highlight segment."""
from __future__ import annotations

import math
from pathlib import Path
from typing import Literal, Tuple

import numpy as np

from .audio import compute_audio_scores
from .vision import compute_visual_scores

HighlightMode = Literal["audio", "hybrid"]


def choose_highlight_segment(
    video_path: Path, audio_path: Path, duration: float, mode: HighlightMode
) -> Tuple[float, float]:
    """Return the start and end time for the highlight segment."""

    if mode not in {"audio", "hybrid"}:
        raise ValueError(f"Unsupported highlight mode: {mode}")

    audio_scores = compute_audio_scores(audio_path, window=duration)

    if mode == "audio":
        best_start = _argmax_window(audio_scores["times"], audio_scores["scores"], duration)
        return best_start, best_start + duration

    visual_scores = compute_visual_scores(video_path, duration)
    merged_times, merged_scores = _merge_scores(audio_scores, visual_scores)
    best_start = _argmax_window(merged_times, merged_scores, duration)
    return best_start, best_start + duration


def _merge_scores(audio_scores, visual_scores):
    times = audio_scores["times"]
    audio_vals = audio_scores["scores"]
    visual_times = visual_scores["times"]
    visual_vals = visual_scores["scores"]

    # Interpolate visual scores to the audio timeline
    interpolated_visual = np.interp(times, visual_times, visual_vals)

    combined = 0.6 * _normalize(audio_vals) + 0.4 * _normalize(interpolated_visual)

    return times, combined


def _normalize(values: np.ndarray) -> np.ndarray:
    if np.allclose(values, values[0]):
        return np.ones_like(values)
    min_v = np.min(values)
    max_v = np.max(values)
    if math.isclose(max_v, min_v):
        return np.ones_like(values)
    return (values - min_v) / (max_v - min_v)


def _argmax_window(times: np.ndarray, scores: np.ndarray, window: float) -> float:
    if len(times) == 0:
        return 0.0
    if len(times) == 1:
        return float(times[0])

    step = np.median(np.diff(times))
    if step == 0:
        return 0.0
    window_size = max(int(round(window / step)), 1)
    if window_size >= len(scores):
        return float(times[0])
    padded_scores = np.pad(scores, (window_size - 1, 0), mode="edge")
    cumsum = np.cumsum(padded_scores)
    window_sums = cumsum[window_size:] - cumsum[:-window_size]
    best_idx = int(np.argmax(window_sums))
    return float(times[best_idx])
