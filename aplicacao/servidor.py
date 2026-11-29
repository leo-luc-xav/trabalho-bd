"""Servidor local do Sintonia. Execute com python3 aplicacao/servidor.py."""

import argparse
from datetime import date
from decimal import Decimal
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import logging
import os
from pathlib import Path
import re
from urllib.parse import parse_qs, urlsplit

import pymysql

import consultas


PASTA = Path(__file__).resolve().parent
ARQUIVOS = {
    '/': ('sintonia.html', 'text/html'),
    '/sintonia.html': ('sintonia.html', 'text/html'),
    '/sintonia.css': ('sintonia.css', 'text/css'),
    '/sintonia.js': ('sintonia.js', 'text/javascript'),
}
MAX_ARTISTAS = 20
MAX_ID = 2**32 - 1
MAX_FAVORITOS = 1000


class ErroAPI(Exception):
    def __init__(self, status, mensagem):
        super().__init__(mensagem)
        self.status = status


def conectar():
    return pymysql.connect(
        host=os.environ.get('MYSQL_HOST', '127.0.0.1'),
        port=int(os.environ.get('MYSQL_PORT', '3306')),
        user=os.environ.get('MYSQL_USER', 'root'),
        password=os.environ.get('MYSQL_PASSWORD', ''),
        database=os.environ.get('MYSQL_DATABASE', 'spotify_mpd'),
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
        connect_timeout=5,
        read_timeout=15,
    )


def nomes(entrada, chave):
    valores = list(dict.fromkeys(entrada.get(chave, [])))
    if len(valores) > MAX_ARTISTAS or any(
        not valor.strip() or len(valor) > 255 for valor in valores
    ):
        raise ErroAPI(HTTPStatus.BAD_REQUEST, 'Seleção de artistas inválida.')
    return valores


def parametro(entrada, chave):
    valores = nomes(entrada, chave)
    if len(valores) != 1:
        raise ErroAPI(HTTPStatus.BAD_REQUEST, 'Informe um valor para a busca.')
    return valores[0]


def executar(cursor, sql, *parametros):
    cursor.execute(sql, parametros)
    return {'linhas': cursor.fetchall(), 'sql': sql, 'parametros': parametros}


def artistas(cursor, entrada):
    termo = parametro(entrada, 'q').strip()
    return executar(cursor, consultas.C1, consultas.pesquisar(termo))


def recomendacoes(cursor, entrada):
    escolhidos = nomes(entrada, 'artista')
    if not escolhidos:
        raise ErroAPI(HTTPStatus.BAD_REQUEST, 'Escolha pelo menos um artista.')
    filtros = []
    parametros = list(escolhidos)
    for campo, coluna, decimal in (
        ('duracao', 'duracao_ms', True),
        ('faixas', 'total_faixas', False),
        ('seguidores', 'num_followers', False),
    ):
        minimo = numero(entrada, campo + '_min', decimal=decimal)
        maximo = numero(entrada, campo + '_max', decimal=decimal)
        if minimo is not None and maximo is not None and minimo > maximo:
            raise ErroAPI(HTTPStatus.BAD_REQUEST, f'O mínimo de {campo} supera o máximo.')
        for valor, operador in ((minimo, '>='), (maximo, '<=')):
            if valor is not None:
                filtros.append(f'r.{coluna} {operador} %s')
                parametros.append(valor * 60000 if decimal else valor)
    compatibilidade = numero(entrada, 'compatibilidade_min', limite=100, decimal=True)
    if compatibilidade is not None:
        filtros.append('r.compatibilidade >= %s')
        parametros.append(compatibilidade)
    tipo = opcao(entrada, 'tipo', ('todas', 'colaborativas', 'nao-colaborativas'), 'todas')
    if tipo != 'todas':
        filtros.append('r.collaborative = %s')
        parametros.append(int(tipo == 'colaborativas'))
    if opcao(entrada, 'presenca', ('algum', 'todos'), 'algum') == 'todos':
        nomes_sql = ' UNION ALL '.join(
            ['SELECT CAST(%s AS CHAR CHARACTER SET utf8mb4) COLLATE utf8mb4_0900_ai_ci AS nome']
            * len(escolhidos)
        )
        filtros.append(consultas.TODOS_ARTISTAS.format(nomes=nomes_sql))
        parametros.extend(escolhidos)
    ordem = opcao(entrada, 'ordem', consultas.ORDENS_RECOMENDACAO, 'ocorrencias')
    direcao = opcao(entrada, 'direcao', ('asc', 'desc'), 'desc').upper()
    c2 = consultas.por_artistas(consultas.C2, escolhidos)
    sql = consultas.RECOMENDACOES.format(c2=c2, metricas=consultas.METRICAS)
    if filtros:
        sql += '\nWHERE ' + '\n  AND '.join(filtros)
    sql += f'\nORDER BY r.{consultas.ORDENS_RECOMENDACAO[ordem]} {direcao}, r.id ASC'
    return executar(cursor, sql, *parametros)


def opcao(entrada, chave, opcoes, padrao):
    valor = entrada.get(chave, [padrao])
    if len(valor) != 1 or valor[0] not in opcoes:
        raise ErroAPI(HTTPStatus.BAD_REQUEST, f'Opção inválida para {chave}.')
    return valor[0]


def numero(entrada, chave, *, limite=MAX_ID, decimal=False, padrao=None):
    if chave not in entrada:
        return padrao
    valores = entrada[chave]
    formato = r'[0-9]{1,10}(\.[0-9]{1,6})?' if decimal else r'[0-9]{1,10}'
    if len(valores) == 1 and re.fullmatch(formato, valores[0]):
        valor = Decimal(valores[0]) if decimal else int(valores[0])
        if valor <= limite:
            return valor
    raise ErroAPI(HTTPStatus.BAD_REQUEST, f'Valor inválido para {chave}.')


