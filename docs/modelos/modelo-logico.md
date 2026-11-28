# Modelo lógico — Parte 2 (T03)

Diagrama: [BRModelo](../../modelo-logico.brM3) e [PNG](../../modelo-logico.png).
Origem: [modelo conceitual](../../modelo-conceitual.brM3).
Implementação: [modelo físico](modelo-fisico.md).

O PNG exportado do modelo lógico revisado exibe os 18 campos,
`Playlist.collaborative` como `BOOLEAN` e o ícone de unicidade em Contains.
O arquivo editável define as colunas da restrição composta.

## Relações e chaves

| Tabela | Atributos | Chave primária |
|---|---|---|
| Artist | id, name | id |
| Album | id, name | id |
| Playlist | id, name, num_followers, collaborative, num_edits, modified_at | id |
| Track | id, name, duration, fk_Artist_id, fk_Album_id | id |
| Contains | fk_Track_id, fk_Playlist_id, position | (fk_Track_id, fk_Playlist_id, position) |

| Chave estrangeira | Referência |
|---|---|
| Track.fk_Artist_id | Artist(id) |
| Track.fk_Album_id | Album(id) |
| Contains.fk_Track_id | Track(id) |
| Contains.fk_Playlist_id | Playlist(id) |

A conversão das quatro entidades produz quatro tabelas com PK `id`.
Os relacionamentos 1:N Record e BelongsTo produzem as duas FKs em Track.
O relacionamento N:N Contains produz uma tabela associativa com as duas
FKs e o atributo identificador `position`.

## Identificação de Contains

A PK é **(fk_Track_id, fk_Playlist_id, position)**. Os três campos estão
marcados como chave primária no arquivo BRModelo.

A restrição **UNIQUE (fk_Playlist_id, position)** impede duas faixas
diferentes na mesma posição da mesma playlist. Ela permite repetir uma
faixa em posições diferentes. O par já identifica uma ocorrência; manter
`fk_Track_id` na PK é redundante em relação a esse par, mas preserva a
chave tripla solicitada pelo grupo.

## Conversão para o modelo físico

| Modelo lógico | Implementação |
|---|---|
| Track.fk_Artist_id | Track.artist_id |
| Track.fk_Album_id | Track.album_id |
| Contains.fk_Track_id | Contains.track_id |
| Contains.fk_Playlist_id | Contains.playlist_id |
| Playlist.collaborative (BOOLEAN) | BOOLEAN com CHECK em 0/1. A preparação converte true/false em 1/0 |
| PK de Contains | (track_id, playlist_id, position) |
| UNIQUE de Contains | (playlist_id, position) |

Os nomes físicos são usados nos CSVs preparados e nos scripts de carga. As quatro
FKs usam ON UPDATE CASCADE. A referência Contains → Playlist usa
ON DELETE CASCADE; as demais usam ON DELETE RESTRICT. Essas ações estão
registradas no BRModelo e no SQL. Os tipos físicos completos, tamanhos,
charset e collation estão em [modelo-fisico.txt](../../modelo-fisico.txt).
