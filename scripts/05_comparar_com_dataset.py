#!/usr/bin/env python3
"""
Compara o banco populado com data/dataset.csv, registro a registro (T09).

Lê o dataset bruto, sem passar por scripts/02_preparar_dados.py, para que
um erro na preparação não seja repetido na conferência. Confere:

1. ocorrências: cada linha do dataset (playlist, posição, faixa) existe em
   Contains, e Contains não tem ocorrência que não esteja no dataset;
2. entidades: nomes e atributos de Artist, Album, Playlist e Track iguais
   aos da fonte;
3. campos agregados omitidos do modelo (num_tracks, num_albums,
   num_artists, duracao_ms): os valores da fonte podem ser recalculados a
   partir do banco.

Uso: python3 scripts/05_comparar_com_dataset.py [dataset.csv]

Conexão pelas mesmas variáveis de ambiente de scripts/03_popular_banco.py
(MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE).

Termina com código 1 se encontrar qualquer divergência.
"""

import csv
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import pymysql


# ------------------------------------------------------------
# CONFIGURAÇÃO
# ------------------------------------------------------------

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_DATASET = RAIZ / "data" / "dataset.csv"

# Quantos exemplos de divergência mostrar por verificação.
EXEMPLOS = 5


# ------------------------------------------------------------
# CONEXÃO
# ------------------------------------------------------------

def conectar():
    return pymysql.connect(
        host=os.environ.get("MYSQL_HOST", "127.0.0.1"),
        port=int(os.environ.get("MYSQL_PORT", "3306")),
        user=os.environ.get("MYSQL_USER", "root"),
        password=os.environ.get("MYSQL_PASSWORD", ""),
        database=os.environ.get("MYSQL_DATABASE", "spotify_mpd"),
        charset="utf8mb4",
    )


def consultar(conexao, sql):
    with conexao.cursor() as cursor:
        cursor.execute(sql)
        return cursor.fetchall()


# ------------------------------------------------------------
# FONTE
# ------------------------------------------------------------

def data_utc(timestamp):
    return datetime.fromtimestamp(int(timestamp), tz=timezone.utc).date()


def ler_dataset(caminho):
    """Monta, a partir da fonte, o que cada tabela deveria conter."""
    ocorrencias = set()
    artistas, albuns, faixas, playlists, agregados = {}, {}, {}, {}, {}

    # utf-8-sig: o arquivo começa com BOM.
    with open(caminho, newline="", encoding="utf-8-sig") as arquivo:
        for linha in csv.DictReader(arquivo):
            playlist = int(linha["playlist_id"])
            ocorrencias.add((playlist, int(linha["posicao"]), linha["track_id"]))
            artistas[linha["artist_id"]] = linha["artist_nome"]
            albuns[linha["album_id"]] = linha["album_nome"]
            faixas[linha["track_id"]] = (
                linha["track_nome"], int(linha["track_duracao_ms"]),
                linha["artist_id"], linha["album_id"],
            )
            playlists[playlist] = (
                linha["playlist_nome"], int(linha["playlist_num_followers"]),
                int(linha["playlist_collaborative"] == "true"),
                int(linha["playlist_num_edits"]),
                data_utc(linha["playlist_modificada_em"]),
            )
            agregados[playlist] = (
                int(linha["playlist_num_tracks"]),
                int(linha["playlist_num_albums"]),
                int(linha["playlist_num_artists"]),
                int(linha["playlist_duracao_ms"]),
            )

    return ocorrencias, artistas, albuns, faixas, playlists, agregados


# ------------------------------------------------------------
# COMPARAÇÃO
# ------------------------------------------------------------

def comparar(nome, fonte, banco):
    """Compara dois dicionários chave -> valor; devolve o nº de divergências."""
    ausentes = sorted(fonte.keys() - banco.keys())
    sobrando = sorted(banco.keys() - fonte.keys())
    diferentes = sorted(k for k in fonte.keys() & banco.keys() if fonte[k] != banco[k])
    total = len(ausentes) + len(sobrando) + len(diferentes)

    status = "OK   " if total == 0 else "FALHA"
    print(f"{status} {nome}: {len(fonte)} na fonte, {len(banco)} no banco, "
          f"{len(ausentes)} ausentes, {len(sobrando)} a mais, "
          f"{len(diferentes)} diferentes")

    for rotulo, chaves in (("ausente no banco", ausentes),
                           ("só no banco", sobrando),
                           ("diferente", diferentes)):
        for chave in chaves[:EXEMPLOS]:
            print(f"      {rotulo}: {chave!r} fonte={fonte.get(chave)!r} "
                  f"banco={banco.get(chave)!r}")

    return total


def main():
    argumentos = sys.argv[1:]
    caminho = Path(argumentos[0]) if argumentos else ARQUIVO_DATASET

    if not caminho.exists():
        print(f"Erro: {caminho} não encontrado", file=sys.stderr)
        sys.exit(1)

    print(f"Lendo {caminho.name}...")
    ocorrencias, artistas, albuns, faixas, playlists, agregados = ler_dataset(caminho)

    try:
        conexao = conectar()
    except pymysql.err.OperationalError as erro:
        print(f"Erro ao conectar no MySQL: {erro}", file=sys.stderr)
        sys.exit(1)

    try:
        divergencias = 0

        # Ocorrências são comparadas como conjunto: a chave já é a linha toda.
        banco = consultar(conexao, "SELECT playlist_id, position, track_id FROM Contains")
        divergencias += comparar(
            "Contains (playlist, posição, faixa)",
            {o: True for o in ocorrencias},
            {tuple(o): True for o in banco},
        )

        divergencias += comparar(
            "Artist (nome)", artistas,
            dict(consultar(conexao, "SELECT id, name FROM Artist")),
        )
        divergencias += comparar(
            "Album (nome)", albuns,
            dict(consultar(conexao, "SELECT id, name FROM Album")),
        )
        divergencias += comparar(
            "Track (nome, duração, artista, álbum)", faixas,
            {r[0]: tuple(r[1:]) for r in consultar(
                conexao,
                "SELECT id, name, duration, artist_id, album_id FROM Track")},
        )
        divergencias += comparar(
            "Playlist (nome, seguidores, colaborativa, edições, modificação)",
            playlists,
            {r[0]: tuple(r[1:]) for r in consultar(
                conexao,
                "SELECT id, name, num_followers, collaborative, num_edits, "
                "modified_at FROM Playlist")},
        )
        divergencias += comparar(
            "Agregados recalculados (faixas, álbuns, artistas, duração)",
            agregados,
            {r[0]: tuple(int(v) for v in r[1:]) for r in consultar(
                conexao,
                "SELECT c.playlist_id, COUNT(*), COUNT(DISTINCT t.album_id), "
                "COUNT(DISTINCT t.artist_id), SUM(t.duration) "
                "FROM Contains c JOIN Track t ON t.id = c.track_id "
                "GROUP BY c.playlist_id")},
        )
    except pymysql.err.MySQLError as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        sys.exit(1)
    finally:
        conexao.close()

    print()
    if divergencias:
        print(f"{divergencias} divergência(s) entre o banco e o dataset.")
        sys.exit(1)
    print("Banco idêntico ao dataset: nenhum registro perdido ou alterado.")


if __name__ == "__main__":
    main()
