"""Audio feature extraction utilities."""
from __future__ import annotations

from pathlib import Path
from typing import Dict

import librosa
import numpy as np


DEFAULT_SR = 22050
HOP_LENGTH = 1024


def compute_audio_scores(audio_path: Path, window: float) -> Dict[str, np.ndarray]:
    """Return per-frame audio scores emphasising energetic sections."""

    y, sr = librosa.load(audio_path, sr=DEFAULT_SR, mono=True)
    rms = librosa.feature.rms(y=y, hop_length=HOP_LENGTH)[0]
    onset_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=HOP_LENGTH)

    scores = 0.7 * _normalize(rms) + 0.3 * _normalize(onset_env)
    times = librosa.frames_to_time(np.arange(len(scores)), sr=sr, hop_length=HOP_LENGTH)

    # Smooth scores using a moving average roughly equal to min(1s, window/4)
    frame_duration = HOP_LENGTH / sr
    smoothing_seconds = min(1.0, max(window / 4, frame_duration))
    smooth_window = max(int(round(smoothing_seconds / frame_duration)), 1)
    kernel = np.ones(smooth_window) / smooth_window
    smoothed = np.convolve(scores, kernel, mode="same")

    return {"times": times, "scores": smoothed}


def _normalize(values: np.ndarray) -> np.ndarray:
    max_v = np.max(values)
    min_v = np.min(values)
    if np.isclose(max_v, min_v):
        return np.ones_like(values)
    return (values - min_v) / (max_v - min_v)
