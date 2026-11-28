#!/usr/bin/env python3
"""
Teste de ponta a ponta da população do banco (T07/T08).

Em uma instância MySQL de teste:
1. recria o banco com scripts/01_criar_banco.sql;
2. prepara os dados com scripts/02_preparar_dados.py;
3. popula o banco com scripts/03_popular_banco.py;
4. compara cada registro do banco com os arquivos de data/processados/;
5. confere que uma carga com erro não grava nada e que recarregar
   sobre um banco populado é recusado.

APAGA o banco spotify_mpd. Use só em instância de teste.

Por padrão, usa o contêiner descartável bd-grupo9-mysql
(ver scripts/testes/testar_criacao.sh), lendo a senha do próprio
contêiner. Termina com o banco populado.

Uso: .venv/bin/python scripts/testes/testar_carga.py
"""

import csv
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

import pymysql

RAIZ = Path(__file__).resolve().parent.parent.parent
CRIACAO = RAIZ / "scripts" / "01_criar_banco.sql"
PREPARACAO = RAIZ / "scripts" / "02_preparar_dados.py"
CARGA = RAIZ / "scripts" / "03_popular_banco.py"
PROCESSADOS = RAIZ / "data" / "processados"
CONTEINER = os.environ.get("CONTEINER", "bd-grupo9-mysql")

# Tabela -> (arquivo, chave primária, colunas inteiras).
TABELAS = {
    "Artist": ("artist.csv", "id", set()),
    "Album": ("album.csv", "id", set()),
    "Playlist": ("playlist.csv", "id",
                 {"id", "num_followers", "collaborative", "num_edits"}),
    "Track": ("track.csv", "id", {"duration"}),
    "Contains": ("contains.csv", "track_id, playlist_id, position",
                 {"playlist_id", "position"}),
}

falhas = 0


def verificar(descricao, condicao, detalhe=""):
    global falhas
    if condicao:
        print(f"PASS  {descricao}")
    else:
        falhas += 1
        print(f"FAIL  {descricao}{' — ' + detalhe if detalhe else ''}")


