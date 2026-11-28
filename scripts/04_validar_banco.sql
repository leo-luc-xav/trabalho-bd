-- ------------------------------------------------------------
-- Banco de Dados I / Grupo 9 — Parte 2
-- Validação de integridade e consistência do banco populado (T09).
--
-- SGBD: MySQL 8.0
-- Somente leitura: não altera o banco.
--
-- Uso: mysql -u <usuario> -p -t < scripts/04_validar_banco.sql
--
-- Cada linha traz o valor esperado, o obtido e OK/FALHA. Os valores
-- esperados vêm do levantamento de data/dataset.csv (67.503 linhas,
-- uma por ocorrência de faixa em playlist); a comparação registro a
-- registro com o dataset fica em scripts/05_comparar_com_dataset.py.
-- ------------------------------------------------------------

SET NAMES utf8mb4;
USE spotify_mpd;

-- 1. Quantidade de registros por tabela -----------------------

SELECT verificacao, esperado, obtido,
       IF(esperado = obtido, 'OK', 'FALHA') AS status
FROM (
    SELECT '1.1 Artist: registros'   AS verificacao,  9754 AS esperado, (SELECT COUNT(*) FROM Artist)   AS obtido
    UNION ALL
    SELECT '1.2 Album: registros',                   19261, (SELECT COUNT(*) FROM Album)
    UNION ALL
    SELECT '1.3 Playlist: registros',                 1000, (SELECT COUNT(*) FROM Playlist)
    UNION ALL
    SELECT '1.4 Track: registros',                   34443, (SELECT COUNT(*) FROM Track)
    UNION ALL
    SELECT '1.5 Contains: registros',                67503, (SELECT COUNT(*) FROM Contains)
) AS v;

-- 2. Chaves primárias e estrangeiras declaradas ----------------
-- Confere o esquema, não só os dados: uma chave ausente passaria
-- despercebida pelas consultas sobre os registros.

SELECT verificacao, esperado, obtido,
       IF(esperado = obtido, 'OK', 'FALHA') AS status
FROM (
    SELECT CONCAT('2.1 PK de ', tc.table_name) AS verificacao,
           CASE tc.table_name WHEN 'Contains' THEN 'track_id,playlist_id,position' ELSE 'id' END AS esperado,
           GROUP_CONCAT(k.column_name ORDER BY k.ordinal_position) AS obtido
    FROM information_schema.table_constraints tc
    JOIN information_schema.key_column_usage k
      ON k.constraint_schema = tc.constraint_schema
     AND k.table_name = tc.table_name
     AND k.constraint_name = tc.constraint_name
    WHERE tc.constraint_schema = 'spotify_mpd' AND tc.constraint_type = 'PRIMARY KEY'
    GROUP BY tc.table_name
    UNION ALL
    SELECT CONCAT('2.2 FK ', r.constraint_name),
           CASE r.constraint_name
               WHEN 'FK_Contains_Playlist' THEN 'Contains.playlist_id -> Playlist.id DELETE CASCADE UPDATE CASCADE'
               WHEN 'FK_Contains_Track'    THEN 'Contains.track_id -> Track.id DELETE RESTRICT UPDATE CASCADE'
               WHEN 'FK_Track_Artist'      THEN 'Track.artist_id -> Artist.id DELETE RESTRICT UPDATE CASCADE'
               WHEN 'FK_Track_Album'       THEN 'Track.album_id -> Album.id DELETE RESTRICT UPDATE CASCADE'
           END,
           CONCAT(k.table_name, '.', k.column_name, ' -> ',
                  k.referenced_table_name, '.', k.referenced_column_name,
                  ' DELETE ', r.delete_rule, ' UPDATE ', r.update_rule)
    FROM information_schema.referential_constraints r
    JOIN information_schema.key_column_usage k
      ON k.constraint_schema = r.constraint_schema
     AND k.constraint_name = r.constraint_name
    WHERE r.constraint_schema = 'spotify_mpd'
    UNION ALL
    SELECT '2.3 Total de FKs declaradas', '4',
           CAST(COUNT(*) AS CHAR)
    FROM information_schema.referential_constraints
    WHERE constraint_schema = 'spotify_mpd'
    UNION ALL
    SELECT '2.4 UNIQUE de Contains', 'playlist_id,position',
           (SELECT GROUP_CONCAT(k.column_name ORDER BY k.ordinal_position)
            FROM information_schema.key_column_usage k
            JOIN information_schema.table_constraints tc
              ON tc.constraint_schema = k.constraint_schema
             AND tc.table_name = k.table_name
             AND tc.constraint_name = k.constraint_name
            WHERE k.constraint_schema = 'spotify_mpd'
              AND k.table_name = 'Contains'
              AND k.constraint_name = 'UQ_Contains_Playlist_Position'
              AND tc.constraint_type = 'UNIQUE')
) AS v
ORDER BY verificacao;

-- 3. Unicidade das chaves primárias ----------------------------

SELECT verificacao, esperado, obtido,
       IF(esperado = obtido, 'OK', 'FALHA') AS status
FROM (
    SELECT '3.1 Artist: ids repetidos' AS verificacao, 0 AS esperado,
           COUNT(*) - COUNT(DISTINCT id) AS obtido FROM Artist
    UNION ALL
    SELECT '3.2 Album: ids repetidos', 0, COUNT(*) - COUNT(DISTINCT id) FROM Album
    UNION ALL
    SELECT '3.3 Playlist: ids repetidos', 0, COUNT(*) - COUNT(DISTINCT id) FROM Playlist
    UNION ALL
    SELECT '3.4 Track: ids repetidos', 0, COUNT(*) - COUNT(DISTINCT id) FROM Track
    UNION ALL
    SELECT '3.5 Contains: (playlist, posição) repetidos', 0,
           COUNT(*) - COUNT(DISTINCT playlist_id, position) FROM Contains
) AS v;

