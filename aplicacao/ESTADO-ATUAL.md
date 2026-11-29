# Sintonia — estado atual

O Sintonia é uma aplicação web local de Banco de Dados I. A pessoa seleciona
artistas de que gosta e recebe recomendações entre as 1.000 playlists do recorte
do Spotify Million Playlist Dataset (MPD). A recomendação usa os artistas
selecionados na sessão e as ocorrências de faixas gravadas no MySQL.
Este documento descreve a aplicação ampliada e sua relação com o banco e com o enunciado.

Para instalar e demonstrar o sistema, consulte o [README](README.md).

## 1. O que a aplicação faz hoje

| Tela ou ação | Comportamento atual |
|---|---|
| **Buscar artistas** | Faz busca por trecho do nome enquanto a pessoa digita. As sugestões mostram quantas faixas o artista tem no recorte. A pesquisa tem uma espera de 220 ms antes de consultar o banco e cancela a requisição anterior quando necessário. |
| **Selecionar preferências** | Permite adicionar e remover até 20 nomes de artistas. O botão de exemplo preenche Rihanna, Drake e The Weeknd. O botão de recomendações fica desabilitado com a seleção vazia. |
| **Resultados** | Exibe as playlists com ocorrências dos artistas escolhidos. O padrão preserva a ordem decrescente por ocorrências. Os cartões exibem duas barras, uma relativa ao maior resultado e outra de compatibilidade percentual. |
| **Filtros e ordenação** | Permite combinar intervalos de duração, faixas e seguidores, compatibilidade mínima, tipo de playlist e presença de todos os nomes. Sete critérios de ordenação aceitam duas direções. |
| **Descobrir artistas** | Na busca, sugere até 12 nomes por quantidade de playlists distintas compartilhadas. É possível abrir o painel de artista e adicionar o nome às preferências. |
| **Explorar** | Navega por sete categorias do recorte, com lotes por categoria e acesso ao detalhe. |
| **Favoritos** | Salva IDs no navegador e recupera metadados no MySQL. É possível remover inclusive uma playlist indisponível. |
| **Exportar CSV** | No detalhe, exporta a lista completa de ocorrências de C3 em UTF-8, com posição original iniciada em 1. |
| **Detalhe da playlist** | Mostra nome, seguidores, número de faixas, duração total aproximada em minutos, número de edições, última modificação e indicação de colaboração quando aplicável. |
| **Tabela de faixas** | Exibe posição a partir de 1, nome da faixa, artista, álbum e duração em minutos. Destaca faixas dos artistas selecionados e indica as outras posições da mesma faixa usando seu ID. O nome do artista abre o painel correspondente. |
| **Por que recomendamos?** | Mostra quantas ocorrências cada artista selecionado tem na playlist, inclusive zero. As barras por artista e a compatibilidade geral usam o total de ocorrências da playlist como denominador. |
| **Playlists parecidas** | Mostra outras playlists ordenadas pela quantidade de faixas distintas em comum com a playlist aberta. É possível abrir qualquer resultado e continuar navegando. |
| **Painel de artista** | Mostra as playlists com pelo menos uma faixa do artista, sem repetir a playlist na lista. Ordena por seguidores e permite abrir um resultado. |
| **Copiar link** | Copia a URL local do detalhe, por exemplo `http://127.0.0.1:8000/#playlist/123`. O endereço identifica a playlist e pressupõe que o servidor local esteja em execução. |
| **Ver SQL** | Exibe em cada seção a instrução SQL parametrizada que produziu os dados e os valores dos parâmetros. |
| **Estados de interface** | Inclui carregamento, ausência de resultados, erro de consulta e playlist inexistente. A interface tem layout responsivo, botões navegáveis por teclado, painel de artista em diálogo e lote adicional por **Mostrar mais**. |

