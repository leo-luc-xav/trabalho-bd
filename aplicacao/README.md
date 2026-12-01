# Sintonia — Parte 4

O Sintonia recomenda playlists do recorte de 1.000 playlists do **Spotify
Million Playlist Dataset**. O visitante escolhe artistas e o MySQL ordena
as playlists pela quantidade de ocorrências de faixas desses artistas.
Os detalhes exibem as faixas na ordem original, explicam a recomendação
e permitem explorar playlists com artistas ou faixas em comum. Os resultados
incluem compatibilidade percentual, filtros combináveis e sete ordenações.
A busca também sugere novos artistas. É possível explorar o recorte sem
selecionar artistas, salvar favoritos no navegador e exportar faixas em CSV.

Veja o [estado atual da aplicação](ESTADO-ATUAL.md) para consultar as
funcionalidades, o banco e os requisitos da Parte 4.

## Como rodar localmente

Você precisa de **Python 3.10 ou superior**, **Bash**, **MySQL 8.0**
(via Docker ou instalado na máquina) e do arquivo `data/dataset.csv`,
incluído no projeto. Execute os comandos Python com seu usuário, na raiz
do repositório, onde fica `requirements.txt`. O comando `sudo -i` abre
um shell em `/root`, fora do projeto. Se precisar de privilégios para
usar o Docker, prefixe somente os comandos `docker` com `sudo`.

### 1. Preparar o Python

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. Iniciar o MySQL e configurar a conexão

Escolha um dos caminhos abaixo e use o mesmo caminho no passo 3.
No exemplo Docker, o Python se conecta à porta **3307** do computador,
que o Docker encaminha à porta 3306 do contêiner.

#### Opção A — Docker

Na primeira execução, escolha uma senha para o MySQL. Se o contêiner
já existe, informe a senha original dele:

```bash
export MYSQL_HOST=127.0.0.1 MYSQL_PORT=3307 MYSQL_USER=root
export MYSQL_DATABASE=spotify_mpd
read -rsp 'Senha do MySQL do contêiner: ' MYSQL_PASSWORD
echo
export MYSQL_PASSWORD
```

Crie o contêiner apenas na primeira execução:

```bash
docker run -d --name sintonia-mysql \
  -e MYSQL_ROOT_PASSWORD="$MYSQL_PASSWORD" \
  -p 127.0.0.1:3307:3306 mysql:8.0
```

Aguarde a inicialização. Quando o comando abaixo retornar `1`, o MySQL
estará pronto para o próximo passo:

```bash
docker exec sintonia-mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -h 127.0.0.1 -uroot -N -e "SELECT 1"'
```

#### Opção B — MySQL 8.0 instalado na máquina

Inicie o serviço e configure a conexão
com um usuário que possa criar e popular `spotify_mpd`:

```bash
export MYSQL_HOST=127.0.0.1 MYSQL_PORT=3306 MYSQL_USER=root
export MYSQL_DATABASE=spotify_mpd
read -rsp 'Senha do MySQL: ' MYSQL_PASSWORD
echo
export MYSQL_PASSWORD
```

Ajuste `MYSQL_PORT` e `MYSQL_USER` conforme a sua instalação.

### 3. Criar e carregar o banco

Se o banco da Parte 2 já estiver populado, vá para o passo 4.
**O script `01_criar_banco.sql` apaga e recria `spotify_mpd`.**

Crie o banco usando o comando correspondente à sua instalação.

Com Docker:

```bash
docker exec -i sintonia-mysql sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" exec mysql -uroot' < scripts/01_criar_banco.sql
```

Com MySQL instalado:

```bash
mysql -h "$MYSQL_HOST" -P "$MYSQL_PORT" -u "$MYSQL_USER" -p < scripts/01_criar_banco.sql
```

Depois, prepare os dados, carregue as cinco tabelas e confira o conteúdo:

```bash
python scripts/02_preparar_dados.py
python scripts/03_popular_banco.py
python scripts/05_comparar_com_dataset.py
```

