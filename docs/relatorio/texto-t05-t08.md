# Notas T05–T08 — versão revisada

O texto consolidado está em [latex/main.tex](latex/main.tex).
O banco é criado por scripts/01_criar_banco.sql. A preparação e a carga
continuam nos scripts 02 e 03, sem alteração de sua lógica.

A PK física de Contains é (track_id, playlist_id, position), com UNIQUE
(playlist_id, position). A preparação usa o par único para rejeitar
conflitos de posição; a carga insere playlist_id, position e track_id
por nome de coluna. As cinco tabelas mantêm as contagens e os atributos
do dataset. Os resultados constam nos [registros da execução de 1 de novembro](../evidencias/integridade-resumo.txt).
