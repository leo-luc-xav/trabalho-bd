# Modelo físico — Parte 2 (T04)

Implementação: [`scripts/01_criar_banco.sql`](../../scripts/01_criar_banco.sql).
Testes da criação: [`scripts/testes/testar_criacao.sh`](../../scripts/testes/testar_criacao.sh).

## SGBD

**MySQL 8.0**, engine InnoDB (necessária para chaves estrangeiras), banco
`spotify_mpd`, charset `utf8mb4` (nomes de faixas e artistas têm acentos e
caracteres não latinos).

## Tabelas

### Artist

| Coluna | Tipo | Nulo | Restrição |
|---|---|---|---|
| id | VARCHAR(64) ascii_bin | não | PK |
| name | VARCHAR(255) | não | |

### Album

| Coluna | Tipo | Nulo | Restrição |
|---|---|---|---|
| id | VARCHAR(64) ascii_bin | não | PK |
| name | VARCHAR(255) | não | |

### Playlist

| Coluna | Tipo | Nulo | Restrição |
|---|---|---|---|
| id | INT UNSIGNED | não | PK |
| name | VARCHAR(255) | não | |
| num_followers | INT UNSIGNED | não | |
| collaborative | BOOLEAN | não | CHECK (0, 1) |
| num_edits | INT UNSIGNED | não | |
| modified_at | DATE | não | |

### Track

| Coluna | Tipo | Nulo | Restrição |
|---|---|---|---|
| id | VARCHAR(64) ascii_bin | não | PK |
| name | VARCHAR(255) | não | |
| duration | INT UNSIGNED (ms) | não | ≥ 0 |
| artist_id | VARCHAR(64) ascii_bin | não | FK → Artist(id) |
| album_id | VARCHAR(64) ascii_bin | não | FK → Album(id) |

### Contains

PK composta: `(track_id, playlist_id, position)`.
Restrição `UQ_Contains_Playlist_Position`: `UNIQUE (playlist_id, position)`.

| Coluna | Tipo | Nulo | Restrição |
|---|---|---|---|
| playlist_id | INT UNSIGNED | não | PK, FK → Playlist(id) |
| position | INT UNSIGNED | não | PK |
| track_id | VARCHAR(64) ascii_bin | não | PK, FK → Track(id) |

## Integridade referencial

| Chave estrangeira | ON DELETE | ON UPDATE | Motivo |
|---|---|---|---|
| Track.artist_id → Artist | RESTRICT | CASCADE | Não pode existir faixa sem artista (cardinalidade 1,1) |
| Track.album_id → Album | RESTRICT | CASCADE | Não pode existir faixa sem álbum (cardinalidade 1,1) |
| Contains.playlist_id → Playlist | CASCADE | CASCADE | A ocorrência só existe dentro da playlist; excluir a playlist exclui suas posições |
| Contains.track_id → Track | RESTRICT | CASCADE | Excluir uma faixa apagaria posições de playlists alheias sem aviso |

## Decisões

1. **PK de Contains = (track_id, playlist_id, position).** Segue a chave tripla
   do modelo lógico. A restrição `UNIQUE (playlist_id, position)` permite
   repetir a faixa em posições diferentes e impede duas faixas na mesma posição.
2. **IDs guardados como a URI completa** (`spotify:track:...`), igual à fonte:
   carga sem transformação e rastreável até o dataset.
3. **IDs com collation `ascii_bin`.** Os IDs do Spotify são base62 e diferenciam
   maiúsculas de minúsculas; com a collation padrão do MySQL, dois IDs que
   diferem só na caixa violariam a PK.
4. **`duration` aceita 0.** O recorte tem 3 ocorrências (2 faixas) com
   duração 0; `UNSIGNED` já impede valores negativos.
5. **VARCHAR(255) nos nomes.** Os maiores valores do recorte são 163 (álbum),
   144 (faixa), 117 (artista) e 47 (playlist).
6. **`collaborative` como BOOLEAN.** A fonte usa `true`/`false`, e o
   modelo lógico define `BOOLEAN`. No MySQL, `BOOLEAN` é `TINYINT(1)`,
   e o `CHECK` restringe os valores a 0 e 1.
7. **`modified_at` como DATE.** A fonte traz um timestamp Unix; no recorte,
   todos caem à meia-noite UTC, então a data em UTC não perde informação. A
   preparação rejeita um timestamp com horário, em vez de truncá-lo.
8. **Nomes das tabelas mantidos do modelo conceitual.** `Contains` não é
   palavra reservada no MySQL 8.0; as consultas da T10 rodam sem aspas.

## Correções feitas na versão gerada pelo brModelo

A implementação usa os nomes físicos documentados na conversão do lógico.
O SQL da raiz e o script 01 criam a mesma estrutura, incluindo a PK tripla
e a restrição UNIQUE. Os ajustes de implementação são:

| Versão inicial | Versão atual | Motivo |
|---|---|---|
| PK de Contains (fk_Track_id, fk_Playlist_id, position) | (track_id, playlist_id, position), com UNIQUE (playlist_id, position) | Preserva a PK lógica e impõe uma faixa por posição |
| `VARCHAR` sem tamanho em todas as tabelas | `VARCHAR(64)` nos IDs e `VARCHAR(255)` nos nomes | Erro de sintaxe no MySQL (1064) |
| `PRIMARY KEY` sem vírgula e parêntese não fechado em Contains | corrigido | Erro de sintaxe (1064) |
| `num_folowers` | `num_followers` | Erro de digitação |
| `Album.nome` | `Album.name` | Padronização com as demais tabelas |
| `fk_Artist_id`, `fk_Album_id`, `fk_Track_id`, `fk_Playlist_id` | `artist_id`, `album_id`, `track_id`, `playlist_id` | Nomes usados nos CSVs preparados e nos scripts |
| tipos sem tamanho e sem collation | tamanhos, `UNSIGNED` e `ascii_bin` nos IDs | Exigência do projeto físico |
| `collaborative VARCHAR` | `BOOLEAN` com `CHECK (0, 1)` | Domínio da fonte é true/false |
| `Contains → Playlist ON DELETE RESTRICT` | `CASCADE` | A ocorrência só existe dentro da playlist |

Os nomes `num_followers` e `Album.name` já estão no modelo conceitual
revisado (T01) e no lógico (T03).

Os modelos revisados reintroduzem na Playlist `collaborative`, `num_edits`
e `modified_at`. Não são campos agregados: descrevem a própria playlist.
Os quatro campos agregados omitidos na Parte 1 (`num_tracks`,
`num_albums`, `num_artists`, `duracao_ms`) continuam fora do modelo,
conforme o guia, porque são deriváveis de Contains e Track.
