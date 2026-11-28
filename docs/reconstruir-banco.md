# Como reconstruir o banco do zero

Cria o banco `spotify_mpd` no MySQL e o popula com o recorte do MPD
(`data/dataset.csv`). Pode ser repetido quantas vezes for preciso: o
primeiro passo apaga e recria o banco.

## Pré-requisitos

- MySQL 8.0 com um usuário que possa apagar e criar o banco e carregar dados
- Python 3.10 ou superior
- `data/dataset.csv` presente; se não estiver, gere com
  [o script de download](README.md#como-obter-o-csv)

Sem um MySQL instalado, dá para usar um contêiner Docker:

```bash
docker run -d --name bd-grupo9-mysql \
  -e MYSQL_ROOT_PASSWORD='sua-senha-de-teste' \
  -p 127.0.0.1:3307:3306 mysql:8.0
```

Nesse caso, acrescente `-P 3307` aos comandos `mysql` e execute
`export MYSQL_PORT=3307` antes da carga e da comparação em Python.

## Passos

```bash
# 0. Dependências Python (uma vez)
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 1. Criar o banco e as tabelas (apaga o banco spotify_mpd, se existir)
mysql -h 127.0.0.1 -u root -p < scripts/01_criar_banco.sql

# 2. Gerar um CSV por tabela em data/processados/
python3 scripts/02_preparar_dados.py

# 3. Popular o banco
export MYSQL_USER=root
export MYSQL_PASSWORD='<sua-senha>'
python3 scripts/03_popular_banco.py
```

Variáveis de conexão aceitas pelo passo 3 e seus padrões:
`MYSQL_HOST` (127.0.0.1), `MYSQL_PORT` (3306), `MYSQL_USER` (root),
`MYSQL_PASSWORD` (vazio) e `MYSQL_DATABASE` (spotify_mpd).

Ao final, o passo 3 compara as contagens do banco com as dos arquivos.
O resultado esperado é:

| Tabela | Registros |
|---|---|
| Artist | 9.754 |
| Album | 19.261 |
| Playlist | 1.000 |
| Track | 34.443 |
| Contains | 67.503 |

Uma execução registrada está em
[`docs/evidencias/reconstrucao-banco.txt`](evidencias/reconstrucao-banco.txt).

## Validar o banco populado

```bash
# 4. Integridade e consistência (somente leitura)
mysql -h 127.0.0.1 -u root -p -t < scripts/04_validar_banco.sql

# 5. Comparação registro a registro com data/dataset.csv
python3 scripts/05_comparar_com_dataset.py
```

O passo 4 mostra, para cada verificação, o valor esperado, o obtido e
`OK`/`FALHA`; todas as 37 devem dar `OK`. Os scripts SQL selecionam `spotify_mpd`. O passo 5 usa as mesmas
variáveis de conexão do passo 3 e termina com erro se houver qualquer
divergência. O que cada verificação cobre e o resultado registrado estão
em [`docs/validacao-banco.md`](validacao-banco.md).

## Problemas comuns

| Mensagem | Causa | O que fazer |
|---|---|---|
| `a tabela Artist já tem ... registros` | O banco já foi populado | Repita a partir do passo 1 |
| `data/processados/... não encontrado` | O passo 2 não foi executado | Rode o passo 2 |
| `Access denied for user` | Usuário ou senha incorretos | Confira `MYSQL_USER` e `MYSQL_PASSWORD` |
| `Can't connect to MySQL server` | MySQL parado ou em outra porta | Confira o serviço e `MYSQL_HOST`/`MYSQL_PORT` |

As inserções rodam em uma transação. Uma falha durante as inserções
provoca `ROLLBACK`. A conferência das contagens ocorre após o `COMMIT`.

## Testes automatizados

Os testes de criação e carga **apagam o banco `spotify_mpd`**.
Use uma instância descartável. A configuração padrão dos testes que
usam MySQL espera o contêiner `bd-grupo9-mysql` descrito acima.

```bash
bash scripts/testes/testar_criacao.sh       # restrições do esquema
python3 scripts/testes/testar_preparacao.py # preparação dos dados (não usa o banco)
python3 scripts/02_preparar_dados.py        # arquivos usados no teste de reversão da carga
python3 scripts/testes/testar_carga.py      # criação + preparação + carga, comparando registro a registro
bash scripts/testes/testar_validacao.sh     # validação (passos 4 e 5); exige o banco populado
```

`testar_validacao.sh` não apaga o banco. As alterações nos dados são
desfeitas com `ROLLBACK`; o teste de UNIQUE remove e recria a restrição,
sem alterar os registros.

## Arquivos que não precisam ir para o Git

`data/processados/` (gerado no passo 2) e `.venv/` (passo 0).
