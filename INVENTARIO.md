# Inventário do projeto

O trabalho modela e carrega um recorte do Spotify Million Playlist Dataset
em MySQL. Para executar o fluxo completo, consulte o
[guia de reconstrução](docs/reconstruir-banco.md).

## Raiz e dados

| Caminho | Função |
|---|---|
| `./` | Raiz do projeto e ponto de partida dos comandos documentados. |
| [.gitignore](.gitignore) | Exclui ambiente virtual, caches Python, CSVs processados e arquivos auxiliares do LaTeX. |
| [README.md](README.md) | Apresentação da entrega, comandos principais e resultados registrados. |
| [INVENTARIO.md](INVENTARIO.md) | Este inventário. |
| [MUDANCAS-NOS-MODELOS.md](MUDANCAS-NOS-MODELOS.md) | Atalho para o histórico das mudanças de modelagem. |
| [requirements.txt](requirements.txt) | Versão de PyMySQL usada pelos scripts que acessam o banco. |
| [modelo-conceitual.brM3](modelo-conceitual.brM3) | Modelo conceitual editável no brModelo. |
| [modelo-conceitual.png](modelo-conceitual.png) | Exportação visual das entidades e dos relacionamentos. |
| [modelo-logico.brM3](modelo-logico.brM3) | Modelo relacional editável, com tipos, chaves e restrições. |
| [modelo-logico.png](modelo-logico.png) | Exportação do modelo relacional, com a chave tripla de Contains e o ícone de unicidade. |
| [modelo-fisico.txt](modelo-fisico.txt) | Definição SQL das tabelas e restrições, para execução em um banco MySQL já selecionado. |
| [data/](data/) | Dados de entrada e destino padrão da preparação. |
| [data/dataset.csv](data/dataset.csv) | Recorte de 1.000 playlists, com 67.503 ocorrências de faixas e 18 colunas. |
| `.agents/` | Diretório reservado para configuração de agentes, vazio neste ambiente. |
| `.aws/` | Diretório reservado para configuração da AWS, vazio neste ambiente. |
| `.codex/` | Diretório reservado para configuração do Codex, vazio neste ambiente. |
| `.git/` | Local dos metadados do Git, vazio neste ambiente. |

## Sintonia — Parte 4

| Caminho | Função |
|---|---|
| [parte4.md](parte4.md) | Enunciado da implementação web e da entrega acadêmica. |
| [aplicacao/](aplicacao/) | Interface e servidor local do recomendador de playlists. |
| [aplicacao/README.md](aplicacao/README.md) | Comandos de execução e roteiro de demonstração das seis consultas. |
| [ESTADO-ATUAL.md](aplicacao/ESTADO-ATUAL.md) | Funcionalidades, esquema do banco e requisitos para avaliar melhorias no Sintonia. |
| [Grupo9_Parte3_Overleaf__1_.pdf](aplicacao/Grupo9_Parte3_Overleaf__1_.pdf) | Relatório da Parte 3, com modelos e consultas C1 a C6. |
| [sintonia.html](aplicacao/sintonia.html) | Documento HTML e estrutura da interface. |
| [sintonia.css](aplicacao/sintonia.css) | Estilos responsivos e visualizações. |
| [sintonia.js](aplicacao/sintonia.js) | Navegação, busca e exibição dos dados vindos do servidor. |
| [servidor.py](aplicacao/servidor.py) | Servidor HTTP local e API de leitura via MySQL. |
| [consultas.py](aplicacao/consultas.py) | Consultas SQL parametrizadas da Parte 3 e consulta auxiliar de metadados. |

## Scripts