def descoberta(cursor, entrada):
    escolhidos = nomes(entrada, 'artista')
    if not escolhidos:
        return {'linhas': []}
    sql = consultas.por_artistas(consultas.DESCOBERTA, escolhidos)
    return executar(cursor, sql, *escolhidos, *escolhidos, 12)


def explorar(cursor, entrada):
    categoria = opcao(entrada, 'categoria', ('todas', *consultas.CATEGORIAS), 'todas')
    inicio = numero(entrada, 'inicio', padrao=0)
    if categoria == 'todas' and inicio:
        raise ErroAPI(HTTPStatus.BAD_REQUEST, 'Informe uma categoria para carregar mais.')
    categorias = tuple(consultas.CATEGORIAS) if categoria == 'todas' else (categoria,)
    tamanho = 3 if categoria == 'todas' else 9
    return executar(cursor, consultas.explorar(categorias), *categorias, inicio, inicio + tamanho)


def favoritos(cursor, entrada):
    valores = entrada.get('id', [])
    if len(valores) > MAX_FAVORITOS:
        raise ErroAPI(HTTPStatus.BAD_REQUEST, 'Quantidade de favoritos inválida.')
    ids = list(dict.fromkeys(numero({'id': [valor]}, 'id') for valor in valores))
    if not ids:
        return {'linhas': []}
    sql = consultas.FAVORITOS.format(ids=', '.join(['%s'] * len(ids)))
    return executar(cursor, sql, *ids)


def playlists_do_artista(cursor, entrada):
    return executar(cursor, consultas.C5, parametro(entrada, 'nome'))


def detalhe(cursor, entrada, playlist_id):
    escolhidos = nomes(entrada, 'artista')
    metadados = executar(cursor, consultas.PLAYLIST, playlist_id)
    if not metadados['linhas']:
        raise ErroAPI(HTTPStatus.NOT_FOUND, 'Playlist não encontrada.')

    faixas = executar(cursor, consultas.C3, playlist_id)
    contribuicao = None
    compatibilidade = None
    if escolhidos:
        sql = consultas.por_artistas(consultas.C4, escolhidos)
        contribuicao = executar(cursor, sql, playlist_id, *escolhidos)
        total = len(faixas['linhas'])
        ocorrencias = sum(linha['faixas_na_playlist'] for linha in contribuicao['linhas'])
        compatibilidade = {
            'faixas_dos_artistas': ocorrencias,
            'compatibilidade': 100 * ocorrencias / total if total else 0,
        }

    return {
        'playlist': metadados['linhas'][0],
        'metadados': metadados,
        'faixas': faixas,
        'contribuicao': contribuicao,
        'compatibilidade': compatibilidade,
        'parecidas': executar(cursor, consultas.C6, playlist_id, playlist_id),
    }


ROTAS_API = {
    '/api/artistas': artistas,
    '/api/recomendacoes': recomendacoes,
    '/api/descoberta': descoberta,
    '/api/explorar': explorar,
    '/api/favoritos': favoritos,
    '/api/playlists-do-artista': playlists_do_artista,
}


def para_json(valor):
    if isinstance(valor, date):
        return valor.isoformat()
    if isinstance(valor, Decimal):
        return float(valor)
    raise TypeError(f'Tipo não serializável: {type(valor).__name__}')


class ServidorSintonia(BaseHTTPRequestHandler):
    def responder(self, status, tipo, corpo):
        self.send_response(status)
        self.send_header('Content-Type', f'{tipo}; charset=utf-8')
        self.send_header('Content-Length', str(len(corpo)))
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(corpo)

    def json(self, status, dados):
        corpo = json.dumps(dados, ensure_ascii=False, default=para_json).encode('utf-8')
        self.responder(status, 'application/json', corpo)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path in ARQUIVOS:
            nome, tipo = ARQUIVOS[url.path]
            self.responder(HTTPStatus.OK, tipo, (PASTA / nome).read_bytes())
            return

        try:
            funcao = ROTAS_API.get(url.path)
            argumentos = ()
            playlist = re.fullmatch(r'/api/playlists/([0-9]{1,10})', url.path)
            if playlist:
                funcao = detalhe
                argumentos = (int(playlist[1]),)
            if funcao is None:
                raise ErroAPI(HTTPStatus.NOT_FOUND, 'Página não encontrada.')
            try:
                limite = MAX_FAVORITOS if funcao is favoritos else MAX_ARTISTAS + 11
                entrada = parse_qs(url.query, keep_blank_values=True, max_num_fields=limite)
            except ValueError as erro:
                raise ErroAPI(HTTPStatus.BAD_REQUEST, 'Parâmetros demais.') from erro
            with conectar() as conexao, conexao.cursor() as cursor:
                dados = funcao(cursor, entrada, *argumentos)
        except ErroAPI as erro:
            self.json(erro.status, {'erro': str(erro)})
        except (pymysql.MySQLError, OSError, ValueError):
            logging.exception('Falha ao consultar o banco de dados')
            self.json(HTTPStatus.SERVICE_UNAVAILABLE, {
                'erro': 'Não foi possível consultar o banco. Confira a conexão e a carga da Parte 2.',
            })
        else:
            self.json(HTTPStatus.OK, dados)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--porta', type=int, default=8000)
    argumentos = parser.parse_args()
    with ThreadingHTTPServer(('127.0.0.1', argumentos.porta), ServidorSintonia) as servidor:
        print(f'Sintonia disponível em http://127.0.0.1:{servidor.server_port}', flush=True)
        try:
            servidor.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
