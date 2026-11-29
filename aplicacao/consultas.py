"""Consultas da Parte 3 e extensões, parametrizadas para o MySQL."""

C1 = """SELECT a.name AS artista, COUNT(*) AS qtd_faixas
FROM Artist a
JOIN Track t ON t.artist_id = a.id
WHERE a.name LIKE %s ESCAPE '!'
GROUP BY a.id, a.name
ORDER BY qtd_faixas DESC, a.name, a.id"""

C2 = """SELECT p.id, p.name AS playlist, p.num_followers,
       COUNT(*) AS faixas_dos_artistas
FROM Playlist p
JOIN Contains c ON c.playlist_id = p.id
JOIN Track t ON t.id = c.track_id
JOIN Artist a ON a.id = t.artist_id
WHERE a.name IN ({artistas})
GROUP BY p.id, p.name, p.num_followers
ORDER BY faixas_dos_artistas DESC, p.id"""

C3 = """SELECT c.position + 1 AS num, t.name AS faixa,
       a.name AS artista, al.name AS album,
       ROUND(t.duration / 60000, 2) AS duracao_min,
       t.id AS track_id, t.duration AS duracao_ms
FROM Contains c
JOIN Track t ON t.id = c.track_id
JOIN Artist a ON a.id = t.artist_id
JOIN Album al ON al.id = t.album_id
WHERE c.playlist_id = %s
ORDER BY c.position"""

C4 = """SELECT a.name AS artista, COUNT(c.position) AS faixas_na_playlist
FROM Artist a
LEFT JOIN Track t ON t.artist_id = a.id
LEFT JOIN Contains c ON c.track_id = t.id AND c.playlist_id = %s
WHERE a.name IN ({artistas})
GROUP BY a.name
ORDER BY faixas_na_playlist DESC, a.name"""

C5 = """SELECT p.id, p.name AS playlist, p.num_followers
FROM Playlist p
WHERE p.id IN (SELECT c.playlist_id
               FROM Contains c
               JOIN Track t ON t.id = c.track_id
               JOIN Artist a ON a.id = t.artist_id
               WHERE a.name = %s)
ORDER BY p.num_followers DESC, p.id"""

C6 = """SELECT p.id, p.name AS playlist,
       COUNT(DISTINCT c.track_id) AS faixas_em_comum
FROM Playlist p
JOIN Contains c ON c.playlist_id = p.id
WHERE p.id <> %s
  AND c.track_id IN (SELECT track_id
                     FROM Contains
                     WHERE playlist_id = %s)
GROUP BY p.id, p.name
ORDER BY faixas_em_comum DESC, p.id"""

PLAYLIST = """SELECT id, name, num_followers, collaborative, num_edits, modified_at
FROM Playlist
WHERE id = %s"""


def por_artistas(sql, artistas):
    return sql.format(artistas=', '.join(['%s'] * len(artistas)))


def pesquisar(texto):
    """Trata os curingas do LIKE como caracteres literais da busca."""
    texto = texto.replace('!', '!!').replace('%', '!%').replace('_', '!_')
    return f'%{texto}%'


ORDENS_RECOMENDACAO = {
    'ocorrencias': 'faixas_dos_artistas',
    'compatibilidade': 'compatibilidade',
    'seguidores': 'num_followers',
    'duracao': 'duracao_ms',
    'faixas': 'total_faixas',
    'diversidade': 'diversidade',
    'modificacao': 'modified_at',
}

METRICAS = """SELECT c.playlist_id, COUNT(*) AS total_faixas,
       SUM(t.duration) AS duracao_ms, COUNT(DISTINCT t.artist_id) AS diversidade
FROM Contains c
JOIN Track t ON t.id = c.track_id
GROUP BY c.playlist_id"""

