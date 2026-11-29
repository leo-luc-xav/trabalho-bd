# Sintonia — melhorias implementadas

A aplicação lê o recorte local com Python, PyMySQL e MySQL 8.0. A
interface continua em HTML, CSS e JavaScript nativos. O esquema da
Parte 2 e as definições das consultas C1–C6 foram preservados.

## Funcionalidades e roteiro de apresentação

| Funcionalidade | Finalidade e dados usados | Como demonstrar |
|---|---|---|
| **01 · Compatibilidade** | Mede a proporção da playlist dedicada às preferências. C2 conta ocorrências compatíveis por `Artist.name`; o total vem de `Contains`. No detalhe, C4 fornece o numerador e C3, o denominador. Uma playlist vazia recebe 0% quando há seleção. | Use o exemplo da busca, compare as duas barras de um cartão em Resultados e abra a playlist para conferir o mesmo percentual no detalhe. A barra violeta compara a contagem com o maior resultado filtrado. A barra verde usa escala fixa de 0 a 100%. |
| **02 · Filtros avançados** | Restringe o conjunto completo de candidatos pela soma de `Track.duration`, total de posições de `Contains`, `Playlist.num_followers`, compatibilidade, `Playlist.collaborative` e presença dos nomes de `Artist`. Os intervalos são inclusivos. | Em Resultados, combine faixas mínimas, duração máxima e **Todos os selecionados**. Veja a contagem e os parâmetros em **Ver SQL**. Aplique um mínimo de faixas muito alto para ver o estado vazio e use **Limpar filtros**. |
| **03 · Ordenação** | Permite comparar candidatos por ocorrências, compatibilidade, seguidores, duração, faixas, artistas distintos (`Track.artist_id`) e `Playlist.modified_at`. O desempate usa `Playlist.id` crescente. | Escolha duração e ordem crescente, aplique um filtro e clique em **Mostrar mais**. Inverta a direção e confira o novo `ORDER BY`. O padrão preserva a ordem de C2. |
| **04 · Descoberta** | Sugere nomes com maior coocorrência usando `Artist.id/name`, `Track.id/artist_id` e `Contains.playlist_id/track_id`. As chaves estrangeiras de `Contains` vinculam as ocorrências às playlists. | Adicione Drake e veja **Descobrir artistas**. Abra uma sugestão pelo nome para ver C5. Clique em **Adicionar** e observe o nome entrar na seleção e sair das sugestões. |
| **06 · Explorar** | Classifica playlists por `num_followers`, duração, diversidade, `num_edits`, `modified_at` e `collaborative`. Usa `Playlist.id/name`, `Contains` e `Track` para calcular e exibir as métricas. | Abra **Explorar** pelo menu, confira as sete categorias e a justificativa no cartão. Carregue outro lote de uma categoria, abra uma playlist e use o link de retorno. |
| **14 · Favoritos** | Guarda apenas `Playlist.id` no `localStorage`. O servidor recupera `id/name/num_followers`. O estado do coração se sincroniza ao navegar ou alterar os favoritos em outra aba da mesma origem. | Marque um cartão em Resultados e outro em Explorar, abra Favoritos e recarregue. Abra um favorito, confira o coração no detalhe e remova outro na lista. |
| **19 · Exportação CSV** | Exporta posição de `Contains`, nome e duração de `Track`, nome de `Artist` e de `Album`, preservando as ocorrências de C3. | Abra o detalhe de uma playlist com repetição indicada na tabela. Clique em **Exportar CSV** e confira a posição e as linhas repetidas no aplicativo de planilha. |

## Consultas e decisões técnicas

As definições estão em [consultas.py](consultas.py). A interface apresenta
a instrução efetivamente executada e seus parâmetros em **Ver SQL**.

- **`RECOMENDACOES` e `METRICAS`.** A C2 fornece candidatos e numerador.
  Uma agregação independente agrupa `Contains JOIN Track` por playlist.
  `COUNT(*)` conta posições, `SUM(duration)` soma a duração por
  ocorrência e `COUNT(DISTINCT artist_id)` mede diversidade.
  As duas relações têm uma linha por playlist antes da junção. O
  filtro externo usa `WHERE` sobre as métricas agregadas e sobre os
  metadados. Duração entra em minutos e é convertida para milissegundos
  antes da comparação. A consulta calcula a razão com precisão de dez
  casas decimais. A interface mostra até duas. O backend valida limites,
  intervalos e enumerações. A coluna e a direção de ordenação vêm de
  listas permitidas.
- **`TODOS_ARTISTAS`.** A condição usa dois `NOT EXISTS`. Uma playlist
  só entra se nenhum dos nomes fornecidos estiver ausente. As comparações
  usam a collation de `Artist.name` do esquema. Um nome selecionado que
  não existe no recorte exclui todas as playlists no modo **Todos**.
  Vários IDs de artista com o mesmo nome podem satisfazer uma seleção.
- **`DESCOBERTA`.** A CTE seleciona as playlists distintas que contêm
  um nome escolhido. A consulta externa agrupa os demais nomes pela
  collation de `Artist.name` e usa `COUNT(DISTINCT playlist_id)`.
  A grafia exibida é escolhida deterministicamente por ordenação binária.
  Os empates são ordenados pelo nome e a consulta traz até 12 sugestões.
