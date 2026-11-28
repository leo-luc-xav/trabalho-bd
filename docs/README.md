# Dataset — Trabalho de Banco de Dados I

O recorte da Parte 2 está em [data/dataset.csv](../data/dataset.csv).
O [levantamento](levantamento-dataset.md) descreve o conteúdo e registra o SHA-256.

## Dataset utilizado

O trabalho utiliza uma amostra do **Spotify Million Playlist Dataset (MPD)**.

O Million Playlist Dataset foi disponibilizado originalmente pelo Spotify
para o RecSys Challenge 2018 e contém:

- 1.000.000 de playlists;
- mais de 2 milhões de faixas únicas;
- aproximadamente 300 mil artistas.

O dataset original é dividido em arquivos contendo aproximadamente
1.000 playlists cada.

Para o desenvolvimento inicial do trabalho, utilizamos o primeiro
conjunto:

`mpd.slice.0-999.json`

Esse arquivo contém 1.000 playlists.

## Fonte oficial

Spotify Million Playlist Dataset:

https://www.aicrowd.com/challenges/spotify-million-playlist-dataset-challenge

Spotify Research:

https://research.atspotify.com/2020/09/the-million-playlist-dataset-remastered

## Como obter o CSV

Se o CSV estiver ausente, execute na raiz do projeto:

    python3 scripts/baixar_dataset.py
    sha256sum data/dataset.csv

O script baixa o JSON de um espelho público no GitHub, converte o
recorte e grava `data/dataset.csv`. A execução substitui um CSV existente.
Compare o SHA-256 com o registrado no [levantamento](levantamento-dataset.md).

## Documentação do projeto

- [Inventário de arquivos e pastas](../INVENTARIO.md)
- [Reconstrução e testes](reconstruir-banco.md)
- [Validação do banco](validacao-banco.md)
- [Relatório da Parte 2](relatorio-parte2.pdf)

## Links da Parte 1

- **Documento da Parte 1 (Overleaf):**  
  https://www.overleaf.com/3866979274sdgbmxtnjwsj#59caac

- **Dataset utilizado no trabalho (Google Sheets):**  
  https://docs.google.com/spreadsheets/d/1EcOmmLXGHlNQO0O91EkX2WBzx9sLmkN-F6ZfCrSr3tM/edit?usp=sharing