| Caminho | Função |
|---|---|
| [scripts/](scripts/) | Fluxo de obtenção, preparação, criação, carga e validação. |
| [baixar_dataset.py](scripts/baixar_dataset.py) | Baixa o recorte JSON de um espelho público e gera o CSV bruto. |
| [01_criar_banco.sql](scripts/01_criar_banco.sql) | Apaga e recria `spotify_mpd` com as cinco tabelas e suas restrições. |
| [02_preparar_dados.py](scripts/02_preparar_dados.py) | Valida o CSV bruto, normaliza valores e gera um CSV por tabela. |
| [03_popular_banco.py](scripts/03_popular_banco.py) | Insere os CSVs preparados em lotes, em ordem de dependência, e confere as contagens. |
| [04_validar_banco.sql](scripts/04_validar_banco.sql) | Executa 37 verificações de integridade, domínio e consistência no banco. |
| [05_comparar_com_dataset.py](scripts/05_comparar_com_dataset.py) | Compara as linhas do banco e os agregados das playlists com o CSV bruto. |
| [scripts/testes/](scripts/testes/) | Testes automatizados da preparação e do banco. |
| [testar_criacao.sh](scripts/testes/testar_criacao.sh) | Recria o banco de teste e verifica tabelas, chaves e restrições. |
| [testar_preparacao.py](scripts/testes/testar_preparacao.py) | Exercita a preparação com o CSV real e entradas de controle em uma pasta temporária. |
| [testar_carga.py](scripts/testes/testar_carga.py) | Testa carga completa, comparação registro a registro e reversão de uma carga inválida. |
| [testar_validacao.sh](scripts/testes/testar_validacao.sh) | Testa as verificações sobre o banco populado e confirma que elas detectam divergências introduzidas de propósito. |

## Documentação e relatório

| Caminho | Função |
|---|---|
| [docs/](docs/) | Guias, relatório, modelos descritos em texto e evidências. |
| [docs/README.md](docs/README.md) | Origem do recorte, como obter o CSV e links da Parte 1. |
| [levantamento-dataset.md](docs/levantamento-dataset.md) | Perfil do CSV, conversões e SHA-256 do recorte entregue. |
| [mudancas-nos-modelos.md](docs/mudancas-nos-modelos.md) | Histórico da chave de Contains e de `Playlist.collaborative`. |
| [reconstruir-banco.md](docs/reconstruir-banco.md) | Passo a passo para configurar, reconstruir, validar e testar o banco. |
| [validacao-banco.md](docs/validacao-banco.md) | Verificações SQL, comparação com o CSV e testes de detecção. |
| [revisao-final.md](docs/revisao-final.md) | Conferência técnica e referência às execuções registradas. |
| [relatorio-parte2.pdf](docs/relatorio-parte2.pdf) | Relatório acadêmico compilado com os modelos, a definição física e as capturas. |
| [docs/modelos/](docs/modelos/) | Descrição textual dos modelos. |
| [modelo-logico.md](docs/modelos/modelo-logico.md) | Relações, chaves e mapeamento para o modelo físico. |
| [modelo-fisico.md](docs/modelos/modelo-fisico.md) | Colunas, tipos, restrições e decisões da implementação MySQL. |
| [docs/relatorio/](docs/relatorio/) | Notas de redação e fonte do relatório. |
| [texto-t01-t03.md](docs/relatorio/texto-t01-t03.md) | Notas sobre as etapas de modelagem conceitual e lógica. |
| [texto-t05-t08.md](docs/relatorio/texto-t05-t08.md) | Notas sobre criação, preparação e carga. |
| [docs/relatorio/latex/](docs/relatorio/latex/) | Projeto autossuficiente para edição e compilação no Overleaf. |
| [main.tex](docs/relatorio/latex/main.tex) | Fonte do relatório, com referências às imagens e à definição SQL. |
| [docs/relatorio/latex/modelos/](docs/relatorio/latex/modelos/) | Cópias dos modelos incluídos no pacote LaTeX. |
| [modelo-conceitual.brM3](docs/relatorio/latex/modelos/modelo-conceitual.brM3) | Cópia do modelo conceitual editável. |
| [modelo-logico.brM3](docs/relatorio/latex/modelos/modelo-logico.brM3) | Cópia do modelo lógico editável. |
| [modelo-fisico.txt](docs/relatorio/latex/modelos/modelo-fisico.txt) | Cópia do SQL reproduzido no corpo do relatório. |
| [docs/relatorio/latex/imagens/](docs/relatorio/latex/imagens/) | Diagramas e capturas usados pelo LaTeX. |
| [modelo-conceitual.png](docs/relatorio/latex/imagens/modelo-conceitual.png) | Diagrama da seção de modelo conceitual. |
| [modelo-logico.png](docs/relatorio/latex/imagens/modelo-logico.png) | Diagrama da seção de modelo lógico. |