Os resultados são exibidos em lotes de 24, as playlists parecidas em lotes
de 8 e as playlists do painel de artista em lotes de 16. Nesses fluxos, o
servidor retorna a lista completa e o navegador controla a exibição. Explorar
carrega três cartões por categoria em uma requisição inicial e busca mais nove
da categoria escolhida a cada clique.

A seleção fica em memória na página e acompanha a navegação entre as telas.
Ao recarregar ou abrir uma nova aba, a seleção começa vazia. O link de detalhe
continua abrindo a playlist e as relacionadas. A contribuição por artista
precisa de uma seleção na mesma aba.

## 2. Como as recomendações são calculadas

- **Ranking por gosto (C2).** A pontuação de uma playlist é a soma das
  ocorrências das faixas dos artistas selecionados. Uma faixa repetida em
  posições diferentes entra na contagem a cada ocorrência. O número de
  seguidores é exibido como contexto. Empates de pontuação são ordenados
  pelo ID da playlist.
- **Explicação (C4).** A contribuição por artista soma as mesmas
  ocorrências, agora agrupadas pelo nome do artista. Por exemplo, com
  Rihanna, Drake e The Weeknd na playlist 123, The Weeknd aparece com zero.
  A soma das contribuições corresponde à pontuação da playlist no ranking.
- **Similaridade (C6).** A pontuação é o tamanho da interseção de IDs de
  faixas com a playlist aberta. Cada faixa em comum conta uma vez, mesmo
  quando aparece em várias posições. A playlist aberta fica fora da lista.
  A ordem desconsidera o tamanho relativo das playlists.
- **Identidade dos artistas.** C1 conta faixas agrupando por ID e nome.
  A seleção e as consultas C2, C4 e C5 usam o nome. Artistas homônimos
  aparecem como entradas separadas na busca quando ambos têm faixa no
  recorte, mas selecionar o nome reúne seus registros nos resultados.
  O relatório da Parte 3 usa os dois artistas chamados Drake como exemplo.

- **Compatibilidade.** Divide as ocorrências compatíveis pelo total de
  ocorrências e multiplica por 100. No detalhe, a interface a exibe quando
  há nomes selecionados. Uma playlist vazia tem compatibilidade 0%.
- **Métricas e filtros.** A duração soma os milissegundos de todas as
  ocorrências. A diversidade conta IDs de artistas distintos. A presença
  de todos os artistas exige uma ocorrência para cada nome solicitado,
  seguindo a comparação por nome do MySQL. O ID crescente desempata
  todos os rankings.

## 3. Consultas da Parte 3 e pontos de acesso

Todas são executadas no MySQL, com parâmetros vinculados e sem o
`LIMIT 10` usado nas capturas do relatório. A C1 trata os caracteres
`%` e `_` digitados como literais. A C3 traz também o ID da faixa e a
duração original em milissegundos para identificar repetições e somar
a duração total. Um `SELECT` auxiliar lê os metadados da playlist.

| Consulta | Método SQL principal | Acionamento |
|---|---|---|
| C1 — Busca de artistas | `Artist JOIN Track`, `LIKE`, `COUNT` e `GROUP BY` | `GET /api/artistas?q=...` |
| C2 — Playlists recomendadas | C2 delimita candidatos e conta as ocorrências compatíveis. CTEs acrescentam métricas, filtros e ordenação. | `GET /api/recomendacoes?artista=...` |
| C3 — Faixas da playlist | Três junções a partir de `Contains`, ordenação pela posição | `GET /api/playlists/<id>` |
| C4 — Contribuição | Dois `LEFT JOIN`, filtro da playlist na cláusula `ON` e `COUNT(c.position)` | Mesmo detalhe, com um ou mais parâmetros `artista` |
| C5 — Playlists do artista | Subconsulta `IN` com duas junções, ordenação por seguidores | `GET /api/playlists-do-artista?nome=...` |
| C6 — Playlists parecidas | Subconsulta `IN` para as faixas da playlist de origem e `COUNT(DISTINCT c.track_id)` | Mesmo detalhe, com ou sem seleção de artistas |

