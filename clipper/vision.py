"""Computer vision utilities for estimating visual excitement."""
from __future__ import annotations

from pathlib import Path
from typing import Dict

import cv2
import numpy as np


def compute_visual_scores(video_path: Path, window: float, step: float = 0.5) -> Dict[str, np.ndarray]:
    """Return coarse visual scores calculated at regular intervals."""

    capture = cv2.VideoCapture(str(video_path))
    if not capture.isOpened():
        raise RuntimeError(f"Failed to open video: {video_path}")

    fps = capture.get(cv2.CAP_PROP_FPS) or 24
    frame_interval = max(int(round(fps * step)), 1)

    scores = []
    timestamps = []
    prev_gray = None
    frame_idx = 0

    try:
        while True:
            ret, frame = capture.read()
            if not ret:
                break

            if frame_idx % frame_interval == 0:
                timestamp = frame_idx / fps
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()

                motion_score = 0.0
                if prev_gray is not None:
                    diff = cv2.absdiff(gray, prev_gray)
                    motion_score = float(np.mean(diff))

                prev_gray = gray

                combined = 0.7 * laplacian_var + 0.3 * motion_score
                scores.append(combined)
                timestamps.append(timestamp)

            frame_idx += 1
    finally:
        capture.release()

    if not timestamps:
        return {"times": np.array([0.0]), "scores": np.array([0.0])}

    scores_arr = np.array(scores, dtype=float)
    times_arr = np.array(timestamps, dtype=float)

    # Smooth using a simple moving average to reduce noise
    smoothing_seconds = max(min(window / 3, 2.0), step)
    smooth_window = max(int(round(smoothing_seconds / step)), 1)
    kernel = np.ones(smooth_window) / smooth_window
    smoothed = np.convolve(scores_arr, kernel, mode="same")

    return {"times": times_arr, "scores": smoothed}