-- 4. Integridade referencial: registros órfãos -----------------

SELECT verificacao, esperado, obtido,
       IF(esperado = obtido, 'OK', 'FALHA') AS status
FROM (
    SELECT '4.1 Track sem Artist' AS verificacao, 0 AS esperado,
           (SELECT COUNT(*) FROM Track t LEFT JOIN Artist a ON a.id = t.artist_id
            WHERE a.id IS NULL) AS obtido
    UNION ALL
    SELECT '4.2 Track sem Album', 0,
           (SELECT COUNT(*) FROM Track t LEFT JOIN Album a ON a.id = t.album_id
            WHERE a.id IS NULL)
    UNION ALL
    SELECT '4.3 Contains sem Playlist', 0,
           (SELECT COUNT(*) FROM Contains c LEFT JOIN Playlist p ON p.id = c.playlist_id
            WHERE p.id IS NULL)
    UNION ALL
    SELECT '4.4 Contains sem Track', 0,
           (SELECT COUNT(*) FROM Contains c LEFT JOIN Track t ON t.id = c.track_id
            WHERE t.id IS NULL)
) AS v;

-- 5. Cardinalidades mínimas do modelo conceitual ---------------
-- Todos os relacionamentos são (1,n) do lado de quem "tem" faixas:
-- playlist sem faixa, faixa fora de playlist, artista ou álbum sem
-- faixa indicariam registro que não veio do recorte.

SELECT verificacao, esperado, obtido,
       IF(esperado = obtido, 'OK', 'FALHA') AS status
FROM (
    SELECT '5.1 Playlist sem nenhuma faixa' AS verificacao, 0 AS esperado,
           (SELECT COUNT(*) FROM Playlist p
            WHERE NOT EXISTS (SELECT 1 FROM Contains c WHERE c.playlist_id = p.id)) AS obtido
    UNION ALL
    SELECT '5.2 Track fora de qualquer playlist', 0,
           (SELECT COUNT(*) FROM Track t
            WHERE NOT EXISTS (SELECT 1 FROM Contains c WHERE c.track_id = t.id))
    UNION ALL
    SELECT '5.3 Artist sem nenhuma faixa', 0,
           (SELECT COUNT(*) FROM Artist a
            WHERE NOT EXISTS (SELECT 1 FROM Track t WHERE t.artist_id = a.id))
    UNION ALL
    SELECT '5.4 Album sem nenhuma faixa', 0,
           (SELECT COUNT(*) FROM Album a
            WHERE NOT EXISTS (SELECT 1 FROM Track t WHERE t.album_id = a.id))
) AS v;

-- 6. Ocorrências em Contains -----------------------------------
-- As posições de cada playlist vão de 0 a n-1 sem lacunas; uma
-- lacuna indicaria ocorrência perdida na carga.

SELECT verificacao, esperado, obtido,
       IF(esperado = obtido, 'OK', 'FALHA') AS status
FROM (
    SELECT '6.1 Playlists com posições fora de 0..n-1' AS verificacao, 0 AS esperado,
           (SELECT COUNT(*) FROM (
                SELECT playlist_id FROM Contains
                GROUP BY playlist_id
                HAVING MIN(position) <> 0 OR MAX(position) <> COUNT(*) - 1
            ) AS x) AS obtido
    UNION ALL
    SELECT '6.2 Faixas repetidas na mesma playlist', 751,
           (SELECT COUNT(*) FROM (
                SELECT 1 FROM Contains GROUP BY playlist_id, track_id HAVING COUNT(*) > 1
            ) AS x)
    UNION ALL
    SELECT '6.3 Ocorrências além da primeira nessas repetições', 782,
           (SELECT COALESCE(SUM(n - 1), 0) FROM (
                SELECT COUNT(*) AS n FROM Contains GROUP BY playlist_id, track_id HAVING COUNT(*) > 1
            ) AS x)
) AS v;

-- 7. Domínio dos valores ---------------------------------------

SELECT verificacao, esperado, obtido,
       IF(esperado = obtido, 'OK', 'FALHA') AS status
FROM (
    SELECT '7.1 Nomes vazios (todas as tabelas)' AS verificacao, 0 AS esperado,
           (SELECT COUNT(*) FROM Artist   WHERE name = '')
         + (SELECT COUNT(*) FROM Album    WHERE name = '')
         + (SELECT COUNT(*) FROM Playlist WHERE name = '')
         + (SELECT COUNT(*) FROM Track    WHERE name = '') AS obtido
    UNION ALL
    SELECT '7.2 Playlists colaborativas', 26,
           (SELECT COUNT(*) FROM Playlist WHERE collaborative = 1)
    UNION ALL
    SELECT '7.3 Playlists não colaborativas', 974,
           (SELECT COUNT(*) FROM Playlist WHERE collaborative = 0)
    UNION ALL
    SELECT '7.4 Faixas com duração 0', 2,
           (SELECT COUNT(*) FROM Track WHERE duration = 0)
    UNION ALL
    SELECT '7.5 IDs fora do formato spotify:<tipo>:<base62>', 0,
           (SELECT COUNT(*) FROM Artist WHERE id NOT REGEXP '^spotify:artist:[0-9A-Za-z]+$')
         + (SELECT COUNT(*) FROM Album  WHERE id NOT REGEXP '^spotify:album:[0-9A-Za-z]+$')
         + (SELECT COUNT(*) FROM Track  WHERE id NOT REGEXP '^spotify:track:[0-9A-Za-z]+$')
) AS v;