A carga deve mostrar **1.000 playlists** e **67.503 ocorrências** em
`Contains`. A comparação deve terminar sem divergências. Se o CSV não
estiver presente, siga as [instruções de recuperação](../docs/README.md#como-obter-o-csv).

### 4. Abrir o Sintonia

No mesmo terminal em que configurou a conexão, execute:

```bash
python aplicacao/servidor.py
```

Abra **<http://127.0.0.1:8000>**. Para conferir se está funcionando,
clique em **Rihanna, Drake e The Weeknd**, depois em **Recomendar playlists**
e abra um resultado. Para usar outra porta HTTP, execute
`python aplicacao/servidor.py --porta 8080` e abra
<http://127.0.0.1:8080>.

### Nas próximas sessões

Se tiver parado o contêiner com `docker stop sintonia-mysql`, inicie-o
com `docker start sintonia-mysql`. Em um novo terminal, ative o ambiente
com `source .venv/bin/activate`, reconfigure as variáveis do passo 2 com
a senha original e execute o passo 4. Para encerrar o servidor web, use
**Ctrl+C**.

| Problema | O que conferir |
|---|---|
| `No module named 'pymysql'` | Ative `.venv` e instale `requirements.txt` novamente. |
| `Can't connect to MySQL server` | Confirme que o MySQL está em execução e que a porta é a mesma de `MYSQL_PORT`. No Docker, o exemplo usa 3307. |
| `Access denied` | Confira a instância, `MYSQL_USER` e `MYSQL_PASSWORD`. Se criou o contêiner com o mapeamento do exemplo, use a porta 3307 e a senha original dele também na carga em Python. |
| `Unknown database 'spotify_mpd'` ou busca sem resultados | Confira se selecionou a instância correta e concluiu o passo 3. |

## Consultas e demonstração

As seis consultas da [Parte 3](Grupo9_Parte3_Overleaf__1_.pdf#page=10)
estão em [consultas.py](consultas.py). Cada seção da interface tem
um controle **Ver SQL**, que exibe a instrução executada e os parâmetros.

| Consulta | Como demonstrar | Resultado |
|---|---|---|
| C1 | Digite `the` no campo de busca. | Artistas cujo nome contém o texto, ordenados pela quantidade de faixas. |
| C2 | Selecione Rihanna, Drake e The Weeknd pela busca ou pelo botão de exemplo e gere as recomendações. | Playlists classificadas por ocorrências de faixas dos artistas escolhidos. |
| C3 | Abra uma recomendação. Para reproduzir o exemplo do relatório, abra `http://127.0.0.1:8000/#playlist/123` na mesma aba, usando a navegação do site ou editando somente o fragmento do endereço. | Faixas em ordem, com posição, artista, álbum, duração e indicação de repetição. |
| C4 | Com os três artistas escolhidos, veja **Por que recomendamos?** na playlist 123. | A junção externa preserva The Weeknd com zero ocorrências. |
| C5 | Clique em Rihanna na tabela de faixas ou no quadro de contribuição. | Painel com as playlists do artista, ordenadas por seguidores. |
| C6 | Em **Playlists parecidas**, abra outro resultado. | Playlists ordenadas por faixas distintas em comum. |

As consultas usam parâmetros vinculados, preservam os agrupamentos e
subconsultas do relatório e incluem critérios de desempate. A C1 trata
`%` e `_` como caracteres literais. A C3 também recupera o ID e a duração
em milissegundos para identificar repetições e somar a duração da playlist.
Uma consulta auxiliar recupera seus metadados. A C2 permanece como base do ranking e recebe métricas e filtros
em uma consulta envoltória. As listas de C2, C5 e C6 são exibidas em lotes
na interface. Explorar solicita ao servidor lotes por categoria.

O algoritmo conta ocorrências na C2 e na C4, inclusive faixas repetidas
em posições diferentes. Na C6, cada faixa compartilhada conta uma vez.
As capas com iniciais representam as playlists do CSV, que fornece
nomes e metadados, e o link copiado abre o detalhe no servidor local.

## Demonstrar as melhorias

1. Na busca, use o exemplo e veja **Descobrir artistas**. Clique no nome
   de uma sugestão para abrir seu painel ou em **Adicionar** para incluí-la.
2. Em **Resultados**, compare a barra relativa de ocorrências com a
   barra percentual. Abra **Filtros avançados**, combine critérios e use
   **Aplicar**. Experimente **Todos os selecionados** e alterne a direção
   de ordenação. **Limpar filtros** preserva o critério de ordenação.
3. Em **Explorar**, veja as sete categorias e carregue outro lote com
   **Mostrar mais**. Seguidores, datas e edições são da coleta do recorte.
4. Favorite uma playlist pelo coração. Abra **Favoritos**, recarregue a
   aba e abra a playlist. No detalhe, use **Exportar CSV**. O arquivo
   usa UTF-8 com BOM, ponto e vírgula e decimal com vírgula. Se o programa
   pedir o separador ao importar, escolha ponto e vírgula.
5. Veja **Ver SQL** para conferir as consultas e os valores vinculados em
   cada tela. O CSV reaproveita a C3 já executada para o detalhe.

Com o banco populado e as variáveis de conexão configuradas, execute os
testes de integração a partir da raiz:

```bash
python scripts/testes/testar_sintonia.py -v
```

Para o roteiro completo, consulte [Melhorias implementadas](MELHORIAS-IMPLEMENTADAS.md).

## Declaração de uso de IA

**Partes 1, 2 e 3.** Foi utilizada inteligência artificial como apoio à
pesquisa de bases de dados para o trabalho, auxiliando na identificação
de conjuntos de dados relacionados a possíveis temas.

**Parte 4.** Foi utilizada inteligência artificial para auxiliar na
implementação do servidor local e da interface, na integração das seis
consultas com o MySQL e na documentação da aplicação.
