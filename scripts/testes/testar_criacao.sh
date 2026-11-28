#!/usr/bin/env bash
# ------------------------------------------------------------
# Testa scripts/01_criar_banco.sql em um MySQL 8.0:
#   1. executa a criação duas vezes (deve ser reexecutável);
#   2. confere as tabelas e as chaves criadas;
#   3. confere que as restrições aceitam e rejeitam o que devem.
#
# APAGA o banco spotify_mpd. Use só em instância de teste.
#
# Por padrão, usa o contêiner descartável bd-grupo9-mysql:
#   docker run -d --name bd-grupo9-mysql \
#     -e MYSQL_ROOT_PASSWORD=<senha> -p 127.0.0.1:3307:3306 mysql:8.0
# Para outra instância, defina MYSQL_CMD, por exemplo:
#   MYSQL_CMD='mysql -h 127.0.0.1 -u root -p' scripts/testes/testar_criacao.sh
# ------------------------------------------------------------
set -uo pipefail

RAIZ="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
CRIACAO="$RAIZ/scripts/01_criar_banco.sql"
CONTEINER="${CONTEINER:-bd-grupo9-mysql}"

mysql_cmd() {
    if [[ -n "${MYSQL_CMD:-}" ]]; then
        $MYSQL_CMD "$@"
    else
        # A senha fica só no ambiente do contêiner.
        docker exec -i "$CONTEINER" sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql -uroot "$@"' mysql "$@"
    fi
}

FALHAS=0
ok()    { echo "PASS  $1"; }
falha() { echo "FAIL  $1"; FALHAS=$((FALHAS + 1)); }

# deve_aceitar / deve_rejeitar <descrição> <sql>
deve_aceitar() {
    if saida=$(mysql_cmd spotify_mpd -e "$2" 2>&1); then ok "$1"
    else falha "$1 — $saida"; fi
}
deve_rejeitar() {
    if saida=$(mysql_cmd spotify_mpd -e "$2" 2>&1); then falha "$1 — foi aceito"
    else ok "$1 (${saida##*ERROR })"; fi
}

for i in 1 2; do
    if saida=$(mysql_cmd < "$CRIACAO" 2>&1); then ok "criação, execução $i"
    else falha "criação, execução $i — $saida"; exit 1; fi
done