## Evidências de execução

As evidências de 1 de novembro registram a revisão da chave tripla de
Contains. Os textos daquela execução citam o modelo lógico da época,
que ainda usava `VARCHAR` em `Playlist.collaborative`.

| Caminho | Função |
|---|---|
| [docs/evidencias/](docs/evidencias/) | Saídas das execuções, capturas e manifesto de integridade. |
| [docs/relatorio/latex/evidencias/](docs/relatorio/latex/evidencias/) | Cópias dos registros de 1 de novembro incluídas no pacote do relatório. |
| [docs/evidencias/historico/](docs/evidencias/historico/) | Execuções de 29 de outubro, anteriores à revisão da chave tripla. |
| [reconstrucao-banco-2026-10-29.txt](docs/evidencias/historico/reconstrucao-banco-2026-10-29.txt) | Registro histórico de reconstrução do banco. |
| [validacao-banco-2026-10-29.txt](docs/evidencias/historico/validacao-banco-2026-10-29.txt) | Registro histórico dos resultados de validação. |
| [manifesto-arquivos.sha256](docs/evidencias/manifesto-arquivos.sha256) | SHA-256 dos arquivos da entrega. Verifique da raiz com `sha256sum -c docs/evidencias/manifesto-arquivos.sha256`. |

| Registro em `docs/evidencias/` | Cópia em `docs/relatorio/latex/evidencias/` | Função |
|---|---|---|
| [00-modelos-dataset.txt](docs/evidencias/00-modelos-dataset.txt) | [Cópia](docs/relatorio/latex/evidencias/00-modelos-dataset.txt) | Conferência dos modelos e levantamento do CSV na revisão de novembro. |
| [01-teste-criacao.txt](docs/evidencias/01-teste-criacao.txt) | [Cópia](docs/relatorio/latex/evidencias/01-teste-criacao.txt) | Resultado do teste de criação e restrições do banco. |
| [02-teste-preparacao.txt](docs/evidencias/02-teste-preparacao.txt) | [Cópia](docs/relatorio/latex/evidencias/02-teste-preparacao.txt) | Resultado do teste de preparação dos dados. |
| [03-preparacao.txt](docs/evidencias/03-preparacao.txt) | [Cópia](docs/relatorio/latex/evidencias/03-preparacao.txt) | Saída da geração dos cinco CSVs preparados. |
| [04-teste-carga.txt](docs/evidencias/04-teste-carga.txt) | [Cópia](docs/relatorio/latex/evidencias/04-teste-carga.txt) | Resultado dos testes de carga e rollback. |
| [05-teste-validacao.txt](docs/evidencias/05-teste-validacao.txt) | [Cópia](docs/relatorio/latex/evidencias/05-teste-validacao.txt) | Resultado dos testes de validação e detecção de divergências. |
| [06-conferencia-fisico-sql.txt](docs/evidencias/06-conferencia-fisico-sql.txt) | [Cópia](docs/relatorio/latex/evidencias/06-conferencia-fisico-sql.txt) | Comparação de metadados entre o modelo físico e o script de criação. |
| [07-provas-contains.txt](docs/evidencias/07-provas-contains.txt) | [Cópia](docs/relatorio/latex/evidencias/07-provas-contains.txt) | Ensaios de repetição de faixa, duplicação da ocorrência e conflito de posição. |
| [capturas-consultas.txt](docs/evidencias/capturas-consultas.txt) | [Cópia](docs/relatorio/latex/evidencias/capturas-consultas.txt) | Consultas SQL usadas nas capturas e transcrição dos resultados. |
| [integridade-resumo.txt](docs/evidencias/integridade-resumo.txt) | [Cópia](docs/relatorio/latex/evidencias/integridade-resumo.txt) | Resumo dos testes, ambiente e hashes dos arquivos da execução. |
| [reconstrucao-banco.txt](docs/evidencias/reconstrucao-banco.txt) | [Cópia](docs/relatorio/latex/evidencias/reconstrucao-banco.txt) | Registro da criação, preparação e carga do banco. |
| [validacao-banco.txt](docs/evidencias/validacao-banco.txt) | [Cópia](docs/relatorio/latex/evidencias/validacao-banco.txt) | Saída da validação SQL e da comparação com o CSV. |