def ambiente():
    env = dict(os.environ)
    env.setdefault("MYSQL_HOST", "127.0.0.1")
    env.setdefault("MYSQL_PORT", "3307")
    env.setdefault("MYSQL_USER", "root")
    if "MYSQL_PASSWORD" not in env:
        # A senha fica só em memória, lida do contêiner de teste.
        env["MYSQL_PASSWORD"] = subprocess.run(
            ["docker", "exec", CONTEINER, "printenv", "MYSQL_ROOT_PASSWORD"],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
    return env


def recriar_banco(env):
    with open(CRIACAO, "rb") as sql:
        if "MYSQL_CMD" in env:
            comando = env["MYSQL_CMD"].split()
        else:
            comando = ["docker", "exec", "-i", CONTEINER, "sh", "-c",
                       'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql -uroot']
        return subprocess.run(comando, stdin=sql, capture_output=True,
                              text=False).returncode == 0


def rodar(script, *argumentos, env):
    return subprocess.run([sys.executable, str(script), *map(str, argumentos)],
                          capture_output=True, text=True, env=env)


def conectar(env):
    return pymysql.connect(
        host=env["MYSQL_HOST"], port=int(env["MYSQL_PORT"]),
        user=env["MYSQL_USER"], password=env["MYSQL_PASSWORD"],
        database=env.get("MYSQL_DATABASE", "spotify_mpd"), charset="utf8mb4",
    )


def consultar(env, sql):
    conexao = conectar(env)
    try:
        with conexao.cursor() as cursor:
            cursor.execute(sql)
            return cursor.fetchall()
    finally:
        conexao.close()


# O PyMySQL devolve DATE como datetime.date.
DATAS = {"modified_at"}


def converter(coluna, valor, inteiras):
    if coluna in inteiras:
        return int(valor)
    if coluna in DATAS:
        return date.fromisoformat(valor)
    return valor


def ler_csv(nome, inteiras):
    with open(PROCESSADOS / nome, newline="", encoding="utf-8") as arquivo:
        leitor = csv.reader(arquivo)
        colunas = next(leitor)
        return colunas, [
            tuple(converter(c, v, inteiras) for c, v in zip(colunas, l))
            for l in leitor
        ]


def testar_carga_completa(env):
    verificar("banco recriado vazio", recriar_banco(env))

    resultado = rodar(PREPARACAO, env=env)
    verificar("preparação dos dados", resultado.returncode == 0,
              resultado.stderr.strip())

    resultado = rodar(CARGA, env=env)
    verificar("carga executa sem erro", resultado.returncode == 0,
              resultado.stderr.strip())
    if resultado.returncode != 0:
        return
    print(resultado.stdout.rstrip())

    for tabela, (nome, chave, inteiras) in TABELAS.items():
        colunas, esperado = ler_csv(nome, inteiras)
        obtido = consultar(
            env, f"SELECT {', '.join(colunas)} FROM {tabela} ORDER BY {chave}")
        indices_chave = [colunas.index(c.strip()) for c in chave.split(",")]
        esperado = sorted(esperado, key=lambda linha: tuple(
            linha[i] for i in indices_chave))
        # Comparação exata, registro a registro (inclui espaços nas pontas).
        verificar(f"{tabela}: {len(esperado)} registros idênticos aos do arquivo",
                  list(obtido) == esperado,
                  f"banco {len(obtido)}, arquivo {len(esperado)}")

    orfaos = consultar(env, """
        SELECT
          (SELECT COUNT(*) FROM Track t
             LEFT JOIN Artist a ON a.id = t.artist_id WHERE a.id IS NULL),
          (SELECT COUNT(*) FROM Track t
             LEFT JOIN Album a ON a.id = t.album_id WHERE a.id IS NULL),
          (SELECT COUNT(*) FROM Contains c
             LEFT JOIN Playlist p ON p.id = c.playlist_id WHERE p.id IS NULL),
          (SELECT COUNT(*) FROM Contains c
             LEFT JOIN Track t ON t.id = c.track_id WHERE t.id IS NULL)
    """)[0]
    verificar("nenhuma chave estrangeira órfã", orfaos == (0, 0, 0, 0),
              str(orfaos))

    (repetidas,) = consultar(env, """
        SELECT COUNT(*) FROM (
          SELECT playlist_id, track_id FROM Contains
          GROUP BY playlist_id, track_id HAVING COUNT(*) > 1) r
    """)[0]
    verificar("751 faixas repetidas na mesma playlist preservadas",
              repetidas == 751, f"obtido {repetidas}")

    (divergentes,) = consultar(env, """
        SELECT COUNT(*) FROM (
          SELECT playlist_id, COUNT(*) n, MAX(position) m FROM Contains
          GROUP BY playlist_id HAVING m <> n - 1) d
    """)[0]
    verificar("posições de cada playlist contínuas a partir de 0",
              divergentes == 0, f"{divergentes} playlists")

    resultado = rodar(CARGA, env=env)
    verificar("recarga sobre banco populado é recusada",
              resultado.returncode == 1 and "já tem" in resultado.stderr,
              resultado.stderr.strip())


def testar_rollback(env):
    verificar("banco recriado para o teste de erro", recriar_banco(env))

    with tempfile.TemporaryDirectory() as temporario:
        pasta = Path(temporario)
        for nome, _, _ in TABELAS.values():
            shutil.copy(PROCESSADOS / nome, pasta / nome)
        # Erro só na última tabela: as anteriores já teriam sido inseridas.
        with open(pasta / "contains.csv", "a", encoding="utf-8") as arquivo:
            arquivo.write("0,9999,spotify:track:inexistente\n")

        resultado = rodar(CARGA, pasta, env=env)

    verificar("carga com faixa inexistente falha",
              resultado.returncode == 1 and "foreign key" in resultado.stderr,
              resultado.stderr.strip())
    contagens = consultar(env, " UNION ALL ".join(
        f"SELECT COUNT(*) FROM {t}" for t in TABELAS))
    verificar("carga com erro não deixa registros",
              all(c == (0,) for c in contagens), str(contagens))


def main():
    env = ambiente()
    testar_rollback(env)
    # Por último, para o teste terminar com o banco populado.
    testar_carga_completa(env)

    print()
    if falhas:
        print(f"RESULTADO: {falhas} teste(s) falharam")
        sys.exit(1)
    print("RESULTADO: todos os testes passaram")


if __name__ == "__main__":
    main()
