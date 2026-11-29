# Banco de Dados I — Grupo 9 — Parte 2

Entrega baseada nos modelos revisados desta pasta. O banco `spotify_mpd`
contém as tabelas Artist, Album, Playlist, Track e Contains. Playlist
preserva `collaborative`, `num_edits` e `modified_at`; a chave de Contains
é `(track_id, playlist_id, position)`, com `UNIQUE (playlist_id, position)`.

O [inventário do projeto](INVENTARIO.md) descreve cada arquivo e pasta.

## Arquivos da entrega

| Entregável | Local |
|---|---|
| Relatório final em PDF | [docs/relatorio-parte2.pdf](docs/relatorio-parte2.pdf) |
| Fonte LaTeX e imagens para Overleaf | [docs/relatorio/latex/](docs/relatorio/latex/) |
| Conceitual revisado | [modelo-conceitual.brM3](modelo-conceitual.brM3) e [PNG](modelo-conceitual.png) |
| Lógico revisado | [modelo-logico.brM3](modelo-logico.brM3) e [PNG](modelo-logico.png) |
| Físico final | [modelo-fisico.txt](modelo-fisico.txt) e [documentação](docs/modelos/modelo-fisico.md) |
| Recorte do dataset | [data/dataset.csv](data/dataset.csv) |
| Levantamento do dataset | [docs/levantamento-dataset.md](docs/levantamento-dataset.md) |
| Criação, preparação e carga | [scripts/](scripts/) — arquivos 01, 02 e 03 |
| Validação e comparação com a fonte | [scripts/04_validar_banco.sql](scripts/04_validar_banco.sql) e [scripts/05_comparar_com_dataset.py](scripts/05_comparar_com_dataset.py) |
| Dez capturas obrigatórias | [docs/evidencias/capturas/](docs/evidencias/capturas/) |
| Registro consolidado dos testes | [docs/evidencias/integridade-resumo.txt](docs/evidencias/integridade-resumo.txt) |
| Conferência final | [docs/revisao-final.md](docs/revisao-final.md) |

## Sintonia — Parte 4

O Sintonia recomenda playlists do recorte com compatibilidade percentual,
filtros e ordenação ajustável. A aplicação também sugere artistas, apresenta
categorias de exploração, guarda favoritos no navegador e exporta faixas
em CSV. Consulte o [guia de execução e demonstração](aplicacao/README.md)
e o [registro das melhorias](aplicacao/MELHORIAS-IMPLEMENTADAS.md).

## Reconstrução do banco

Pré-requisitos: MySQL 8.0, Python 3.10 ou superior e a dependência de
`requirements.txt`. Os comandos devem ser executados na raiz deste
projeto. O primeiro comando SQL apaga e recria `spotify_mpd`.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

mysql -h 127.0.0.1 -u root -p < scripts/01_criar_banco.sql
python3 scripts/02_preparar_dados.py

export MYSQL_USER=root
export MYSQL_PASSWORD='<senha-do-seu-MySQL>'
python3 scripts/03_popular_banco.py

mysql -h 127.0.0.1 -u root -p -t < scripts/04_validar_banco.sql
python3 scripts/05_comparar_com_dataset.py
```

Os scripts Python também aceitam `MYSQL_HOST`, `MYSQL_PORT` e
`MYSQL_DATABASE`. As instruções para Docker e para os testes estão em
[docs/reconstruir-banco.md](docs/reconstruir-banco.md).

## Resultados registrados em 1 de novembro de 2026

| Tabela | Registros |
|---|---:|
| Artist | 9.754 |
| Album | 19.261 |
| Playlist | 1.000 |
| Track | 34.443 |
| Contains | 67.503 |

Os quatro testes fornecidos aprovaram 78 verificações: 26 de criação,
28 de preparação, 15 de carga e 9 de validação. As 37 verificações do
SQL retornaram `OK`; as seis comparações diretas com o CSV não
encontraram registros ausentes, adicionais ou diferentes. Os metadados
dos bancos criados por `modelo-fisico.txt` e por `01_criar_banco.sql`
coincidiram para todas as colunas, chaves, ações referenciais e restrições.

As capturas foram obtidas do cliente MySQL executando, em cada tabela,
`SELECT COUNT(*) FROM <tabela>;` e `SELECT * FROM <tabela> LIMIT 10;`.
As consultas e as transcrições estão em
[docs/evidencias/capturas-consultas.txt](docs/evidencias/capturas-consultas.txt).

O PDF e o projeto Overleaf usam exclusivamente os modelos, dados e
scripts desta entrega. A fonte LaTeX conserva a estrutura do relatório anterior. O PDF desta
revisão foi compilado com pdfLaTeX e usa Latin Modern quando a fonte
Times do TeX está indisponível.
`data/processados/` é gerado pelo script 02 e não precisa ser distribuído.
Os registros de 1 de novembro documentam a execução dos testes daquela
revisão. A atualização posterior do modelo lógico passou
`Playlist.collaborative` para `BOOLEAN` e foi incorporada ao relatório.
Os registros de 29 de outubro estão em `docs/evidencias/historico/`.
