#!/usr/bin/env python3
"""
Testa scripts/02_preparar_dados.py (T06).

Confere a saída contra o dataset original, sem reutilizar a lógica do
script, e confere que dados inconsistentes são rejeitados sem gerar
arquivos. Os totais esperados vêm do levantamento do dataset (T02).

Uso: python3 scripts/testes/testar_preparacao.py
"""

import csv
import hashlib
import subprocess
import sys
import tempfile
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent
SCRIPT = RAIZ / "scripts" / "02_preparar_dados.py"
DATASET = RAIZ / "data" / "dataset.csv"

ESPERADO = {
    "artist.csv": 9754,
    "album.csv": 19261,
    "playlist.csv": 1000,
    "track.csv": 34443,
    "contains.csv": 67503,
}
FAIXAS_REPETIDAS_NA_PLAYLIST = 751

falhas = 0


def verificar(descricao, condicao, detalhe=""):
    global falhas
    if condicao:
        print(f"PASS  {descricao}")
    else:
        falhas += 1
        print(f"FAIL  {descricao}{' — ' + detalhe if detalhe else ''}")


def executar(dataset, pasta):
    return subprocess.run(
        [sys.executable, "-I", str(SCRIPT), str(dataset), str(pasta)],
        capture_output=True, text=True,
    )


def ler(pasta, nome):
    with open(pasta / nome, newline="", encoding="utf-8") as arquivo:
        return list(csv.DictReader(arquivo))


def hashes(pasta):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(pasta.glob("*.csv"))}


def testar_saida(pasta):
    resultado = executar(DATASET, pasta)
    verificar("preparação executa sem erro", resultado.returncode == 0,
              resultado.stderr.strip())
    if resultado.returncode != 0:
        return

    tabelas = {nome: ler(pasta, nome) for nome in ESPERADO}
    for nome, total in ESPERADO.items():
        verificar(f"{nome}: {total} registros", len(tabelas[nome]) == total,
                  f"obtido {len(tabelas[nome])}")

    for nome, chave in [("artist.csv", ("id",)), ("album.csv", ("id",)),
                        ("playlist.csv", ("id",)), ("track.csv", ("id",)),
                        ("contains.csv", ("playlist_id", "position"))]:
        chaves = [tuple(linha[c] for c in chave) for linha in tabelas[nome]]
        verificar(f"{nome}: chave {chave} sem repetição",
                  len(chaves) == len(set(chaves)))

    artistas = {l["id"] for l in tabelas["artist.csv"]}
    albuns = {l["id"] for l in tabelas["album.csv"]}
    playlists = {l["id"] for l in tabelas["playlist.csv"]}
    faixas = {l["id"] for l in tabelas["track.csv"]}
    verificar("track.artist_id existe em artist",
              all(l["artist_id"] in artistas for l in tabelas["track.csv"]))
    verificar("track.album_id existe em album",
              all(l["album_id"] in albuns for l in tabelas["track.csv"]))
    verificar("contains.playlist_id existe em playlist",
              all(l["playlist_id"] in playlists for l in tabelas["contains.csv"]))
    verificar("contains.track_id existe em track",
              all(l["track_id"] in faixas for l in tabelas["contains.csv"]))

    # Cada linha do dataset deve virar exatamente uma ocorrência, com os
    # mesmos valores, sem trim nem outra transformação.
    with open(DATASET, newline="", encoding="utf-8-sig") as arquivo:
        original = list(csv.DictReader(arquivo))
    ocorrencias = {(l["playlist_id"], l["position"]): l["track_id"]
                   for l in tabelas["contains.csv"]}
    verificar("toda linha do dataset está em contains com a mesma faixa",
              all(ocorrencias.get((l["playlist_id"], l["posicao"]))
                  == l["track_id"] for l in original))

    track = {l["id"]: l for l in tabelas["track.csv"]}
    verificar("nomes e durações das faixas iguais à fonte",
              all(track[l["track_id"]]["name"] == l["track_nome"]
                  and track[l["track_id"]]["duration"] == l["track_duracao_ms"]
                  for l in original))

    # Conversão conferida por outro caminho (time.gmtime), não o do script.
    playlist = {l["id"]: l for l in tabelas["playlist.csv"]}
    verificar("collaborative, num_edits e modified_at iguais à fonte",
              all(playlist[l["playlist_id"]]["collaborative"]
                  == {"true": "1", "false": "0"}[l["playlist_collaborative"]]
                  and playlist[l["playlist_id"]]["num_edits"]
                  == l["playlist_num_edits"]
                  and playlist[l["playlist_id"]]["modified_at"]
                  == time.strftime("%Y-%m-%d", time.gmtime(
                      int(l["playlist_modificada_em"])))
                  for l in original))

    pares = {}
    for l in tabelas["contains.csv"]:
        par = (l["playlist_id"], l["track_id"])
        pares[par] = pares.get(par, 0) + 1
    repetidos = sum(1 for n in pares.values() if n > 1)
    verificar(f"{FAIXAS_REPETIDAS_NA_PLAYLIST} faixas repetidas na mesma "
              "playlist preservadas", repetidos == FAIXAS_REPETIDAS_NA_PLAYLIST,
              f"obtido {repetidos}")

    primeira = hashes(pasta)
    executar(DATASET, pasta)
    verificar("segunda execução gera arquivos idênticos",
              hashes(pasta) == primeira)