# C2 fornece o universo de candidatos e o numerador da compatibilidade.
RECOMENDACOES = """WITH candidatos AS (
{c2}
), metricas AS (
{metricas}
), resultados AS (
    SELECT c.*, m.total_faixas, m.duracao_ms, m.diversidade,
           p.collaborative, p.modified_at,
           CAST(100.000000 * c.faixas_dos_artistas / m.total_faixas
                AS DECIMAL(15, 10)) AS compatibilidade
    FROM candidatos c
    JOIN metricas m ON m.playlist_id = c.id
    JOIN Playlist p ON p.id = c.id
)
SELECT r.*
FROM resultados r"""

# Uma linha por nome solicitado, inclusive para nomes ausentes do banco.
# O conjunto usa a mesma collation de Artist.name na Parte 2.
TODOS_ARTISTAS = """NOT EXISTS (
    SELECT 1 FROM ({nomes}) escolhidos
    WHERE NOT EXISTS (
        SELECT 1 FROM Contains c
        JOIN Track t ON t.id = c.track_id
        JOIN Artist a ON a.id = t.artist_id
        WHERE c.playlist_id = r.id AND a.name = escolhidos.nome
    )
)"""

DESCOBERTA = """WITH compartilhadas AS (
    SELECT DISTINCT c.playlist_id
    FROM Contains c
    JOIN Track t ON t.id = c.track_id
    JOIN Artist a ON a.id = t.artist_id
    WHERE a.name IN ({artistas})
)
SELECT MIN(a.name COLLATE utf8mb4_bin) AS artista,
       COUNT(DISTINCT s.playlist_id) AS playlists_compartilhadas
FROM compartilhadas s
JOIN Contains c ON c.playlist_id = s.playlist_id
JOIN Track t ON t.id = c.track_id
JOIN Artist a ON a.id = t.artist_id
WHERE a.name NOT IN ({artistas})
GROUP BY a.name
ORDER BY playlists_compartilhadas DESC, artista
LIMIT %s"""

CATEGORIAS = {
    'populares': ('num_followers', 'DESC', ''),
    'longas': ('duracao_ms', 'DESC', ''),
    'diversificadas': ('diversidade', 'DESC', ''),
    'editadas': ('num_edits', 'DESC', ''),
    'recentes': ('modified_at', 'DESC', ''),
    'colaborativas': ('num_followers', 'DESC', 'WHERE collaborative = TRUE'),
    'menos-conhecidas': ('num_followers', 'ASC', ''),
}

CARTAO = 'p.id, p.name AS playlist, p.num_followers'
FAVORITOS = f"""SELECT {CARTAO}
FROM Playlist p
WHERE p.id IN ({{ids}})
ORDER BY p.id"""


def explorar(categorias):
    agrega = any(CATEGORIAS[chave][0] in ('duracao_ms', 'diversidade') for chave in categorias)
    metricas = f'metricas AS (\n{METRICAS}\n), ' if agrega else ''
    colunas = ', COALESCE(m.duracao_ms, 0) AS duracao_ms, COALESCE(m.diversidade, 0) AS diversidade' if agrega else ''
    juncao = '\n    LEFT JOIN metricas m ON m.playlist_id = p.id' if agrega else ''
    rankings = []
    for chave in categorias:
        coluna, direcao, filtro = CATEGORIAS[chave]
        rankings.append(f"""SELECT dados.*, %s AS categoria,
           ROW_NUMBER() OVER (ORDER BY {coluna} {direcao}, id ASC) AS posicao,
           COUNT(*) OVER () AS total
    FROM dados {filtro}""")
    uniao = '\n    UNION ALL\n    '.join(rankings)
    return f"""WITH {metricas}dados AS (
    SELECT {CARTAO}, p.num_edits, p.modified_at, p.collaborative{colunas}
    FROM Playlist p{juncao}
), rankings AS (
    {uniao}
)
SELECT * FROM rankings
WHERE posicao > %s AND posicao <= %s
ORDER BY categoria, posicao"""
