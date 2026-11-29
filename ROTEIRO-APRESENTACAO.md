# Sintonia — roteiro da apresentação final

## 1. Visão geral da apresentação

**Banco de Dados I (ICP489) · UFRJ · 2026.2 · Grupo 9 · Prof. Vivian dos Santos Silva**

**10 slides · 11min30s no total · demonstração contínua de 4min30s · margem de 30s até o limite interno de 12min.** As apresentações começam em 02/12/2026. A ordem e o horário do grupo devem ser confirmados.

A pergunta que orienta a apresentação é como passar de um arquivo de ocorrências de faixas para uma aplicação que recomenda playlists e explica seus resultados. As repetições motivam o uso da posição no modelo conceitual. A tabela associativa e as restrições preservam essa informação. As consultas aproveitam a mesma estrutura para contar ocorrências, comparar faixas distintas e explicar recomendações na tela.

## 2. Distribuição das responsabilidades

| Integrante | Conteúdo e responsabilidade durante a apresentação | Tempo |
|---|---|---:|
| Pessoa 1 | Apresentar tema, objetivo, origem, conteúdo e escala do recorte. | 1min35s |
| Pessoa 2 | Explicar a Figura 1, as cardinalidades, a ocorrência em `Contains` e os agregados derivados. | 1min25s |
| Pessoa 3 | Explicar a Figura 2, as chaves, o modelo físico, a carga e a finalidade de C1–C6. | 2min35s |
| Pessoa 4 | Apresentar a arquitetura e conduzir busca, descoberta, recomendação e detalhe. Opera o computador durante toda a demonstração. | 3min05s |
| Pessoa 5 | Narrar o painel de artista, a similaridade, Explorar, Favoritos e CSV. Encerrar a apresentação. | 2min50s |

Durante a demonstração, a Pessoa 5 indica as ações com as próprias falas. A Pessoa 4 mantém o controle do computador.

## 3. Cronograma consolidado

| Integrante | Slides | Conteúdo | Tempo de fala fora da demonstração | Tempo durante a demonstração | Tempo de transição | Tempo total | Tempo acumulado |
|---|---|---|---:|---:|---:|---:|---:|
| Pessoa 1 | 1–3 | Tema e dataset | 1:30 | — | 0:05 | 1:35 | 1:35 |
| Pessoa 2 | 4 | Conceitual | 1:20 | — | 0:05 | 1:25 | 3:00 |
| Pessoa 3 | 5–7 | Lógico, físico, carga e consultas | 2:30 | — | 0:05 | 2:35 | 5:35 |
| Pessoa 4 | 8–9 | Arquitetura e primeira metade da demonstração | 0:45 | 2:10 | 0:10 | 3:05 | 8:40 |
| Pessoa 5 | 9–10 | Segunda metade da demonstração e conclusão | 0:30 | 2:15 | 0:05 | 2:50 | 11:30 |
| **Total** | **1–10** |  | **6:35** | **4:25** | **0:30** | **11:30** | **11:30** |

A janela contínua da demonstração vai de **6:25 a 10:55**. Ela inclui os cinco segundos de passagem de voz da Pessoa 4 à Pessoa 5. A coluna de transição registra esse tempo uma única vez. Os outros cinco segundos da Pessoa 4 são para abrir a aplicação no final do slide 8. Os cinco segundos da Pessoa 5 são para voltar ao PDF no início do slide 10. As demais trocas de slides da mesma pessoa cabem nos blocos de fala. O vídeo ocupa a mesma janela de 4min30s.

## 4. Roteiro de apresentação oral

As falas entre aspas são para ensaio. As indicações em itálico orientam o clique, a pausa ou a passagem de voz. Ao ler números, nomes e siglas, use pausas curtas para a turma acompanhar a tela.

### Pessoa 1

**Responsabilidade** — Tema, objetivo e dataset. **Tempo** — 1:35. **Slides** — 1–3. **Objetivo** — Mostrar de onde vêm os dados e por que cada linha importa.

**[1A] Slide 1 · 0:00–0:15.** “Bom dia. Somos o Grupo 9 e vamos apresentar o Sintonia, uma aplicação que usa um banco relacional de playlists, faixas, artistas e álbuns.” *Passe ao slide 2.*

**[1B] Slide 2 · 0:15–0:45.** “A pergunta do trabalho foi como encontrar playlists a partir dos artistas de que uma pessoa gosta. Para responder, organizamos os dados de forma que fosse possível ir da playlist às faixas, destas aos artistas e álbuns, e depois comparar playlists. As quatro etapas do projeto, do levantamento do dataset à aplicação, seguiram esse caminho.” *Passe ao slide 3.*

**[1C] Slide 3 · 0:45–1:35.** “O Spotify disponibilizou o Million Playlist Dataset para o RecSys Challenge de 2018. Usamos o arquivo com as primeiras mil playlists. No CSV, cada linha registra uma faixa em uma posição e reúne dados da playlist, da faixa, do artista e do álbum. Entre os 18 campos estão nomes e identificadores, duração da faixa, seguidores, edições, última modificação e colaboração. São dados históricos da coleta. Temos 34.443 faixas distintas e 67.503 ocorrências, porque a mesma faixa pode aparecer em várias playlists ou voltar em outra posição da mesma playlist.” *Aponte para os dois números maiores e passe a palavra.* “Essas repetições orientaram o nosso modelo.”

### Pessoa 2

**Responsabilidade** — Modelo conceitual. **Tempo** — 1:25. **Slide** — 4. **Objetivo** — Explicar como a posição preserva o fenômeno observado na fonte.

