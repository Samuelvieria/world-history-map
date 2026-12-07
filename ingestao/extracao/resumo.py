"""Passo 7 do IA.md: resumo por slot-filling, NAO por geracao de texto livre.

O template so' rearranja campos ja' extraidos (titulo/categoria/local/data/
atores). Nunca copia o trecho-fonte verbatim (direito autoral — ARQUITETURA.md) e
nunca introduz informacao que nao esteja em outro campo do candidato
(alucinacao). Se um campo estiver ausente, o slot correspondente e' omitido —
a frase encolhe, nunca inventa para preencher o buraco.
"""

from __future__ import annotations

import re

from .datas import ano_legivel
from .modelo import EventoCandidato

_CATEGORIA_LEGIVEL: dict[str, str] = {
    "batalha": "uma batalha",
    "construcao": "uma construção",
    "naval": "um evento naval",
    "politico": "um evento político",
    "cultural": "um evento cultural",
    "religioso": "um evento religioso",
    "descoberta": "uma descoberta",
    "desastre": "um desastre",
}


def gerar_resumo(candidato: EventoCandidato) -> str | None:
    """None se nao houver nem titulo nem categoria — nao ha' o que templatizar."""
    if candidato.titulo is None and candidato.categoria is None:
        return None

    corpo = _espacos(candidato.titulo.valor) if candidato.titulo else _categoria_legivel(candidato)

    partes: list[str] = []
    data = _prefixo_data(candidato)
    if data:
        partes.append(data)
    if candidato.local_nome_epoca:
        local = _espacos(candidato.local_nome_epoca.valor)
        # Titulo e local no mesmo span ("Pantheon" / "Pantheon") so' repetiam
        # o nome — achado registrado no IA.md como cosmetico a corrigir.
        if local.lower() != corpo.lower():
            partes.append(f"em {local}")

    prefixo = ", ".join(partes)
    frase = f"{prefixo}: {corpo}" if prefixo else corpo

    if candidato.atores:
        nomes = ", ".join(_espacos(a.valor) for a in candidato.atores)
        frase += f", envolvendo {nomes}"

    # Maiuscula sempre no fim, nao so' no ramo sem prefixo: "em Europa: X"
    # (local sem data) tambem precisa comecar com "E" maiusculo. MEDIDO numa
    # ingestao real (Historia Moderna, pag. 27) — nao aparecia no teste
    # sintetico porque la' sempre havia data OU nem titulo nem local.
    return _iniciar_maiuscula(frase) + "."


def _espacos(texto: str) -> str:
    """Span que cruza quebra de linha do PDF vem como 'Reino \\nNovo' — o
    resumo e' texto de tela, entao colapsa (o valor extraido fica intacto)."""
    return " ".join(texto.split())


def _ano(data_iso: str) -> int:
    m = re.match(r"^(-?\d+)", data_iso)
    return int(m.group(1)) if m else 0


_ROMANOS = ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
            (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"))


def _romano(n: int) -> str:
    saida = ""
    for valor, simbolo in _ROMANOS:
        while n >= valor:
            saida += simbolo
            n -= valor
    return saida


def _prefixo_data(candidato: EventoCandidato) -> str | None:
    """Fala na precisao que a data tem: um intervalo de seculo vira "No seculo
    II", nao "Em 101" (o primeiro ano do intervalo, que o texto nunca disse).
    A precisao sai da largura do intervalo, que vale tambem para "aproximada"."""
    if not candidato.data_inicio:
        return None
    inicio = _ano(candidato.data_inicio)
    fim = _ano(candidato.data_fim) if candidato.data_fim else inicio
    largura = abs(fim - inicio)
    aprox = candidato.incerteza_data == "aproximada"
    if largura >= 99:
        historico = 1 - inicio if inicio <= 0 else inicio
        seculo = f"século {_romano((historico - 1) // 100 + 1)}" + (" a.C." if inicio <= 0 else "")
        return f"Por volta do {seculo}" if aprox else f"No {seculo}"
    if largura >= 9:
        decada = ano_legivel(candidato.data_inicio if inicio > 0 else candidato.data_fim)
        return f"Por volta da década de {decada}" if aprox else f"Na década de {decada}"
    ano = ano_legivel(candidato.data_inicio)
    return f"Por volta de {ano}" if aprox else f"Em {ano}"


def _iniciar_maiuscula(texto: str) -> str:
    """Maiuscula so' na primeira letra — `str.capitalize()` minusculiza o
    resto e destruiria nomes proprios ('Batalha de Waterloo' -> 'waterloo')."""
    return texto[:1].upper() + texto[1:] if texto else texto


def _categoria_legivel(candidato: EventoCandidato) -> str:
    if candidato.categoria is None:
        return "acontecimento"
    return _CATEGORIA_LEGIVEL.get(candidato.categoria.valor, candidato.categoria.valor)


def preencher_resumo(candidato: EventoCandidato) -> None:
    candidato.resumo = gerar_resumo(candidato)