## Capturas das consultas

A pasta [docs/evidencias/capturas/](docs/evidencias/capturas/) guarda os
PNGs das consultas. Cada arquivo também consta no pacote LaTeX.

| Captura original | Cópia no relatório | Conteúdo |
|---|---|---|
| [01_playlist_count.png](docs/evidencias/capturas/01_playlist_count.png) | [Cópia](docs/relatorio/latex/imagens/01_playlist_count.png) | Contagem de registros de Playlist. |
| [02_playlist_limit10.png](docs/evidencias/capturas/02_playlist_limit10.png) | [Cópia](docs/relatorio/latex/imagens/02_playlist_limit10.png) | Amostra de dez linhas de Playlist. |
| [03_track_count.png](docs/evidencias/capturas/03_track_count.png) | [Cópia](docs/relatorio/latex/imagens/03_track_count.png) | Contagem de registros de Track. |
| [04_track_limit10.png](docs/evidencias/capturas/04_track_limit10.png) | [Cópia](docs/relatorio/latex/imagens/04_track_limit10.png) | Amostra de dez linhas de Track. |
| [05_artist_count.png](docs/evidencias/capturas/05_artist_count.png) | [Cópia](docs/relatorio/latex/imagens/05_artist_count.png) | Contagem de registros de Artist. |
| [06_artist_limit10.png](docs/evidencias/capturas/06_artist_limit10.png) | [Cópia](docs/relatorio/latex/imagens/06_artist_limit10.png) | Amostra de dez linhas de Artist. |
| [07_album_count.png](docs/evidencias/capturas/07_album_count.png) | [Cópia](docs/relatorio/latex/imagens/07_album_count.png) | Contagem de registros de Album. |
| [08_album_limit10.png](docs/evidencias/capturas/08_album_limit10.png) | [Cópia](docs/relatorio/latex/imagens/08_album_limit10.png) | Amostra de dez linhas de Album. |
| [09_contains_count.png](docs/evidencias/capturas/09_contains_count.png) | [Cópia](docs/relatorio/latex/imagens/09_contains_count.png) | Contagem de registros de Contains. |
| [10_contains_limit10.png](docs/evidencias/capturas/10_contains_limit10.png) | [Cópia](docs/relatorio/latex/imagens/10_contains_limit10.png) | Amostra de dez linhas de Contains. |

## Arquivos gerados localmente

- `data/processados/` recebe `artist.csv`, `album.csv`, `playlist.csv`,
  `track.csv` e `contains.csv`, um arquivo por tabela.
- `data/dataset_temp.json` é o JSON intermediário removido ao fim de um
  download e uma conversão bem-sucedidos.
- `.venv/` contém o ambiente virtual de Python. `__pycache__/` guarda
  bytecode gerado pelo interpretador.
- A compilação do relatório pode gerar arquivos auxiliares como
  `main.aux`, `main.log` e `main.out`. O PDF compilado da entrega fica em
  `docs/relatorio-parte2.pdf`.
