"""Command line interface for clipper30s."""
from __future__ import annotations

import argparse
from pathlib import Path

from .pipeline import HighlightRequest, generate_highlight_clip


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate highlight clips from YouTube videos")
    parser.add_argument("url", help="YouTube video URL")
    parser.add_argument(
        "--duration",
        type=float,
        default=30.0,
        help="Desired highlight duration in seconds",
    )
    parser.add_argument(
        "--mode",
        choices=["audio", "hybrid"],
        default="hybrid",
        help="Highlight selection mode",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output file path (defaults to highlight.mp4 in current directory)",
    )
    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    request = HighlightRequest(url=args.url, duration=args.duration, mode=args.mode, output_path=args.output)
    result = generate_highlight_clip(request)
    print(f"Highlight generated: {result.output_clip} (start={result.highlight_start:.2f}s)")


if __name__ == "__main__":  # pragma: no cover
    main()