**[2A] Slide 4 · 1:35–3:00.** “A figura reúne Playlist, Track, Artist e Album. Em Record, cada faixa está associada a um artista, e um artista pode ter várias faixas. Em BelongsTo, cada faixa pertence a um álbum, e um álbum pode reunir várias faixas. O relacionamento central é Contains. Uma playlist contém várias faixas, e uma faixa pode aparecer em várias playlists. Por isso a relação é muitos para muitos.”

*Realce `position` na figura.* “Dentro de uma mesma playlist, a mesma faixa pode ocupar mais de uma posição. Encontramos 751 pares de playlist e faixa com repetição. A posição distingue cada ocorrência dentro da playlist e permite recuperar a sequência original. É a partir dessas ocorrências que contamos as faixas, os artistas e álbuns distintos e somamos a duração. Guardar esses totais em Playlist duplicaria informações que já podem ser calculadas pelos relacionamentos.”

*Passe ao slide 5 e à Pessoa 3.* “Vamos ver como essa posição se transforma em uma regra do banco.”

### Pessoa 3

**Responsabilidade** — Modelos lógico e físico, população e C1–C6. **Tempo** — 2:35. **Slides** — 5–7. **Objetivo** — Ligar as chaves às regras de integridade e as consultas às perguntas da aplicação.

**[3A] Slide 5 · 3:00–4:00.** “As quatro entidades viraram tabelas, cada uma com seu identificador. Em Track, as chaves estrangeiras apontam para Artist e Album e representam os dois relacionamentos de um para muitos. Contains vira a quinta tabela e associa uma playlist a uma faixa em uma posição. A chave primária de Contains reúne faixa, playlist e posição, e as chaves estrangeiras exigem que a faixa e a playlist existam. Há também uma restrição de unicidade sobre playlist e posição.” *Aponte para o exemplo.* “Na mesma playlist, a faixa A pode aparecer nas posições 3 e 10. Se tentarmos colocar a faixa B na posição 10, o banco rejeita a segunda ocupação daquela posição.” *Passe ao slide 6.*

**[3B] Slide 6 · 4:00–4:35.** “Implementamos o esquema em MySQL 8.0, com InnoDB e utf8mb4. Faixas, artistas e álbuns mantêm os identificadores originais do Spotify, com distinção entre maiúsculas e minúsculas. A preparação reuniu cada entidade por identificador e manteve todas as ocorrências em Contains. A validação comparou a carga com o CSV e confirmou que todas as referências encontravam os registros correspondentes.” *Passe ao slide 7.*

**[3C] Slide 7 · 4:35–5:35.** “Na busca, C1 encontra artistas por trecho do nome e conta suas faixas. C2 reúne as playlists dos artistas escolhidos e as classifica pelo número de ocorrências compatíveis. C3 recupera a ordem original de uma playlist com os nomes de faixas, artistas e álbuns e a duração. C4 explica a recomendação por artista. A junção externa mantém um artista escolhido mesmo quando ele não tem ocorrências naquela playlist, para que a tela possa mostrar zero. C5 encontra as playlists que contêm um artista, uma vez por playlist, usando a pertinência a um conjunto. C6 encontra outras playlists com faixas em comum. Nessa comparação, cada faixa compartilhada conta uma vez. No ranking de C2, cada ocorrência conta.” *Passe a palavra.* “Agora vamos ver essas perguntas respondidas na aplicação.”

### Pessoa 4

**Responsabilidade** — Arquitetura e primeira metade da demonstração. **Tempo** — 3:05. **Slides** — 8–9. **Objetivo** — Mostrar como os parâmetros da interface chegam ao banco e como a aplicação usa as respostas.

**[4A] Slide 8 · 5:35–6:25.** “No Sintonia, a interface em HTML, CSS e JavaScript envia as escolhas ao servidor Python. O servidor valida os parâmetros, consulta o MySQL e devolve os resultados que aparecem nas telas. A busca alimenta a seleção, os resultados abrem o detalhe e o detalhe permite explorar artistas e playlists relacionadas. Para refinar a recomendação, acrescentamos métricas calculadas no banco, filtros e ordenação. Vamos começar na busca e acompanhar o que cada etapa acrescenta.” *Deixe o slide 9 como marcador e troque para a aba local já carregada.*

**[4B] Busca e descoberta · 6:25–7:05.** “Ao digitar ‘the’, aparecem sugestões por trecho do nome, cada uma com sua contagem de faixas. Vou usar a combinação do relatório para que possamos comparar o resultado com o exemplo acadêmico.” *Selecione o botão de exemplo e mostre o painel de descoberta abaixo.* “Aqui aparecem outros artistas que dividem playlists com a seleção. Cada playlist compartilhada conta uma vez por nome sugerido. O botão Adicionar permite incluir o artista. Vou manter os três nomes para reproduzir o exemplo do detalhe.”

**[4C] Recomendações · 7:05–7:32.** *Clique em Recomendar playlists e aponte as duas barras.* “A primeira barra mostra as ocorrências compatíveis em relação ao maior resultado da lista. A segunda divide as ocorrências compatíveis pelo total de ocorrências da própria playlist. Assim conseguimos comparar playlists de tamanhos diferentes. A ordenação inicial continua pela contagem de ocorrências.”

