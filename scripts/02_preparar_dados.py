#!/usr/bin/env python3
"""
Prepara data/dataset.csv para a carga no banco (T06).

Gera um CSV por tabela do modelo físico (modelo-fisico.txt)
em data/processados/:

    artist.csv, album.csv, playlist.csv, track.csv, contains.csv

Uso: python3 scripts/02_preparar_dados.py [dataset.csv] [pasta_saida]

Regras:
- cada artista, álbum, playlist e faixa aparece uma única vez;
- toda linha do dataset vira uma ocorrência em contains.csv, inclusive
  a mesma faixa repetida em posições diferentes da playlist;
- valores são mantidos como na fonte (sem trim, IDs como URI completa),
  exceto collaborative (true/false -> 1/0) e modified_at (timestamp Unix
  -> data AAAA-MM-DD em UTC), convertidos para os tipos do banco;
- o script falha, sem gerar nada, se encontrar campo obrigatório vazio,
  número inválido, posição repetida ou um mesmo ID com dados diferentes.
"""

import csv
import sys
from datetime import datetime, timezone
from pathlib import Path


# ------------------------------------------------------------
# CONFIGURAÇÃO
# ------------------------------------------------------------

RAIZ = Path(__file__).resolve().parent.parent

ARQUIVO_DATASET = RAIZ / "data" / "dataset.csv"
PASTA_PROCESSADOS = RAIZ / "data" / "processados"

# Tabela -> (arquivo, colunas na ordem do CREATE TABLE).
TABELAS = {
    "Artist": ("artist.csv", ["id", "name"]),
    "Album": ("album.csv", ["id", "name"]),
    "Playlist": ("playlist.csv", ["id", "name", "num_followers",
                                  "collaborative", "num_edits",
                                  "modified_at"]),
    "Track": ("track.csv", ["id", "name", "duration", "artist_id", "album_id"]),
    "Contains": ("contains.csv", ["playlist_id", "position", "track_id"]),
}


class DadosInvalidos(Exception):
    pass


# ------------------------------------------------------------
# LEITURA E VALIDAÇÃO
# ------------------------------------------------------------

def texto(linha, numero, coluna):
    valor = linha[coluna]
    if valor == "":
        raise DadosInvalidos(f"linha {numero}: '{coluna}' vazio")
    return valor


def inteiro(linha, numero, coluna):
    valor = texto(linha, numero, coluna)
    if not valor.isdigit():
        raise DadosInvalidos(
            f"linha {numero}: '{coluna}' não é inteiro >= 0: {valor!r}"
        )
    return int(valor)


def booleano(linha, numero, coluna):
    valor = texto(linha, numero, coluna)
    if valor not in ("true", "false"):
        raise DadosInvalidos(
            f"linha {numero}: '{coluna}' não é true/false: {valor!r}"
        )
    return int(valor == "true")


def data_utc(linha, numero, coluna):
    segundos = inteiro(linha, numero, coluna)
    # A coluna do banco é DATE: um horário diferente de meia-noite seria
    # perdido sem aviso na conversão.
    if segundos % 86400:
        raise DadosInvalidos(
            f"linha {numero}: '{coluna}' não é meia-noite UTC: {segundos}"
        )
    return datetime.fromtimestamp(segundos, timezone.utc).date().isoformat()


def registrar(entidades, tabela, chave, valores, numero):
    """Guarda a entidade na primeira ocorrência; nas seguintes, exige os
    mesmos atributos, para não descartar silenciosamente uma divergência."""
    anterior = entidades[tabela].setdefault(chave, valores)
    if anterior != valores:
        raise DadosInvalidos(
            f"linha {numero}: {tabela} {chave!r} com dados diferentes: "
            f"{anterior} x {valores}"
        )


def ler_dataset(caminho):
    entidades = {tabela: {} for tabela in TABELAS}
    faixas_por_playlist = {}

    # utf-8-sig: o dataset é gravado com BOM por baixar_dataset.py.
    with open(caminho, newline="", encoding="utf-8-sig") as arquivo:
        leitor = csv.DictReader(arquivo)

        # numero = linha do arquivo, contando o cabeçalho.
        for numero, linha in enumerate(leitor, start=2):
            playlist_id = inteiro(linha, numero, "playlist_id")
            posicao = inteiro(linha, numero, "posicao")
            track_id = texto(linha, numero, "track_id")
            artist_id = texto(linha, numero, "artist_id")
            album_id = texto(linha, numero, "album_id")

            registrar(entidades, "Artist", artist_id,
                      (artist_id, texto(linha, numero, "artist_nome")), numero)
            registrar(entidades, "Album", album_id,
                      (album_id, texto(linha, numero, "album_nome")), numero)
            registrar(entidades, "Playlist", playlist_id, (
                playlist_id,
                texto(linha, numero, "playlist_nome"),
                inteiro(linha, numero, "playlist_num_followers"),
                booleano(linha, numero, "playlist_collaborative"),
                inteiro(linha, numero, "playlist_num_edits"),
                data_utc(linha, numero, "playlist_modificada_em"),
            ), numero)
            registrar(entidades, "Track", track_id, (
                track_id,
                texto(linha, numero, "track_nome"),
                inteiro(linha, numero, "track_duracao_ms"),
                artist_id,
                album_id,
            ), numero)

            chave = (playlist_id, posicao)
            if chave in entidades["Contains"]:
                raise DadosInvalidos(
                    f"linha {numero}: posição {posicao} repetida "
                    f"na playlist {playlist_id}"
                )
            entidades["Contains"][chave] = (playlist_id, posicao, track_id)

            num_tracks = inteiro(linha, numero, "playlist_num_tracks")
            faixas_por_playlist.setdefault(playlist_id, [num_tracks, 0])[1] += 1

    # Confere se nenhuma faixa ficou fora do recorte.
    for playlist_id, (esperado, lido) in faixas_por_playlist.items():
        if esperado != lido:
            raise DadosInvalidos(
                f"playlist {playlist_id}: num_tracks = {esperado}, "
                f"mas o dataset tem {lido} ocorrências"
            )

    return entidades


# ------------------------------------------------------------
# GRAVAÇÃO
# ------------------------------------------------------------

def gravar(entidades, pasta):
    pasta.mkdir(parents=True, exist_ok=True)

    for tabela, (nome_arquivo, colunas) in TABELAS.items():
        # Ordenar pela chave deixa a saída idêntica a cada execução.
        linhas = sorted(entidades[tabela].values())

        with open(pasta / nome_arquivo, "w", newline="",
                  encoding="utf-8") as arquivo:
            writer = csv.writer(arquivo, lineterminator="\n")
            writer.writerow(colunas)
            writer.writerows(linhas)

        print(f"{tabela:<9} {len(linhas):>7} registros -> "
              f"{pasta / nome_arquivo}")


# ------------------------------------------------------------
# MAIN
# ------------------------------------------------------------

def main():
    argumentos = sys.argv[1:]
    dataset = Path(argumentos[0]) if argumentos else ARQUIVO_DATASET
    pasta = Path(argumentos[1]) if len(argumentos) > 1 else PASTA_PROCESSADOS

    print(f"Lendo {dataset}...")

    try:
        entidades = ler_dataset(dataset)
    except DadosInvalidos as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        print("Nenhum arquivo foi gerado.", file=sys.stderr)
        sys.exit(1)

    gravar(entidades, pasta)

    print()
    print("Dados preparados com sucesso.")


if __name__ == "__main__":
    main()