| Consulta adicional | Método SQL principal | Acionamento |
|---|---|---|
| Descoberta | Subconsulta de playlists candidatas, junções e `COUNT(DISTINCT)` agrupado por nome | `GET /api/descoberta?artista=...` |
| Categorias | Agregações de duração e diversidade, `ROW_NUMBER`, `UNION ALL` e recorte de posições | `GET /api/explorar` |
| Favoritos | `IN` com os IDs do navegador | `GET /api/favoritos?id=...` |

A API aceita múltiplos parâmetros `artista`, um por nome. Nas consultas
individuais, a resposta traz `linhas`, `sql` e `parametros`. O detalhe
reúne C3, C4, C6, os metadados e, com seleção, o resumo de compatibilidade em um JSON.

Fontes: [consultas implementadas](consultas.py),
[servidor](servidor.py) e [relatório da Parte 3](Grupo9_Parte3_Overleaf__1_.pdf).

## 4. Banco de dados e significado dos campos

Usa **MySQL 8.0**, tabelas **InnoDB** e banco padrão `spotify_mpd`. A
codificação padrão é `utf8mb4` com collation `utf8mb4_0900_ai_ci` para
nomes. As URIs do Spotify são armazenadas inteiras em colunas ASCII com
`ascii_bin`, preservando distinção entre maiúsculas e minúsculas. Todas
as colunas são obrigatórias.

| Tabela | Registros | Campos e significado |
|---|---:|---|
| `Artist` | 9.754 | `id` (PK, URI do Spotify), `name` (nome). |
| `Album` | 19.261 | `id` (PK, URI do Spotify), `name` (nome). |
| `Playlist` | 1.000 | `id` (PK, inteiro do MPD), `name`, `num_followers`, `collaborative` (0 ou 1), `num_edits`, `modified_at` (data UTC). |
| `Track` | 34.443 | `id` (PK, URI do Spotify), `name`, `duration` (milissegundos), `artist_id` (FK), `album_id` (FK). Cada registro aponta para um artista e um álbum. |
| `Contains` | 67.503 | `playlist_id` (FK), `track_id` (FK), `position` (inteiro a partir de zero). Cada linha é uma ocorrência de faixa em uma playlist. |

- **Relações.** Artist e Album têm relações 1:N com Track.
  Playlist e Track têm relação N:N por Contains. As quatro FKs usam
  `ON UPDATE CASCADE`. A exclusão de Playlist propaga a Contains.
  As outras referências usam `ON DELETE RESTRICT`.
- **Ocorrências.** A PK de Contains é `(track_id, playlist_id, position)`.
  O `UNIQUE (playlist_id, position)` garante uma faixa por posição.
  O recorte tem 751 pares playlist/faixa com repetição e 782
  ocorrências além da primeira nesses pares.
- **Origem.** `data/dataset.csv` tem 18 colunas e corresponde ao
  recorte `mpd.slice.0-999.json`. A preparação deduplica as entidades
  pelo ID e preserva todas as ocorrências válidas. Há 26 playlists
  colaborativas e duas faixas com duração zero, em três ocorrências.
- **Agregados deriváveis.** O CSV traz total de faixas, de artistas, de
  álbuns e duração total por playlist. O banco obtém esses valores por
  `COUNT(*)`, `COUNT(DISTINCT artist_id)`, `COUNT(DISTINCT album_id)` e
  `SUM(duration)` sobre as ocorrências relacionadas às faixas.
- **Limites do recorte.** Seguidores, edições e datas são os valores da
  coleta original. `modified_at` descreve a última modificação da
  playlist no recorte. Os dados disponíveis cobrem nomes, IDs, duração,
  posição e metadados de playlist. Gênero, letras, ano de lançamento,
  capas, atributos de áudio, histórico individual de escuta e contas
  de usuários exigiriam outra fonte ou modelagem.