**[4D] Filtro e ordenação · 7:32–8:00.** “Vou pedir pelo menos 50 faixas e ordenar por compatibilidade, da maior para a menor. O banco agrega as ocorrências, aplica o filtro e ordena o conjunto antes de a interface exibir os cartões em lotes. Também podemos filtrar por duração, seguidores, compatibilidade mínima, colaboração ou presença dos artistas.” *Aplique e aponte a contagem.*

**[4E] Detalhe · 8:00–8:35.** *Abra o fragmento `#playlist/123` na mesma aba.* “Este é o detalhe da playlist 123, que faz parte do conjunto filtrado. As faixas estão em ordem, com artista, álbum e duração. Aqui a posição exibida começa em um. Na explicação, Rihanna tem onze ocorrências, Drake tem seis e The Weeknd aparece com zero. É o efeito da junção externa que mostramos antes. São dezessete ocorrências compatíveis em duzentas e quarenta e cinco, cerca de sete por cento.”

**[4F] Passagem · 8:35–8:40.** “Do mesmo detalhe, podemos seguir pelas relações com outras playlists.” *Passe a voz e permaneça no computador.*

### Pessoa 5

**Responsabilidade** — Segunda metade da demonstração e conclusão. **Tempo** — 2:50. **Slides** — 9–10. **Objetivo** — Mostrar as formas de exploração e encerrar a narrativa que começou no dataset.

**[5A] Relações no detalhe · 8:40–9:15.** “Ao clicar em Rihanna, o painel mostra as playlists que contêm alguma faixa dela. Uma playlist aparece uma vez nessa lista, mesmo com várias faixas da artista. Em Playlists parecidas a pergunta muda. O que importa é quantas faixas distintas duas playlists têm em comum. Esse resultado permite continuar navegando a partir de uma playlist.” *A Pessoa 4 abre e fecha o painel e indica Playlists parecidas.*

**[5B] Explorar · 9:15–10:05.** “Em Explorar, a navegação funciona mesmo sem uma seleção de artistas. Temos classificações por seguidores, duração, diversidade, atividade de edição, data de modificação e colaboração. Para diversidade, o banco conta artistas distintos. Para duração, soma a duração das ocorrências. Os seguidores, as edições e as datas são os valores da coleta. Podemos buscar mais cartões de uma categoria por vez. Vou marcar uma das playlists para voltar a ela depois.” *A Pessoa 4 aponta duas ou três categorias, usa Mostrar mais se houver tempo e marca o primeiro cartão de Mais populares.*

**[5C] Favoritos · 10:05–10:35.** “O coração salva o identificador no navegador. Ao abrir Favoritos, a aplicação usa esse ID para recuperar os dados da playlist no MySQL. A preferência fica neste navegador e pode ser removida pelo mesmo coração. A partir daqui, abrimos o mesmo detalhe que usamos nas recomendações.” *A Pessoa 4 abre Favoritos e o cartão marcado.*

**[5D] CSV · 10:35–10:55.** “O botão Exportar CSV usa a lista completa de faixas já carregada no detalhe. A planilha mantém as posições, inclusive quando uma faixa aparece duas vezes.” *A Pessoa 4 clica em Exportar CSV e mostra o aviso de download.*

**[5E] Conclusão · 10:55–11:30.** *Volte ao PDF e mostre o slide 10.* “O banco relacional preserva a ordem e as repetições do recorte. Essa decisão aparece no detalhe da playlist e na contagem usada para recomendar. As chaves guardam a integridade das relações, e as junções e agregações permitem que o Sintonia recomende playlists, explique resultados e ofereça outros caminhos de exploração. Obrigado.”

## 5. Roteiro para slides

Use formato 16:9 e texto legível à distância. Aproveite o fundo escuro do Sintonia, com violeta para destaque e verde para compatibilidade. Nos slides de modelagem, coloque a figura oficial sobre fundo claro, mantendo os rótulos legíveis. As capturas de aplicação devem ser produzidas no ensaio com o banco carregado. Os textos abaixo são os elementos que entram nos slides.

### Slide 1 — Sintonia — Recomendação e exploração de playlists

**Responsável** — Pessoa 1. **Tempo previsto** — 0:15. **Objetivo** — Identificar o trabalho e o grupo.

**Conteúdo visível no slide**

- Sintonia — Recomendação e exploração de playlists
- Universidade Federal do Rio de Janeiro · Banco de Dados I (ICP489)
- 2026.2 · Grupo 9 · Prof. Vivian dos Santos Silva
- Giovanni Ornellas · Leonardo Lucena Xavier · Lucas Motta
- Rayssa Gomes · Vinicius Moura Andrade

