# Validação de integridade e consistência — Parte 2 (T09)

Consultas: [`scripts/04_validar_banco.sql`](../scripts/04_validar_banco.sql).
Comparação com o dataset: [`scripts/05_comparar_com_dataset.py`](../scripts/05_comparar_com_dataset.py).
Teste das duas: [`scripts/testes/testar_validacao.sh`](../scripts/testes/testar_validacao.sh).
Execução registrada: [`evidencias/validacao-banco.txt`](evidencias/validacao-banco.txt).
Como executar: [`reconstruir-banco.md`](reconstruir-banco.md#validar-o-banco-populado).

## Resultado

A execução registrada em 1 de novembro de 2026 teve **37 de 37
verificações OK** no banco e **nenhuma divergência** em relação a
`data/dataset.csv`. Nenhum registro foi perdido, duplicado ou alterado na
carga. A PK tripla e a restrição UNIQUE são conferidas separadamente.

## Levantamento usado como referência

Valores contados diretamente em `data/dataset.csv` (uma linha por
ocorrência de faixa em playlist):

| Item | Valor |
|---|---|
| Linhas (ocorrências) | 67.503 |
| Playlists distintas | 1.000 |
| Faixas distintas | 34.443 |
| Artistas distintos | 9.754 |
| Álbuns distintos | 19.261 |
| Faixas repetidas na mesma playlist | 751 (782 ocorrências além da primeira) |
| Playlists colaborativas / não colaborativas | 26 / 974 |
| Faixas com duração 0 | 2 (3 ocorrências) |
| Campos vazios | 0 |
| Soma de `playlist_num_tracks` | 67.503 |

## Verificações no banco (`04_validar_banco.sql`)

| Grupo | O que confere | Esperado |
|---|---|---|
| 1. Quantidades | Registros de cada tabela | Valores do levantamento |
| 2. Chaves declaradas | PK de cada tabela, UNIQUE composto de Contains; as 4 FKs, com colunas, tabela referenciada e ações ON DELETE/ON UPDATE | Iguais ao modelo físico |
| 3. Unicidade | IDs repetidos; (playlist, posição) repetido em Contains | 0 |
| 4. Integridade referencial | Track sem Artist ou Album; Contains sem Playlist ou Track | 0 |
| 5. Cardinalidades mínimas | Playlist sem faixa; faixa fora de playlist; artista ou álbum sem faixa | 0 |
| 6. Ocorrências | Posições de cada playlist contínuas de 0 a n−1; faixas repetidas na mesma playlist | 0 lacunas; 751 repetições, 782 ocorrências extras |
| 7. Domínio | Nomes vazios; colaborativas e não colaborativas; duração 0; formato `spotify:<tipo>:<base62>` dos IDs | 0; 26 e 974; 2; 0 |

O grupo 2 consulta o `information_schema`: confere que as restrições
existem, e não só que os dados as respeitam. O grupo 6 é o que mais
interessa para identificar registros perdidos, porque uma ocorrência
ausente abriria uma lacuna nas posições da playlist.

## Comparação com o dataset (`05_comparar_com_dataset.py`)

Lê o dataset bruto, sem usar a preparação da T06, e compara:

| Verificação | Resultado |
|---|---|
| Ocorrências (playlist, posição, faixa), nos dois sentidos | 67.503 iguais; 0 ausentes, 0 a mais |
| Artist: nome | 9.754 iguais |
| Album: nome | 19.261 iguais |
| Track: nome, duração, artista, álbum | 34.443 iguais |
| Playlist: nome, seguidores, colaborativa, edições, data de modificação | 1.000 iguais |
| Campos agregados omitidos do modelo, recalculados pelo banco | 1.000 playlists iguais |

A última linha confirma a decisão de modelagem: `num_tracks`,
`num_albums`, `num_artists` e `duracao_ms` (com prefixo `playlist_` no CSV) correspondem a
`COUNT(*)`, `COUNT(DISTINCT album_id)`, `COUNT(DISTINCT artist_id)` e
`SUM(duration)` das faixas de cada playlist em Contains.

## Como se sabe que a validação detecta erros

`testar_validacao.sh` estraga os dados de propósito e confere que as
verificações certas acusam `FALHA`:

| Alteração | Verificações que acusaram |
|---|---|
| Apagar uma ocorrência de Contains | 1.5 (quantidade) e 6.1 (lacuna nas posições) |
| Inserir faixa com artista e álbum inexistentes | 1.4, 4.1, 4.2 e 5.2 |
| Inserir playlist sem faixas | 1.3, 5.1 e 7.3 |
| Remover UNIQUE de Contains | 2.4; restrição restaurada ao final |
| Remover uma linha do dataset | Comparação de Contains |
| Alterar o nome de um artista no dataset | Comparação de Artist |

As alterações nos dados são feitas numa transação desfeita com `ROLLBACK`,
e as do dataset numa cópia temporária; o teste confere ao final que o
banco continua intacto. A remoção de UNIQUE usa ALTER TABLE, que faz
COMMIT implícito; a restrição é recriada imediatamente, e o índice de
apoio temporário da FK é removido.
