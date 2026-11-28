# Revisão dos modelos — Parte 2

Em 1 de novembro de 2026, o grupo indicou como referência inicial o PNG do modelo
lógico com os três campos de Contains marcados como PK. A versão anterior
da entrega usava PK (playlist_id, position) no BRModelo, SQL, relatório e
testes. Esta revisão substitui essa definição pela chave tripla e mantém
a unicidade de cada posição da playlist por uma restrição separada.

| Elemento | Definição atual |
|---|---|
| Modelo conceitual | Preservado; position identifica a ocorrência em Contains |
| PNG lógico | Exportação atualizada, com BOOLEAN em Playlist.collaborative e o ícone de unicidade em Contains |
| BRModelo lógico | 18 campos, nomes fk_* e collaborative BOOLEAN |
| PK lógica de Contains | (fk_Track_id, fk_Playlist_id, position) |
| UNIQUE lógica de Contains | (fk_Playlist_id, position), definida no arquivo editável |
| PK física de Contains | (track_id, playlist_id, position) |
| UNIQUE física de Contains | (playlist_id, position), restrição UQ_Contains_Playlist_Position |
| Tipos físicos e FKs | Mantidos; conversão de nomes e de collaborative documentada |
| Dataset, preparação e população | Preservados |
| Criação e validação | Atualizadas para conferir PK tripla e UNIQUE separadamente |
| Testes | Repetição da faixa aceita; ocorrência idêntica e outra faixa na mesma posição rejeitadas |

A PK de duas colunas também permitia repetir uma faixa em posições
diferentes. A mudança atende à representação escolhida pelo grupo; a
restrição UNIQUE conserva a regra de uma faixa por posição. A inclusão
de track_id na PK é redundante em relação ao par único.

O BRModelo foi ajustado nos próprios objetos serializados com as classes
do brModelo 3 e relido para conferir campos, flags de PK/FK e listas de
colunas das restrições. A atualização posterior mudou
`Playlist.collaborative` de `VARCHAR` para `BOOLEAN` no modelo lógico.
As cópias do BRModelo e do PNG na raiz e no projeto LaTeX foram
sincronizadas com essa atualização.

O SQL físico mantém VARCHAR(64) nos IDs, VARCHAR(255) nos nomes,
inteiros UNSIGNED, ASCII com ascii_bin nos IDs, InnoDB, utf8mb4 e o
CHECK de collaborative em 0/1. A conversão dos quatro nomes fk_* para os nomes físicos e o
`CHECK` aplicado a `collaborative` estão descritos no relatório.

Os [registros de 29 de outubro](evidencias/historico/) correspondem à
versão anterior da chave de Contains. As [evidências de 1 de novembro](evidencias/integridade-resumo.txt)
registram os testes da chave tripla e ainda citam a versão do modelo
lógico com `VARCHAR`. O PDF e a fonte LaTeX incorporam a atualização
para `BOOLEAN`.