**Elementos visuais e fonte** — Marca tipográfica e símbolo musical da tela Buscar, conforme [interface](aplicacao/sintonia.html). Nomes transcritos da capa do [relatório da Parte 3](aplicacao/Grupo9_Parte3_Overleaf__1_.pdf#page=1).

**Sugestão de layout** — Título grande, linha institucional abaixo e integrantes em duas linhas. **Fala correspondente** — [1A]. **Transição** — Avance para a pergunta do projeto.

### Slide 2 — Tema e objetivo

**Responsável** — Pessoa 1. **Tempo previsto** — 0:30. **Objetivo** — Ligar a pergunta de recomendação ao domínio do banco.

**Conteúdo visível no slide**

- Como encontrar playlists a partir dos artistas de que você gosta?
- Playlists · Faixas · Artistas · Álbuns
- Dataset → Modelagem → Consultas → Aplicação

**Elementos visuais e fonte** — Fluxo com quatro etapas e quatro rótulos do domínio, baseado na [Introdução do relatório](aplicacao/Grupo9_Parte3_Overleaf__1_.pdf#page=2).

**Sugestão de layout** — Pergunta no centro, fluxo horizontal abaixo. **Fala correspondente** — [1B]. **Transição** — Mostre a fonte e o tamanho do recorte.

### Slide 3 — Dataset utilizado

**Responsável** — Pessoa 1. **Tempo previsto** — 0:50. **Objetivo** — Diferenciar o MPD completo, o recorte e suas unidades de contagem.

**Conteúdo visível no slide**

- Spotify Million Playlist Dataset · RecSys Challenge 2018
- Original: 1 milhão de playlists · Recorte: `mpd.slice.0-999.json`
- 1.000 playlists · 9.754 artistas distintos · 19.261 álbuns distintos
- 34.443 faixas distintas · 67.503 ocorrências de faixas
- 1 linha do CSV = 1 ocorrência em uma posição · 18 campos
- Dados históricos da coleta

**Elementos visuais e fonte** — Indicadores numéricos e faixa visual com os rótulos **Playlist → Posição → Faixa → Artista / Álbum**. Use a [Seção 2 do PDF](aplicacao/Grupo9_Parte3_Overleaf__1_.pdf#page=2) e o [levantamento do CSV](docs/levantamento-dataset.md).

**Sugestão de layout** — Dê maior destaque à comparação entre faixas distintas e ocorrências. **Fala correspondente** — [1C]. **Transição** — Passe à Pessoa 2 com a pergunta sobre repetições.

### Slide 4 — Modelo conceitual

**Responsável** — Pessoa 2. **Tempo previsto** — 1:25. **Objetivo** — Explicar a Figura 1 com foco em `Contains` e na posição.

**Conteúdo visível no slide**

- Contains · Playlist ↔ Track · N:N
- Record · 1 artista por faixa
- BelongsTo · 1 álbum por faixa
- `position` distingue ocorrências · 751 pares playlist/faixa com repetição
- Métricas derivadas · faixas, artistas, álbuns e duração total

**Elementos visuais e fonte** — Figura 1 do [PDF, página 3, numerada 2](aplicacao/Grupo9_Parte3_Overleaf__1_.pdf#page=3). Use o recorte da figura ou exporte em melhor resolução a partir de [modelo-conceitual.brM3](modelo-conceitual.brM3). Compare com o [PNG da raiz](modelo-conceitual.png). Realce somente `Contains` e `position` por fora da figura.

**Sugestão de layout** — Figura em dois terços do quadro e chamadas curtas ao lado. **Fala correspondente** — [2A]. **Transição** — Passe à conversão da ocorrência em chave e à Pessoa 3.

### Slide 5 — Modelo lógico e chaves

**Responsável** — Pessoa 3. **Tempo previsto** — 1:00. **Objetivo** — Mostrar as cinco relações e a diferença entre a PK e a unicidade em Contains.

**Conteúdo visível no slide**

- 4 entidades → 4 tabelas · N:N → Contains
- Track → Artist e Album por chaves estrangeiras
- PK de Contains · faixa + playlist + posição
- UNIQUE · playlist + posição
- Exemplo didático · mesma playlist
- Posição 3 → Faixa A ✓ · Posição 10 → Faixa A ✓
- Posição 10 → Faixa B ✕ (já ocupada)

**Elementos visuais e fonte** — Figura 2 e Tabela 1 do [PDF, página 4, numerada 3](aplicacao/Grupo9_Parte3_Overleaf__1_.pdf#page=4). Compare com [modelo-logico.png](modelo-logico.png) ou exporte [modelo-logico.brM3](modelo-logico.brM3) em resolução maior. No PNG da raiz, recorte a margem e prefira a Figura 2 se a moldura de seleção de Contains ficar visível. Monte o exemplo em três linhas abaixo da figura.

**Sugestão de layout** — Figura dominante e faixa horizontal com o exemplo. **Fala correspondente** — [3A]. **Transição** — Passe para a implementação e a carga.

### Slide 6 — Modelo físico e população

**Responsável** — Pessoa 3. **Tempo previsto** — 0:35. **Objetivo** — Mostrar como esquema e carga preservam ocorrências e referências.

**Conteúdo visível no slide**

- MySQL 8.0 · InnoDB · utf8mb4
- IDs originais de faixas, artistas e álbuns · maiúsculas e minúsculas distintas
- CSV → Entidades por ID + todas as ocorrências → MySQL
- PKs, FKs e restrições de integridade
- Carga conferida com a fonte · zero referências órfãs

**Elementos visuais e fonte** — Fluxo de três passos baseado na [Seção 3(c)](aplicacao/Grupo9_Parte3_Overleaf__1_.pdf#page=5), nos [scripts de criação](scripts/01_criar_banco.sql) e na [validação](docs/validacao-banco.md).

**Sugestão de layout** — Fluxo central e dois selos textuais pequenos para tecnologia e validação. **Fala correspondente** — [3B]. **Transição** — Pergunte o que as relações permitem consultar.

### Slide 7 — Seis perguntas para o banco

**Responsável** — Pessoa 3. **Tempo previsto** — 1:00. **Objetivo** — Relacionar a finalidade de C1–C6 a ações na aplicação.

**Conteúdo visível no slide**

- Busca e recomendação
  - C1 · Que artistas correspondem ao texto? → Sugestões de busca
  - C2 · Onde estão os artistas escolhidos? → Ranking por ocorrências
- Detalhamento e explicação
  - C3 · O que toca e em que ordem? → Tabela de faixas
  - C4 · Quanto cada artista contribuiu? → Explicação, inclusive com zero
- Exploração de relações
  - C5 · Em quais playlists o artista aparece? → Painel de artista
  - C6 · Quais playlists têm faixas em comum? → Faixas distintas em comum

**Elementos visuais e fonte** — Três blocos de duas perguntas, derivados da [Tabela 4 e da Seção 3(d)](aplicacao/Grupo9_Parte3_Overleaf__1_.pdf#page=10).

**Sugestão de layout** — Realce visual em **ocorrências**, **zero** e **distintas**. **Fala correspondente** — [3C]. **Transição** — Passe à Pessoa 4 para mostrar as consultas na interface.

### Slide 8 — Do banco à interface

**Responsável** — Pessoa 4. **Tempo previsto** — 0:50. **Objetivo** — Situar a arquitetura e preparar o público para a navegação.

**Conteúdo visível no slide**

- Usuário → Interface web → Backend Python → MySQL
- Interface · HTML, CSS e JavaScript
- Busca → Recomendações → Detalhe
- Compatibilidade e filtros · Descoberta e Explorar · Favoritos e CSV

**Elementos visuais e fonte** — Esquema da arquitetura e uma captura real de Resultados, com as duas barras e o topo dos filtros. Use [ESTADO-ATUAL.md](aplicacao/ESTADO-ATUAL.md) e a aplicação local.

**Sugestão de layout** — Esquema à esquerda e detalhe de um cartão à direita. **Fala correspondente** — [4A]. **Transição** — Avance para o marcador 9 e abra a aba local.

### Slide 9 — Demonstração prática

**Responsável** — Pessoas 4 e 5. **Tempo previsto** — 4:30, incluindo a passagem de voz. **Objetivo** — Demonstrar o percurso completo e manter uma alternativa legível no PDF entregue.

**Conteúdo visível no slide**

- Preferências → Recomendações → Playlist 123
- Explorar → Favoritos → CSV
- Compatibilidade = ocorrências compatíveis ÷ total de ocorrências × 100
- Playlist 123 · Rihanna 11 · Drake 6 · The Weeknd 0

**Elementos visuais e fonte** — No PDF, use uma captura real de **Por que recomendamos?** na [playlist 123 local](http://127.0.0.1:8000/#playlist/123), com o trio selecionado. Durante a fala, mostre a aplicação em tela inteira ou o vídeo de backup.

**Sugestão de layout** — Percurso em duas linhas e captura ao lado da fórmula. O slide marca o início da demonstração no PDF. **Fala correspondente** — [4B] a [5D]. **Transição** — Aos 8:40 a Pessoa 5 assume a voz com a mesma tela aberta. Aos 10:55 volte ao PDF.

### Slide 10 — Conclusão

**Responsável** — Pessoa 5. **Tempo previsto** — 0:35, incluindo o retorno ao PDF. **Objetivo** — Fechar a narrativa ligando a ocorrência à experiência de recomendação.

**Conteúdo visível no slide**

- Do recorte histórico à aplicação
- Posição preservada em cada ocorrência
- Consultas para recomendar, explicar e explorar
- Obrigado

**Elementos visuais e fonte** — Três blocos conectados, **Dataset → Banco relacional → Sintonia**, com a cor de destaque da [interface](aplicacao/sintonia.css).

**Sugestão de layout** — Um percurso central com três blocos legíveis. **Fala correspondente** — [5E]. **Transição** — Encerrar aos 11:30.

## 6. Roteiro de demonstração prática

Prepare o banco já populado e a conexão conforme o [guia local](aplicacao/README.md). Na raiz, com o ambiente Python ativado, execute `python aplicacao/servidor.py`. Abra `http://127.0.0.1:8000/#buscar` em um perfil de demonstração, com a seleção e os filtros zerados. Deixe Favoritos vazio nesse perfil. Use uma única aba para preservar os artistas selecionados. Configure o navegador para salvar downloads sem diálogo e oculte notificações. Toda a navegação e o download são locais.

| Tempo | Responsável | Tela | Ação exata | Resultado esperado | Explicação | Consulta relacionada |
|---|---|---|---|---|---|---|
| 6:25–7:05 | Pessoa 4 | Buscar | Digite `the`, aguarde as sugestões, limpe o campo e clique em **Rihanna, Drake e The Weeknd**. Mostre **Descobrir artistas** e a contagem da primeira sugestão. | Sugestões com totais na busca, três nomes selecionados e sugestões de coocorrência. | A busca conta faixas por artista. A descoberta reúne playlists compartilhadas, exclui os nomes escolhidos e conta playlists distintas. | C1 e `DESCOBERTA` |
| 7:05–7:32 | Pessoa 4 | Resultados | Clique em **Recomendar playlists** e aponte as duas barras de um cartão. | Ranking padrão por ocorrências. Cada cartão mostra também seu percentual. | A barra de ocorrências tem como referência o maior resultado da lista. O percentual usa o total da própria playlist. | C2 e métricas |
| 7:32–8:00 | Pessoa 4 | Resultados | Abra **Filtros avançados**. Preencha **Faixas · mínimo** com `50`. Escolha **Compatibilidade**, mantenha **Decrescente** e clique em **Aplicar**. | A contagem cai e os primeiros cartões passam a seguir o percentual. 312 playlists antes do filtro e 214 depois. | O MySQL calcula agregados, aplica o limite e ordena antes dos lotes. | C2 com `RECOMENDACOES` e `METRICAS` |
| 8:00–8:35 | Pessoa 4 | Playlist 123 | Na barra de endereço da mesma aba, abra `http://127.0.0.1:8000/#playlist/123` e pressione Enter. Mostre a tabela e **Por que recomendamos?**. | **w o r k o u t**, 245 ocorrências, Rihanna 11, Drake 6 e The Weeknd 0. Compatibilidade de 17/245, cerca de **6,94%**. | A tabela mantém a ordem original. A junção externa preserva o artista com zero. | C3 e C4 |
| 8:35–8:40 | Pessoa 4 → Pessoa 5 | Mesmo detalhe | Mantenha **Por que recomendamos?** visível e passe a voz. | A tela permanece aberta durante a passagem. | O detalhe serve de ponto de partida para explorar outras playlists. | — |
| 8:40–9:15 | Pessoa 5 narra, Pessoa 4 opera | Painel de artista e detalhe | Clique em **Rihanna** no quadro de contribuição, mostre as playlists e feche o diálogo. Aponte **Playlists parecidas**. | O painel lista playlists com Rihanna. A seção de similaridade lista outras playlists por faixas em comum. | C5 usa pertinência a um conjunto. C6 conta IDs distintos. A playlist aberta fica fora da lista. | C5 e C6 |
| 9:15–10:05 | Pessoa 5 narra, Pessoa 4 opera | Explorar | No menu, abra **Explorar**. Percorra **Mais populares**, **Mais longas** e **Mais diversificadas**. Se houver tempo, use **Mostrar mais** em Mais populares. Marque o coração do primeiro cartão de Mais populares. | Rankings por categoria. **Tangled** (ID 765, 1.038 seguidores) no topo de Mais populares. | As categorias usam ordenação por metadados e métricas agregadas de duração ou diversidade. | `explorar()` e `METRICAS` |
| 10:05–10:35 | Pessoa 5 narra, Pessoa 4 opera | Favoritos | Abra **Favoritos** pelo menu e clique no cartão marcado. | A playlist salva aparece e o detalhe abre com o coração marcado. | O ID é salvo no `localStorage`. Os metadados são lidos do banco por ID. | `FAVORITOS` e consulta de detalhe |
| 10:35–10:55 | Pessoa 5 narra, Pessoa 4 opera | Detalhe do favorito | Clique em **Exportar CSV** e aponte o aviso de download. | Arquivo com ID no nome. As colunas são posição, nome da faixa, artista, álbum e duração em minutos. | Reutiliza a lista completa de C3 e mantém as posições repetidas em linhas separadas. | C3, já executada no detalhe |

**Por que usar esses exemplos.** Os dados foram recalculados no CSV. O roteiro foi conferido no Firefox headless com a aplicação e o MySQL local, usando as consultas de leitura. A execução confirmou a busca por `the`, a descoberta, 312 → 214 playlists, o filtro e a ordenação, as 245 ocorrências e a contribuição 11/6/0 da playlist 123, 6,94% de compatibilidade, o painel de Rihanna, as playlists parecidas, a liderança de **Tangled** em Mais populares, o favorito e o acionamento do CSV. O teste observou o nome do arquivo gerado pelo navegador. No CSV de origem, a playlist 123 é a 12ª no ranking padrão e **Talk Dirty (feat. 2 Chainz)** aparece nas posições exibidas 43 e 233. Para manter a passagem previsível, use o endereço da playlist 123 após o filtro, mesmo se o cartão estiver fora do primeiro lote.

**Como as melhorias se ligam aos dados.** Use este quadro para responder a perguntas após a fala ou detalhar o ensaio.

| Melhoria | Problema que resolve | Dados e operação |
|---|---|---|
| Compatibilidade | Comparar playlists de tamanhos diferentes. | A extensão de C2 divide ocorrências selecionadas pelo total agregado de `Contains`. No detalhe, a mesma proporção vem de C4 e C3. |
| Filtros avançados | Refinar a lista por características combináveis. | `Playlist`, `Contains`, `Track` e `Artist` fornecem seguidores, colaboração, duração, volume e presença dos nomes. No modo todos, o banco verifica se algum nome selecionado está ausente. |
| Ordenação | Priorizar uma métrica para comparar recomendações. | Ordenação por ocorrências, percentual, seguidores, duração, quantidade de faixas, diversidade ou última modificação. As duas direções têm desempate por ID. |
| Descoberta | Encontrar outros artistas a partir dos escolhidos. | `Contains`, `Track` e `Artist` ligam os nomes às playlists. Uma agregação conta playlists distintas compartilhadas por nome sugerido. |
| Explorar | Navegar pelo acervo independentemente das preferências. | `Playlist` fornece popularidade, edições, datas e colaboração. Junções e agregações obtêm duração e diversidade. O MySQL classifica e pagina por categoria. |
| Favoritos | Reabrir playlists de interesse. | O navegador guarda os IDs. A consulta parametrizada recupera os metadados de `Playlist`. |
| CSV | Levar as faixas a uma planilha. | A lista de C3 reúne posição, faixa, artista, álbum e duração. A interface gera o arquivo UTF-8 com todas as ocorrências. |

## 7. Roteiro para gravação do vídeo de backup

Grave a tela com o banco local populado, o servidor em execução e o navegador no mesmo estado inicial da demonstração. Use janela em tela cheia, resolução de 1920 × 1080 se possível, zoom legível e apenas a interface visível. O vídeo pode ser mudo. Ensaie com as falas abaixo, mova o cursor somente para destacar a ação e reserve alguns segundos em cada resultado para leitura. Se a consulta atrasar durante a gravação, repita o trecho ou retire o tempo morto sem eliminar o clique e a chegada do resultado.

| Intervalo de tempo no vídeo | Tela | Ação executada | Resultado exibido | Fala correspondente |
|---|---|---|---|---|
| 0:00–0:40 | Buscar | Digitar `the`, limpar, aplicar o trio de exemplo e mostrar Descobrir artistas. | Sugestões da busca, três nomes e artistas relacionados. | Pessoa 4 · [4B] |
| 0:40–1:07 | Resultados | Clicar em **Recomendar playlists** e indicar as duas barras. | Ranking padrão e duas métricas. | Pessoa 4 · [4C] |
| 1:07–1:35 | Resultados | Aplicar mínimo de 50 faixas e compatibilidade decrescente. | Contagem filtrada e nova ordem. | Pessoa 4 · [4D] |
| 1:35–2:10 | Playlist 123 | Abrir `#playlist/123` na mesma aba, mostrar tabela e contribuição. | Posições e contagem 11/6/0. | Pessoa 4 · [4E] |
| 2:10–2:15 | Mesmo detalhe | Deixar o quadro de contribuição visível. | A imagem permanece durante a passagem de voz. | Pessoa 4 → Pessoa 5 · [4F] |
| 2:15–2:50 | Painel e detalhe | Abrir Rihanna, fechar o painel e indicar **Playlists parecidas**. | Uma lista por artista e outra por faixas distintas. | Pessoa 5 · [5A] |
| 2:50–3:40 | Explorar | Percorrer as mesmas categorias e favoritar o primeiro cartão de Mais populares. | Categorias, métricas e coração marcado. | Pessoa 5 · [5B] |
| 3:40–4:10 | Favoritos | Abrir Favoritos e o cartão marcado. | Favorito disponível e detalhe sincronizado. | Pessoa 5 · [5C] |
| 4:10–4:30 | Detalhe | Exportar CSV e manter o aviso de download visível. | Download local do arquivo. | Pessoa 5 · [5D] |

Exporte em MP4, com versão local no computador da projeção e cópia em mídia externa. Teste o arquivo do início ao fim sem internet, sem áudio e com a narração das duas pessoas. Confira a passagem de voz aos **2:15 do vídeo** e o término aos **4:30**. Ao optar pelo vídeo, inicie-o aos 6:25 da apresentação e passe à conclusão aos 10:55. Se houver falha já durante a demonstração, deixe disponíveis os marcadores **0:40**, **1:35** e **2:15** para retomar do ponto compatível com o cronômetro.

## 8. Conteúdos opcionais e controle de atrasos

- **Marcos de tempo** — Modelo conceitual encerrado em 3:00, aplicação aberta em 6:25, passagem de voz em 8:40, conclusão a partir de 10:55. Uma pessoa do grupo acompanha o cronômetro e sinaliza discretamente quando faltarem 30 segundos para o próximo marco.
- **Com 15–25 segundos de atraso** — Em Explorar, aponte duas categorias na mesma região da tela e pule **Mostrar mais**. Economize o tempo de espera e mantenha as explicações sobre duração e diversidade.
- **Com 30–45 segundos de atraso** — Mantenha a explicação de C5 e C6 no slide 7 e aponte as duas opções do detalhe sem abrir o painel. Em Favoritos e CSV, indique os controles e descreva em uma frase a persistência no navegador e o uso de C3. Preserve o encerramento dentro dos 12 minutos.
- **Se o banco ou a projeção falhar** — Use a gravação a partir do trecho pertinente. Se o atraso já for grande, priorize o detalhe da playlist 123 e Explorar no vídeo, e siga para a conclusão.
- **Conteúdo obrigatório** — Preserve tema, objetivo, origem e alcance dos dados, os dois diagramas, implementação física, finalidade de C1–C6 e funcionamento da aplicação. Na demonstração, priorize busca, recomendação e o zero da C4. Deixe **Ver SQL**, abertura da planilha e alterações na seleção de descoberta para perguntas.

## 9. Checklist de preparação e entrega

- [ ] Revisar a documentação acadêmica.
- [ ] Distribuir as responsabilidades entre os cinco integrantes.
- [ ] Construir os slides conforme o roteiro.
- [ ] Conferir os diagramas conceitual e lógico.
- [ ] Verificar a coerência entre os modelos apresentados.
- [ ] Conferir as estatísticas do dataset.
- [ ] Revisar a explicação das consultas C1–C6.
- [ ] Confirmar as funcionalidades atuais da aplicação.
- [ ] Validar os exemplos da demonstração, incluindo o filtro de 50 faixas e a abertura da playlist 123 na mesma aba.
- [ ] Testar o banco de dados.
- [ ] Testar a aplicação funcionando localmente.
- [ ] Ensaiar individualmente as falas.
- [ ] Ensaiar a apresentação completa com cronômetro e com a Pessoa 4 operando do início ao fim.
- [ ] Ajustar a apresentação para o limite de 12 minutos.
- [ ] Gravar o vídeo de backup. A gravação é fortemente recomendada e torna-se obrigatória se o grupo não puder levar seu próprio computador.
- [ ] Testar a reprodução offline do vídeo.
- [ ] Exportar os slides em PDF.
- [ ] Disponibilizar o PDF e, se gravado, o vídeo no Google Drive até 01/12/2026.
- [ ] Verificar as permissões de leitura do PDF e do vídeo.
- [ ] Enviar o link como resposta à atividade da professora até 01/12/2026.
- [ ] Preparar o computador para a demonstração presencial e confirmar o horário do grupo a partir de 02/12/2026.
- [ ] Caso não seja possível levar um computador, avisar a professora em `vivian@ic.ufrj.br` até as 20h de 01/12/2026 e levar o vídeo pronto para reprodução.
- [ ] Garantir que o relatório final contenha o link para o código-fonte e testar a permissão de acesso.
- [ ] Entregar o relatório final até 13/12/2026. As entregas desta etapa não admitem atraso.

## 10. Fontes internas consultadas

As páginas indicadas abaixo referem-se ao índice do PDF, contando a capa como página 1.

| Conteúdo | Fonte e trechos usados |
|---|---|
| Capa, tema e origem | [Relatório consolidado da Parte 3](aplicacao/Grupo9_Parte3_Overleaf__1_.pdf), capa e §§ 1–2 (p. 1–2). A leitura incluiu as 17 páginas, até a declaração de uso de IA. |
| Dataset e carga | [CSV](data/dataset.csv), [levantamento](docs/levantamento-dataset.md), [preparação](scripts/02_preparar_dados.py), [carga](scripts/03_popular_banco.py), [validação e comparação](docs/validacao-banco.md). |
| Conceitual e lógico | Relatório, §§ 3(a)–(b), Figura 1 (p. 3, numerada 2), Figura 2 e Tabela 1 (p. 4, numerada 3). Diagramas em [BRModelo conceitual](modelo-conceitual.brM3) e [lógico](modelo-logico.brM3), com [PNG conceitual](modelo-conceitual.png) e [PNG lógico](modelo-logico.png). |
| Físico e integridade | Relatório, § 3(c), Tabelas 2–3, definição física e Figuras 3–12 (p. 5–9). [Modelo físico](modelo-fisico.txt), [SQL efetivo](scripts/01_criar_banco.sql) e [histórico de revisão](docs/mudancas-nos-modelos.md). |
| C1–C6 | Relatório, § 3(d), Tabela 4 e Figuras 13–18 (p. 10–16). [Consultas atuais](aplicacao/consultas.py) e [testes de integração](scripts/testes/testar_sintonia.py). |
| Aplicação, extras e execução | [README da raiz](README.md), [README da aplicação](aplicacao/README.md), [estado atual](aplicacao/ESTADO-ATUAL.md), [melhorias implementadas](aplicacao/MELHORIAS-IMPLEMENTADAS.md), [backend](aplicacao/servidor.py), [HTML](aplicacao/sintonia.html), [JavaScript](aplicacao/sintonia.js) e [CSS](aplicacao/sintonia.css). |
| Requisitos e entregas | [Enunciado da Parte 4](parte4.md), requisitos das etapas anteriores reproduzidos no relatório consolidado, [documentação das etapas anteriores](docs/README.md) e orientações da professora fornecidas para esta apresentação. |

## 11. Divergências encontradas e pendências de verificação

- **Localização das fontes.** O relatório mais recente está em `aplicacao/`. O enunciado avulso encontrado é o da Parte 4. Para as Partes 1–3, o roteiro usa os requisitos e evidências disponíveis nos relatórios e na documentação do projeto.
- **Cardinalidades e limites do esquema.** A Figura 1 coloca `(1,n)` junto a Track e `(1,1)` junto a Artist e Album em Record e BelongsTo. A leitura é de um artista e um álbum por faixa, com várias faixas possíveis para cada artista ou álbum, como confirma a Figura 2 com as duas FKs obrigatórias em Track. A participação mínima de uma ocorrência em Contains no recorte é conferida pela validação da carga. Uma FK de Contains protege a existência das entidades referenciadas, mas por si só permite uma playlist cadastrada sem ocorrência. O mesmo vale para Artist e Album sem Track. Mantenha a figura original e explique a semântica em voz.
- **Nomes de FKs e versões históricas.** A Tabela 1 e a Figura 2 usam `fk_Artist_id`, `fk_Album_id`, `fk_Track_id` e `fk_Playlist_id`. O SQL usa `artist_id`, `album_id`, `track_id` e `playlist_id`. As referências correspondem. Evidências mais antigas registram a PK de duas colunas ou `collaborative` como `VARCHAR`. A versão consolidada e o esquema atual adotam a PK tripla com UNIQUE separado e `collaborative` booleano.
- **Consultas históricas e aplicação atual.** O PDF usa exemplos fixos e `LIMIT 10` para as capturas. A aplicação usa parâmetros e exibição em lotes, com desempates determinísticos. A consulta de recomendação reaproveita C2 e acrescenta métricas, filtros e ordenação. C3 recupera também o ID da faixa e a duração original para uso na interface. As sete melhorias pertencem à Parte 4.
- **Nomes de artistas e medidas de diversidade.** C1 conta por ID e nome. O fluxo de seleção, contribuição e descoberta considera nomes, o que reúne homônimos como Drake. A diversidade de uma playlist conta IDs de artistas distintos. Convém manter essa distinção se houver pergunta sobre o agrupamento.
- **Estado da verificação.** As estatísticas conferem com a Parte 3. O teste automatizado da navegação passou no MySQL local e no Firefox headless, com o acionamento do CSV conferido pelo nome do arquivo. Falta ensaiar a operação manual e a fala cronometrada no equipamento de apresentação, conferir o download real nesse perfil, produzir as capturas e a gravação e testar a reprodução offline. Confirme também o horário de apresentação e o acesso aos links de entrega.
