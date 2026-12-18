"""Preenche as transcrições em pesquisa-mouth-health.md.

Uso (no seu computador, na pasta deste arquivo):
    pip install youtube-transcript-api
    python pegar_transcricoes.py
"""
import re
import time

from youtube_transcript_api import YouTubeTranscriptApi

ARQUIVO = "pesquisa-mouth-health.md"
PENDENTE = "_Pendente: legenda não pôde ser baixada (bloqueio do YouTube)._"

api = YouTubeTranscriptApi()


def transcricao(video_id):
    try:
        lista = api.list(video_id)
        codigos = [t.language_code for t in lista]
        # prefere inglês, depois português, senão a primeira disponível
        prefer = [c for c in ("en", "en-US", "pt", "pt-BR") if c in codigos] or codigos[:1]
        partes = api.fetch(video_id, languages=prefer)
        texto = " ".join(p.text.replace("\n", " ") for p in partes)
        return f"_(idioma: {prefer[0]})_\n\n{texto}"
    except Exception as e:  # sem legenda, vídeo privado etc.
        return f"_Sem transcrição disponível ({type(e).__name__})._"


linhas = open(ARQUIVO, encoding="utf-8").read().split("\n")
video_atual = None
for i, linha in enumerate(linhas):
    m = re.match(r"- \*\*Link:\*\* https://www\.youtube\.com/(?:watch\?v=|shorts/)([\w-]{11})", linha)
    if m:
        video_atual = m.group(1)
    if linha == PENDENTE and video_atual:
        print("Baixando", video_atual)
        linhas[i] = transcricao(video_atual)
        time.sleep(1)

open(ARQUIVO, "w", encoding="utf-8").write("\n".join(linhas))
print("Pronto! Abra", ARQUIVO)
