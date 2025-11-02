"""Streamlit front-end for generating highlight clips."""
from __future__ import annotations

import tempfile
from pathlib import Path

import streamlit as st

from .pipeline import HighlightRequest, generate_highlight_clip, HighlightError


def main() -> None:
    """Render the Streamlit application."""

    st.set_page_config(page_title="Clipper 30s", page_icon="🎬")
    st.title("Clipper 30s")
    st.write(
        "Cole o link de um vídeo do YouTube, escolha a duração desejada e gere um clipe com os melhores momentos."
    )

    with st.sidebar:
        st.header("Configurações")
        duration = st.slider("Duração do clipe (s)", min_value=15, max_value=120, step=5, value=30)
        mode = st.selectbox(
            "Modo de análise",
            options=[
                ("hybrid", "Completo (áudio + vídeo)"),
                ("audio", "Rápido (somente áudio)"),
            ],
            format_func=lambda m: m[1],
        )[0]

    url = st.text_input("Link do YouTube", placeholder="https://www.youtube.com/watch?v=...")
    generate = st.button("Gerar clipe")

    if generate:
        if not url:
            st.warning("Informe um link válido de YouTube.")
        else:
            with st.spinner("Baixando e analisando o vídeo..."):
                try:
                    with tempfile.TemporaryDirectory(prefix="clipper30s_ui_") as tmpdir:
                        output_path = Path(tmpdir) / "highlight.mp4"
                        request = HighlightRequest(url=url, duration=float(duration), mode=mode, output_path=output_path)
                        result = generate_highlight_clip(request)

                        st.success(
                            f"Clipe gerado com sucesso! Trecho selecionado: {result.highlight_start:.1f}s - {result.highlight_end:.1f}s"
                        )
                        st.video(str(result.output_clip))

                        st.download_button(
                            label="Baixar clipe",
                            data=result.output_clip.read_bytes(),
                            file_name="highlight.mp4",
                            mime="video/mp4",
                        )
                except HighlightError as exc:
                    st.error(f"Falha ao gerar o clipe: {exc}")
                except Exception as exc:  # pragma: no cover - UI safeguard
                    st.error(f"Ocorreu um erro inesperado: {exc}")

    st.caption("Modo rápido (somente áudio) é aproximadamente 5x mais veloz que o modo completo.")


if __name__ == "__main__":  # pragma: no cover - executed by `streamlit run`
    main()