def testar_rejeicao(temporario):
    with open(DATASET, newline="", encoding="utf-8-sig") as arquivo:
        leitor = csv.DictReader(arquivo)
        cabecalho = leitor.fieldnames
        base = [next(leitor) for _ in range(3)]

    # Recorte consistente de 3 linhas; cada caso estraga um único ponto e
    # exige a mensagem correspondente, para não passar pelo motivo errado.
    for linha in base:
        linha["playlist_num_tracks"] = str(len(base))

    casos = {
        "faixa com nome diferente": (lambda l: l[1].update(
            track_id=l[0]["track_id"], track_nome="outro nome"),
            "com dados diferentes"),
        "posição repetida na playlist": (lambda l: l[1].update(
            posicao=l[0]["posicao"]), "repetida na playlist"),
        "campo obrigatório vazio": (lambda l: l[2].update(artist_nome=""),
                                    "'artist_nome' vazio"),
        "duração negativa": (lambda l: l[0].update(track_duracao_ms="-1"),
                             "'track_duracao_ms' não é inteiro"),
        "collaborative fora de true/false": (lambda l: [x.update(
            playlist_collaborative="sim") for x in l],
            "'playlist_collaborative' não é true/false"),
        "modified_at fora da meia-noite UTC": (lambda l: [x.update(
            playlist_modificada_em="1493424001") for x in l],
            "não é meia-noite UTC"),
        "num_tracks diferente das ocorrências": (
            lambda l: [x.update(playlist_num_tracks="4") for x in l],
            "num_tracks = 4"),
    }

    dataset = temporario / "dataset.csv"
    gravar_dataset(dataset, cabecalho, base)
    resultado = executar(dataset, temporario / "controle")
    verificar("aceita o recorte de controle", resultado.returncode == 0,
              resultado.stderr.strip())

    for descricao, (alterar, mensagem) in casos.items():
        linhas = [dict(l) for l in base]
        alterar(linhas)
        gravar_dataset(dataset, cabecalho, linhas)

        pasta = temporario / descricao.replace(" ", "_")
        resultado = executar(dataset, pasta)
        verificar(f"rejeita {descricao}",
                  resultado.returncode == 1 and mensagem in resultado.stderr
                  and not pasta.exists(),
                  f"exit {resultado.returncode}, stderr: "
                  f"{resultado.stderr.strip()}")


def gravar_dataset(caminho, cabecalho, linhas):
    with open(caminho, "w", newline="", encoding="utf-8-sig") as arquivo:
        writer = csv.DictWriter(arquivo, fieldnames=cabecalho)
        writer.writeheader()
        writer.writerows(linhas)


def main():
    with tempfile.TemporaryDirectory() as temporario:
        temporario = Path(temporario)
        testar_saida(temporario / "saida")
        testar_rejeicao(temporario)

    print()
    if falhas:
        print(f"RESULTADO: {falhas} teste(s) falharam")
        sys.exit(1)
    print("RESULTADO: todos os testes passaram")


if __name__ == "__main__":
    main()