tabelas=$(mysql_cmd -N -e "SELECT GROUP_CONCAT(table_name ORDER BY table_name)
    FROM information_schema.tables WHERE table_schema = 'spotify_mpd'")
[[ "$tabelas" == "Album,Artist,Contains,Playlist,Track" ]] \
    && ok "5 tabelas criadas ($tabelas)" || falha "tabelas: $tabelas"

pk=$(mysql_cmd -N -e "SELECT GROUP_CONCAT(column_name ORDER BY ordinal_position)
    FROM information_schema.key_column_usage
    WHERE table_schema = 'spotify_mpd' AND table_name = 'Contains'
      AND constraint_name = 'PRIMARY'")
[[ "$pk" == "track_id,playlist_id,position" ]] && ok "PK de Contains = ($pk)" || falha "PK de Contains: $pk"

uq=$(mysql_cmd -N -e "SELECT GROUP_CONCAT(column_name ORDER BY ordinal_position)
    FROM information_schema.key_column_usage
    WHERE table_schema = 'spotify_mpd' AND table_name = 'Contains'
      AND constraint_name = 'UQ_Contains_Playlist_Position'")
[[ "$uq" == "playlist_id,position" ]] && ok "UNIQUE de Contains = ($uq)" || falha "UNIQUE de Contains: $uq"

fks=$(mysql_cmd -N -e "SELECT COUNT(*) FROM information_schema.referential_constraints
    WHERE constraint_schema = 'spotify_mpd'")
[[ "$fks" == "4" ]] && ok "4 chaves estrangeiras" || falha "chaves estrangeiras: $fks"

BASE="INSERT INTO Artist VALUES ('spotify:artist:A', 'Artista');
      INSERT INTO Album  VALUES ('spotify:album:B', 'Álbum');
      INSERT INTO Track  VALUES ('spotify:track:T', 'Faixa', 0, 'spotify:artist:A', 'spotify:album:B');
      INSERT INTO Track  VALUES ('spotify:track:V', 'Outra faixa', 1, 'spotify:artist:A', 'spotify:album:B');
      INSERT INTO Playlist VALUES (1, 'Playlist', 0, FALSE, 1, '2017-04-29');"
deve_aceitar "dados básicos, com duração 0" "$BASE"

colunas=$(mysql_cmd -N -e "SELECT GROUP_CONCAT(column_name ORDER BY ordinal_position)
    FROM information_schema.columns
    WHERE table_schema = 'spotify_mpd' AND table_name = 'Playlist'")
[[ "$colunas" == "id,name,num_followers,collaborative,num_edits,modified_at" ]] \
    && ok "colunas de Playlist ($colunas)" || falha "colunas de Playlist: $colunas"

deve_aceitar  "mesma faixa em posições diferentes da playlist" \
    "INSERT INTO Contains VALUES (1, 0, 'spotify:track:T'), (1, 1, 'spotify:track:T');"
deve_rejeitar "ocorrência idêntica (mesma faixa, playlist e posição)" \
    "INSERT INTO Contains VALUES (1, 0, 'spotify:track:T');"
deve_rejeitar "outra faixa na mesma posição da playlist" \
    "INSERT INTO Contains VALUES (1, 0, 'spotify:track:V');"
deve_rejeitar "Contains com playlist inexistente" \
    "INSERT INTO Contains VALUES (99, 0, 'spotify:track:T');"
deve_rejeitar "Contains com faixa inexistente" \
    "INSERT INTO Contains VALUES (1, 2, 'spotify:track:X');"
deve_rejeitar "Track com artista inexistente" \
    "INSERT INTO Track VALUES ('spotify:track:U', 'F', 1, 'spotify:artist:X', 'spotify:album:B');"
deve_rejeitar "Track com álbum inexistente" \
    "INSERT INTO Track VALUES ('spotify:track:U', 'F', 1, 'spotify:artist:A', 'spotify:album:X');"
deve_rejeitar "nome nulo" \
    "INSERT INTO Artist VALUES ('spotify:artist:N', NULL);"
deve_rejeitar "duração negativa" \
    "INSERT INTO Track VALUES ('spotify:track:N', 'F', -1, 'spotify:artist:A', 'spotify:album:B');"
deve_rejeitar "collaborative diferente de 0/1" \
    "INSERT INTO Playlist VALUES (2, 'P', 0, 2, 1, '2017-04-29');"
deve_rejeitar "num_edits negativo" \
    "INSERT INTO Playlist VALUES (2, 'P', 0, TRUE, -1, '2017-04-29');"
deve_rejeitar "modified_at inválido" \
    "INSERT INTO Playlist VALUES (2, 'P', 0, TRUE, 1, '2017-02-30');"
deve_rejeitar "modified_at nulo" \
    "INSERT INTO Playlist VALUES (2, 'P', 0, TRUE, 1, NULL);"
deve_aceitar  "IDs que diferem só na caixa são distintos" \
    "INSERT INTO Artist VALUES ('spotify:artist:a', 'Outro artista');"
deve_rejeitar "excluir faixa usada em playlist" \
    "DELETE FROM Track WHERE id = 'spotify:track:T';"
deve_rejeitar "excluir artista com faixa" \
    "DELETE FROM Artist WHERE id = 'spotify:artist:A';"
deve_aceitar  "excluir playlist remove suas ocorrências" \
    "DELETE FROM Playlist WHERE id = 1;"
restantes=$(mysql_cmd -N spotify_mpd -e "SELECT COUNT(*) FROM Contains")
[[ "$restantes" == "0" ]] && ok "Contains vazio após excluir a playlist" \
    || falha "Contains após excluir a playlist: $restantes linhas"

# Deixa o banco vazio para a carga.
mysql_cmd < "$CRIACAO" >/dev/null 2>&1 || falha "recriação final"

echo
if [[ $FALHAS -eq 0 ]]; then echo "RESULTADO: todos os testes passaram"
else echo "RESULTADO: $FALHAS teste(s) falharam"; exit 1; fi
