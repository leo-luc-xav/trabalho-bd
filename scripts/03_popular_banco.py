#!/usr/bin/env python3
"""
Popula o banco spotify_mpd com os arquivos de data/processados/ (T07).

Pré-requisitos:
1. banco criado e vazio:  mysql -u <usuario> -p < scripts/01_criar_banco.sql
2. dados preparados:      python3 scripts/02_preparar_dados.py
3. dependência instalada: pip install -r requirements.txt

Uso: python3 scripts/03_popular_banco.py [pasta_processados]

Conexão por variáveis de ambiente (nunca grave a senha no código):

    MYSQL_HOST      padrão 127.0.0.1
    MYSQL_PORT      padrão 3306
    MYSQL_USER      padrão root
    MYSQL_PASSWORD  padrão vazio
    MYSQL_DATABASE  padrão spotify_mpd

A carga roda em uma única transação: se qualquer registro for recusado,
nada é gravado. Ao final, as contagens do banco são comparadas com as
dos arquivos.
"""

import csv
import os
import sys
from pathlib import Path

import pymysql


# ------------------------------------------------------------
# CONFIGURAÇÃO
# ------------------------------------------------------------

RAIZ = Path(__file__).resolve().parent.parent
PASTA_PROCESSADOS = RAIZ / "data" / "processados"

TAMANHO_LOTE = 1000

# Ordem de carga: tabelas referenciadas antes das que as referenciam.
# Tabela -> (arquivo, colunas inteiras).
TABELAS = {
    "Artist": ("artist.csv", set()),
    "Album": ("album.csv", set()),
    "Playlist": ("playlist.csv", {"id", "num_followers", "collaborative",
                                  "num_edits"}),
    "Track": ("track.csv", {"duration"}),
    "Contains": ("contains.csv", {"playlist_id", "position"}),
}


class CargaInvalida(Exception):
    pass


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
        autocommit=False,
    )


# ------------------------------------------------------------
# LEITURA
# ------------------------------------------------------------

def ler_arquivo(pasta, tabela):
    nome_arquivo, inteiras = TABELAS[tabela]
    caminho = pasta / nome_arquivo

    if not caminho.exists():
        raise CargaInvalida(
            f"{caminho} não encontrado; "
            "rode scripts/02_preparar_dados.py"
        )

    with open(caminho, newline="", encoding="utf-8") as arquivo:
        leitor = csv.reader(arquivo)
        colunas = next(leitor)
        linhas = [
            tuple(int(v) if c in inteiras else v for c, v in zip(colunas, linha))
            for linha in leitor
        ]

    return colunas, linhas


# ------------------------------------------------------------
# CARGA
# ------------------------------------------------------------

def conferir_vazio(cursor):
    # Recarregar sobre dados existentes duplicaria ou misturaria versões;
    # a reconstrução é sempre feita a partir do banco recém-criado.
    for tabela in TABELAS:
        cursor.execute(f"SELECT COUNT(*) FROM {tabela}")
        (quantidade,) = cursor.fetchone()
        if quantidade:
            raise CargaInvalida(
                f"a tabela {tabela} já tem {quantidade} registros; "
                "recrie o banco com scripts/01_criar_banco.sql"
            )


def carregar(conexao, pasta):
    esperado = {}

    with conexao.cursor() as cursor:
        conferir_vazio(cursor)

        for tabela in TABELAS:
            colunas, linhas = ler_arquivo(pasta, tabela)
            sql = (
                f"INSERT INTO {tabela} ({', '.join(colunas)}) "
                f"VALUES ({', '.join(['%s'] * len(colunas))})"
            )

            for inicio in range(0, len(linhas), TAMANHO_LOTE):
                cursor.executemany(sql, linhas[inicio:inicio + TAMANHO_LOTE])

            esperado[tabela] = len(linhas)
            print(f"{tabela:<9} {len(linhas):>7} registros inseridos")

    conexao.commit()
    return esperado


def conferir_contagens(conexao, esperado):
    print()
    print(f"{'Tabela':<9} {'Arquivo':>8} {'Banco':>8}")

    divergentes = []
    with conexao.cursor() as cursor:
        for tabela, quantidade in esperado.items():
            cursor.execute(f"SELECT COUNT(*) FROM {tabela}")
            (no_banco,) = cursor.fetchone()
            print(f"{tabela:<9} {quantidade:>8} {no_banco:>8}")
            if no_banco != quantidade:
                divergentes.append(tabela)

    if divergentes:
        raise CargaInvalida(
            f"contagens divergentes em: {', '.join(divergentes)}"
        )


# ------------------------------------------------------------
# MAIN
# ------------------------------------------------------------

def main():
    argumentos = sys.argv[1:]
    pasta = Path(argumentos[0]) if argumentos else PASTA_PROCESSADOS

    try:
        conexao = conectar()
    except pymysql.err.OperationalError as erro:
        print(f"Erro ao conectar no MySQL: {erro}", file=sys.stderr)
        sys.exit(1)

    try:
        esperado = carregar(conexao, pasta)
        conferir_contagens(conexao, esperado)
    except (CargaInvalida, pymysql.err.MySQLError) as erro:
        conexao.rollback()
        print(f"Erro: {erro}", file=sys.stderr)
        print("Nenhum registro foi gravado pela carga.", file=sys.stderr)
        sys.exit(1)
    finally:
        conexao.close()

    print()
    print("Banco populado com sucesso.")


if __name__ == "__main__":
    main()