- **IDs e links.** IDs de artista, álbum e faixa são URIs do Spotify.
  O ID numérico da playlist pertence ao MPD e serve para abrir o
  detalhe local. A aplicação gera capas com iniciais e cores, e
  funciona com o dataset local, sem integração ao serviço Spotify.

Fontes: [SQL de criação](../scripts/01_criar_banco.sql),
[modelo físico](../modelo-fisico.txt),
[levantamento do dataset](../docs/levantamento-dataset.md) e
[validação da carga](../docs/validacao-banco.md).

## 5. Arquitetura e escopo técnico

- **Interface.** HTML, CSS e JavaScript nativos, sem etapa de build,
  dependências de CDN ou tabelas de dados simulados. A navegação usa
  fragmentos da URL para busca, resultados, Explorar, Favoritos e detalhe.
- **Servidor.** Python 3.10+, `ThreadingHTTPServer` e PyMySQL. Serve
  a interface e a API na mesma origem. O endereço padrão é
  `127.0.0.1:8000` e a conexão ao MySQL é configurada por variáveis
  de ambiente. A porta HTTP é configurável.
- **Acesso aos dados.** Cada chamada abre uma conexão ao MySQL.
  As consultas da aplicação são de leitura. Criação e carga são
  executadas por scripts próprios fora do site. Favoritos persistem como IDs
  no `localStorage` da origem do servidor. A exportação CSV é gerada no
  navegador com os dados do detalhe.
- **Verificação já realizada.** Na implementação inicial, o fluxo
  C1–C6 foi exercitado no Firefox com MySQL 8.0 e o CSV carregado.
  As 37 verificações SQL da Parte 2 passaram, e a comparação de
  dados retornou zero divergências. Para reproduzir a execução,
  consulte o [README](README.md).

## 6. Requisitos do enunciado da Parte 4

| Tipo | O que a Parte 4 estabelece | Implicação para melhorias |
|---|---|---|
| Obrigatório | A aplicação web se conecta ao banco construído na Parte 2 e usa todas as consultas formuladas na Parte 3. | Preserve os fluxos C1–C6 ao acrescentar recursos. |
| Objetivo | Explorar os dados e apresentar os resultados de maneira amigável. Gráficos e mapas são exemplos de apresentação. | A forma de visualização pode acompanhar a pergunta que o dado responde. |
| Escopo | O foco é visualização e exploração. Inserção e alteração de informações no banco são desnecessárias. | Recursos de leitura atendem ao escopo. Se uma proposta exigir persistência, leve esse custo em conta. |
| Livre escolha | A linguagem de implementação pode ser escolhida pelo grupo. | Python, MySQL e JavaScript são as escolhas atuais. |
| Critério de avaliação | A criatividade em funcionalidades extras é considerada. Consultas dinâmicas com parâmetros fornecidos pela pessoa são um exemplo. | Vale destacar o dado explorado, os parâmetros e a interpretação na demonstração. |
| Apresentação | Defesa da modelagem conceitual e relacional, das consultas e demonstração da aplicação. | Cada melhoria precisa ser explicável durante a apresentação. |
| Relatório | Revisar as seções anteriores, relacionar a aplicação aos dados e mencionar e justificar alterações nos modelos ou consultas. | Registre mudanças das Partes 2 e 3 que forem necessárias para uma melhoria. |
| Decisão do projeto | A execução é local, conforme o pedido do grupo. | A demonstração usa o servidor e o banco da própria máquina. |

O relatório final deve conter introdução, datasets, projeto do banco
(modelos conceitual, lógico, físico e consultas), aplicação, distribuição
do trabalho, considerações finais, declaração de uso de IA e referências
e links. A declaração das Partes 1 a 3 deve ser preservada com o acréscimo
da declaração da Parte 4. Fonte: [enunciado da Parte 4](../parte4.md).

## 7. Implementação e validação

O [registro das melhorias](MELHORIAS-IMPLEMENTADAS.md) descreve consultas,
parâmetros, decisões técnicas, testes e a sequência de demonstração.
