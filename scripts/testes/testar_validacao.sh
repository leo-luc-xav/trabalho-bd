#!/usr/bin/env bash
# ------------------------------------------------------------
# Testa a validação do banco populado (T09):
#   1. scripts/04_validar_banco.sql: todas as verificações OK;
#   2. o SQL acusa FALHA quando os dados estão errados (alterações
#      feitas numa transação desfeita ao final);
#   3. scripts/05_comparar_com_dataset.py: banco idêntico ao dataset;
#   4. a comparação acusa divergência num dataset alterado (cópia
#      temporária; o original não é tocado).
#
# Exige o banco populado (rode antes scripts/testes/testar_carga.py).
# As alterações nos dados sofrem ROLLBACK. O teste de UNIQUE remove
# e recria a restrição, sem alterar os registros.
#
# Por padrão, usa o contêiner descartável bd-grupo9-mysql
# (ver scripts/testes/testar_criacao.sh).
# ------------------------------------------------------------
set -uo pipefail

RAIZ="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
VALIDACAO="$RAIZ/scripts/04_validar_banco.sql"
COMPARACAO="$RAIZ/scripts/05_comparar_com_dataset.py"
DATASET="$RAIZ/data/dataset.csv"
PYTHON="${PYTHON:-$RAIZ/.venv/bin/python}"
CONTEINER="${CONTEINER:-bd-grupo9-mysql}"

mysql_cmd() {
    if [[ -n "${MYSQL_CMD:-}" ]]; then
        $MYSQL_CMD "$@"
    else
        # A senha fica só no ambiente do contêiner.
        docker exec -i "$CONTEINER" sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql -uroot "$@"' mysql "$@"
    fi
}

# Conexão do script Python: mesma instância do contêiner, salvo
# configuração explícita.
if [[ -z "${MYSQL_PASSWORD:-}" && -z "${MYSQL_CMD:-}" ]]; then
    MYSQL_PASSWORD="$(docker exec "$CONTEINER" printenv MYSQL_ROOT_PASSWORD)"
    export MYSQL_PASSWORD MYSQL_PORT="${MYSQL_PORT:-3307}"
fi

FALHAS=0
ok()    { echo "PASS  $1"; }
falha() { echo "FAIL  $1"; FALHAS=$((FALHAS + 1)); }

# --- 1. validação sobre o banco correto -----------------------

if saida=$(mysql_cmd -N -B < "$VALIDACAO" 2>&1); then
    total=$(grep -c . <<< "$saida")
    oks=$(grep -c $'\tOK$' <<< "$saida")
    if [[ "$oks" -eq 37 && "$total" -eq 37 ]]; then
        ok "04_validar_banco.sql: $oks de $total verificações OK"
    else
        falha "04_validar_banco.sql: $oks OK de $total"
        grep -v $'\tOK$' <<< "$saida"
    fi
else
    falha "04_validar_banco.sql não executou — $saida"
fi

# --- 2. a validação detecta dados errados ---------------------

# deve_acusar <descrição> <sql que estraga os dados> <verificações esperadas>
deve_acusar() {
    local saida acusadas
    saida=$( { echo "START TRANSACTION; SET FOREIGN_KEY_CHECKS = 0; $2;"
               cat "$VALIDACAO"
               echo "ROLLBACK; SET FOREIGN_KEY_CHECKS = 1;"; } \
             | mysql_cmd -N -B 2>&1 )
    acusadas=$(grep $'\tFALHA$' <<< "$saida" | cut -f1 | cut -d' ' -f1 | sort | paste -sd,)
    if [[ "$acusadas" == "$3" ]]; then ok "$1 → FALHA em $acusadas"
    else falha "$1 → esperado FALHA em $3, obtido '${acusadas}'"; fi
}

deve_acusar "ocorrência apagada" \
    "DELETE FROM spotify_mpd.Contains WHERE playlist_id = 0 AND position = 5" \
    "1.5,6.1"
deve_acusar "faixa com artista inexistente" \
    "INSERT INTO spotify_mpd.Track VALUES ('spotify:track:X', 'x', 1, 'spotify:artist:X', 'spotify:album:X')" \
    "1.4,4.1,4.2,5.2"
deve_acusar "playlist sem faixas" \
    "INSERT INTO spotify_mpd.Playlist VALUES (99999, 'x', 0, 0, 0, '2017-01-01')" \
    "1.3,5.1,7.3"

# ALTER TABLE faz COMMIT implícito: restaura a restrição imediatamente.
mysql_cmd -e "ALTER TABLE spotify_mpd.Contains ADD INDEX IX_Contains_Playlist_Teste (playlist_id)"
mysql_cmd -e "ALTER TABLE spotify_mpd.Contains DROP INDEX UQ_Contains_Playlist_Position"
saida=$(mysql_cmd -N -B < "$VALIDACAO" 2>&1)
acusadas=$(grep $'\tFALHA$' <<< "$saida" | cut -f1 | cut -d' ' -f1 | sort | paste -sd,)
mysql_cmd -e "ALTER TABLE spotify_mpd.Contains ADD CONSTRAINT UQ_Contains_Playlist_Position UNIQUE (playlist_id, position)"
mysql_cmd -e "ALTER TABLE spotify_mpd.Contains DROP INDEX IX_Contains_Playlist_Teste"
[[ "$acusadas" == "2.4" ]] && ok "UNIQUE ausente → FALHA em 2.4; restrição restaurada" \
    || falha "UNIQUE ausente → esperado FALHA em 2.4, obtido '$acusadas'"

contagem=$(mysql_cmd -N -e "SELECT (SELECT COUNT(*) FROM spotify_mpd.Contains), (SELECT COUNT(*) FROM spotify_mpd.Track)")
[[ "$contagem" == $'67503\t34443' ]] && ok "banco intacto após os ROLLBACKs" \
    || falha "banco alterado após os testes: $contagem"

# --- 3. comparação com o dataset ------------------------------

if saida=$("$PYTHON" "$COMPARACAO" 2>&1); then
    ok "05_comparar_com_dataset.py: $(tail -1 <<< "$saida")"
else
    falha "05_comparar_com_dataset.py — $saida"
fi

# --- 4. a comparação detecta divergência ----------------------

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# deve_divergir <descrição> <comando sed sobre o dataset> <verificação esperada>
deve_divergir() {
    local saida
    sed "$2" "$DATASET" > "$TMP/dataset.csv"
    if saida=$("$PYTHON" "$COMPARACAO" "$TMP/dataset.csv" 2>&1); then
        falha "$1 — comparação não acusou"
    elif grep -q "^FALHA $3" <<< "$saida"; then
        ok "$1 → FALHA em $3"
    else
        falha "$1 — saída inesperada: $saida"
    fi
}

deve_divergir "linha removida do dataset" '2d' "Contains"
deve_divergir "nome de artista alterado no dataset" 's/,Missy Elliott,/,Missy Eliot,/' "Artist"

echo
if [[ $FALHAS -eq 0 ]]; then echo "Todos os testes passaram."
else echo "$FALHAS teste(s) falharam."; exit 1; fi
