# clipper30s

Automação para gerar clipes de destaque de vídeos do YouTube em 30 segundos (ou mais). O projeto inclui:

- **Pipeline completo** com análise de áudio e vídeo para encontrar os melhores momentos do clipe.
- **Modo rápido** baseado apenas no áudio, cerca de 5x mais veloz.
- **Interface Streamlit** com campos para colar o link do YouTube, selecionar a duração e gerar o clipe.
- **CLI** para uso via linha de comando.

## Instalação

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

O `ffmpeg` precisa estar disponível no sistema para que o MoviePy consiga ler e exportar vídeos.

## Uso via linha de comando

```bash
clipper30s "https://www.youtube.com/watch?v=..." --duration 30 --mode hybrid
```

## Interface Web (Streamlit)

```bash
streamlit_app
```

Também é possível continuar utilizando o comando padrão do Streamlit:

```bash
streamlit run streamlit_app.py
```

Cole o link do YouTube, escolha o modo e a duração (30 s, 45 s, 60 s, 90 s, etc.) e clique em **Gerar clipe**.