- **`explorar()` e `METRICAS`.** A primeira requisição usa uma CTE de
  métricas compartilhada entre os rankings e une as sete categorias com
  `UNION ALL`. `ROW_NUMBER` ordena por métrica e ID, e `COUNT(*) OVER ()`
  dá o total da categoria. As requisições seguintes classificam apenas a
  categoria solicitada. As categorias de metadados dispensam a
  agregação de faixas quando solicitadas individualmente.
- **`FAVORITOS`.** Um `IN` parametrizado pesquisa o conjunto de IDs
  salvo no navegador. O JavaScript mantém a ordem em que foram salvos.
  IDs válidos sem registro aparecem como indisponíveis e podem ser
  removidos. JSON inválido e entradas que excedem o domínio de ID são
  descartados na leitura. A interface informa se o navegador bloquear
  a gravação.
- **Detalhe e CSV.** A razão reutiliza a soma por nome de C4 e a lista
  completa de C3. Os metadados já consultados passam a ter **Ver SQL**.
  A exportação usa BOM UTF-8, terminações CRLF, delimitador ponto e
  vírgula e vírgula decimal. Os campos textuais são delimitados por
  aspas, as aspas internas são duplicadas e campos propensos a
  interpretação como fórmulas recebem um apóstrofo inicial. A exportação
  reaproveita a resposta existente do detalhe.

## Endpoints

| Endpoint | Parâmetros e resultado |
|---|---|
| `GET /api/recomendacoes` | `artista` repetível e obrigatório. Opcionais `duracao_min/max` em minutos, `faixas_min/max`, `seguidores_min/max`, `compatibilidade_min` entre 0 e 100, `tipo` (`todas`, `colaborativas`, `nao-colaborativas`), `presenca` (`algum`, `todos`), `ordem` (`ocorrencias`, `compatibilidade`, `seguidores`, `duracao`, `faixas`, `diversidade`, `modificacao`) e `direcao` (`asc`, `desc`). |
| `GET /api/playlists/<id>` | Aceita `artista` repetível. Acrescenta `metadados` para a inspeção de SQL e `compatibilidade`, preenchida quando há seleção. A exportação usa este mesmo resultado. |
| `GET /api/descoberta` | Recebe `artista` repetível e retorna nomes e número de playlists compartilhadas. |
| `GET /api/explorar` | Sem parâmetros, retorna as primeiras três playlists por categoria. Com `categoria` e `inicio`, retorna até nove posições após o deslocamento. Chaves válidas: `populares`, `longas`, `diversificadas`, `editadas`, `recentes`, `colaborativas`, `menos-conhecidas`. |
| `GET /api/favoritos` | Recebe até 1.000 parâmetros `id` por chamada e devolve os registros encontrados. |

## Arquivos

- [consultas.py](consultas.py) e [servidor.py](servidor.py) contêm as
  consultas, validações, rotas e o cálculo do detalhe.
- [sintonia.html](sintonia.html), [sintonia.css](sintonia.css) e
  [sintonia.js](sintonia.js) contêm as telas, componentes e exportação.
- [testar_sintonia.py](../scripts/testes/testar_sintonia.py) reúne os novos
  testes de integração.
- Os dois READMEs, [ESTADO-ATUAL.md](ESTADO-ATUAL.md) e este registro
  documentam a aplicação e a demonstração.

## Limitações conhecidas

Seguidores, edições e datas são históricos. A descoberta mede frequência
de coocorrência no recorte e depende da composição dessas 1.000 playlists.
A seleção e os filtros permanecem em memória durante a navegação e
reiniciam ao recarregar. Os favoritos persistem por navegador, perfil
e origem, incluindo a porta HTTP. Na importação do CSV, o separador e
o formato decimal podem precisar de ajuste conforme a configuração
regional da planilha.

## Testes

Use o [guia de execução](README.md) para carregar o recorte e iniciar a
aplicação. Execute `python scripts/testes/testar_sintonia.py -v` com as
mesmas variáveis de conexão. Os casos sintéticos dos testes são
inseridos somente na transação de teste, com reversão ao terminar.

| Validação executada | Resultado |
|---|---|
| Scripts existentes de criação, preparação, carga e validação | Aprovados em uma instância descartável do MySQL 8.0 com o recorte completo. As 37 verificações de integridade reportaram `OK` e a comparação com o CSV ficou sem divergências. |
| Oito testes novos de integração | Aprovados. Cobrem C1–C6, equivalência com C2, 100% de compatibilidade, playlist vazia, homônimos, faixas repetidas, filtros individuais e combinados, ausência de resultados, parâmetros inválidos, sete critérios em ambas as direções, descoberta sem multiplicação de playlists, os rankings de Explorar comparados com SQL independente e a consulta de favoritos. |
| Roteiro automatizado em Firefox headless | Aprovado em 320, 768 e 1280 px. Conferiu navegação, seleção preservada, agrupamento de resultados em lotes, estado vazio, compatibilidade no cartão e no detalhe, inclusão e remoção de favoritos, persistência após recarga, JSON inválido, playlist indisponível e geração do CSV com acentos, aspas, quebras de linha, fórmulas e repetições. |
| LibreOffice Calc headless | Importou um CSV da aplicação com UTF-8, separador ponto e vírgula e localidade pt-BR. O cabeçalho, as cinco colunas e as 18 ocorrências foram comparados com o conteúdo exportado. |

O Microsoft Excel não foi executado neste ambiente.
