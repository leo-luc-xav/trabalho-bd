"""Testes de integração com o MySQL carregado. As fixtures sofrem ROLLBACK."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'aplicacao'))
import consultas
import servidor


class Sintonia(unittest.TestCase):
    def setUp(self):
        self.conexao = servidor.conectar()
        self.addCleanup(self.conexao.close)
        self.conexao.begin()
        self.addCleanup(self.conexao.rollback)
        self.cursor = self.conexao.cursor()
        self.addCleanup(self.cursor.close)

    def consulta(self, sql, *valores):
        return list(servidor.executar(self.cursor, sql, *valores)['linhas'])

    def recomendar(self, nomes, **opcoes):
        entrada = {'artista': nomes, **{nome: [str(valor)] for nome, valor in opcoes.items()}}
        return list(servidor.recomendacoes(self.cursor, entrada)['linhas'])

    def fixture(self):
        self.cursor.execute("""INSERT INTO Artist VALUES
            ('qa:a1', 'QA Ária'), ('qa:a2', 'QA Ária'), ('qa:b', 'QA Batuque'), ('qa:c', 'QA Canto')""")
        self.cursor.execute("INSERT INTO Album VALUES ('qa:album', 'Álbum QA')")
        self.cursor.execute("""INSERT INTO Track VALUES
            ('qa:1', 'Um', 60000, 'qa:a1', 'qa:album'),
            ('qa:2', 'Dois', 120000, 'qa:a2', 'qa:album'),
            ('qa:3', 'Três', 30000, 'qa:b', 'qa:album'),
            ('qa:4', 'Quatro', 10000, 'qa:c', 'qa:album')""")
        self.cursor.execute("""INSERT INTO Playlist VALUES
            (4000000000, 'Completa', 10, 0, 1, '2017-01-01'),
            (4000000001, 'Parcial', 20, 1, 2, '2017-02-01'),
            (4000000002, 'Vazia', 0, 0, 0, '2017-03-01')""")
        self.cursor.execute("""INSERT INTO Contains VALUES
            (4000000000, 0, 'qa:1'), (4000000000, 1, 'qa:1'), (4000000000, 2, 'qa:2'),
            (4000000001, 0, 'qa:1'), (4000000001, 1, 'qa:3'), (4000000001, 2, 'qa:4'),
            (4000000001, 3, 'qa:4')""")

    def test_c1_a_c6_e_paridade_com_ranking_original(self):
        artistas = ['Rihanna', 'Drake', 'The Weeknd']
        self.assertTrue(servidor.artistas(self.cursor, {'q': ['Drake']})['linhas'])
        original = self.consulta(consultas.por_artistas(consultas.C2, artistas), *artistas)
        novas = self.recomendar(artistas)
        self.assertEqual([{k: r[k] for k in original[0]} for r in novas], original)
        detalhe = servidor.detalhe(self.cursor, {'artista': artistas}, 123)
        self.assertGreater(len(detalhe['faixas']['linhas']), 0)
        self.assertEqual(detalhe['faixas']['linhas'][0]['num'], 1)
        self.assertIn(('The Weeknd', 0), [(r['artista'], r['faixas_na_playlist'])
                                         for r in detalhe['contribuicao']['linhas']])
        self.assertTrue(detalhe['parecidas']['linhas'])
        self.assertNotIn(123, [r['id'] for r in detalhe['parecidas']['linhas']])
        self.assertTrue(servidor.playlists_do_artista(self.cursor, {'nome': ['Drake']})['linhas'])
        linha = next(r for r in novas if r['id'] == 123)
        self.assertAlmostEqual(float(linha['compatibilidade']), detalhe['compatibilidade']['compatibilidade'])

    def test_compatibilidade_repeticoes_e_vazia(self):
        self.fixture()
        completa, parcial = self.recomendar(['QA Ária'])
        self.assertEqual((completa['faixas_dos_artistas'], completa['total_faixas'],
                          completa['compatibilidade'], completa['duracao_ms'], completa['diversidade']),
                         (3, 3, 100, 240000, 2))
        self.assertEqual(parcial['compatibilidade'], 25)
        detalhe = servidor.detalhe(self.cursor, {'artista': ['QA Ária']}, completa['id'])
        self.assertEqual(detalhe['compatibilidade']['compatibilidade'], 100)
        faixas = detalhe['faixas']['linhas']
        self.assertEqual([f['num'] for f in faixas], [1, 2, 3])
        self.assertEqual(faixas[0]['track_id'], faixas[1]['track_id'])
        self.assertEqual(servidor.detalhe(self.cursor, {'artista': ['QA Ária']}, 4000000002)
                         ['compatibilidade']['compatibilidade'], 0)
        self.assertIsNone(servidor.detalhe(self.cursor, {}, completa['id'])['compatibilidade'])

    def test_filtros_individuais_e_combinados(self):
        self.fixture()
        for filtro, valor, esperado in (
            ('duracao_min', 2, 0), ('duracao_max', 2, 1), ('faixas_min', 4, 1), ('faixas_max', 3, 0),
            ('seguidores_min', 15, 1), ('seguidores_max', 15, 0), ('compatibilidade_min', 100, 0),
            ('tipo', 'colaborativas', 1), ('tipo', 'nao-colaborativas', 0),
        ):
            with self.subTest(filtro=filtro, valor=valor):
                self.assertEqual([r['id'] for r in self.recomendar(['QA Ária'], **{filtro: valor})],
                                 [4000000000 + esperado])
        self.assertEqual([r['id'] for r in self.recomendar(
            ['qa aria', 'QA Batuque'], presenca='todos', duracao_max=2, faixas_min=4,
            seguidores_min=15, tipo='colaborativas', compatibilidade_min=50, ordem='duracao', direcao='asc'
        )], [4000000001])
        self.assertEqual(self.recomendar(['QA Ária', 'QA ausente'], presenca='todos'), [])
        self.assertEqual(self.recomendar(['QA Ária', 'qa aria'], presenca='todos'),
                         self.recomendar(['QA Ária']))
        self.assertEqual(self.recomendar(['QA Ária'], duracao_min=5, seguidores_max=5), [])

    def test_todas_ordenacoes_nas_duas_direcoes_com_filtro(self):
        for criterio, coluna in consultas.ORDENS_RECOMENDACAO.items():
            for direcao in ('asc', 'desc'):
                with self.subTest(criterio=criterio, direcao=direcao):
                    linhas = self.recomendar(['Drake'], ordem=criterio, direcao=direcao, faixas_min=20)
                    self.assertGreater(len(linhas), 24)
                    por_id = sorted(linhas, key=lambda r: r['id'])
                    self.assertEqual(linhas, sorted(por_id, key=lambda r: r[coluna], reverse=direcao == 'desc'))
                    self.assertTrue(all(r['total_faixas'] >= 20 for r in linhas))

    def test_parametros_invalidos(self):
        for opcoes in ({'faixas_min': -1}, {'compatibilidade_min': 101}, {'duracao_min': 'NaN'},
                       {'duracao_min': 2, 'duracao_max': 1}, {'ordem': 'id DESC'},
                       {'direcao': 'x'}, {'presenca': 'ambos'}, {'tipo': '0'}):
            with self.subTest(opcoes=opcoes), self.assertRaises(servidor.ErroAPI):
                self.recomendar(['Drake'], **opcoes)
        with self.assertRaises(servidor.ErroAPI):
            servidor.favoritos(self.cursor, {'id': ['4294967296']})
        with self.assertRaises(servidor.ErroAPI):
            servidor.explorar(self.cursor, {'categoria': ['inexistente']})

    def test_descoberta_sem_duplicacao(self):
        self.fixture()
        dados = servidor.descoberta(self.cursor, {'artista': ['QA Ária', 'QA Batuque']})
        self.assertEqual(list(dados['linhas']), [{'artista': 'QA Canto', 'playlists_compartilhadas': 1}])
        self.assertEqual(servidor.descoberta(self.cursor, {})['linhas'], [])

    def test_todas_categorias_e_lotes(self):
        dados = servidor.explorar(self.cursor, {})['linhas']
        metricas = (
            ('populares', 'p.num_followers', 'DESC', ''),
            ('longas', '(SELECT SUM(t.duration) FROM Contains c JOIN Track t ON c.track_id=t.id WHERE c.playlist_id=p.id)', 'DESC', ''),
            ('diversificadas', '(SELECT COUNT(DISTINCT t.artist_id) FROM Contains c JOIN Track t ON c.track_id=t.id WHERE c.playlist_id=p.id)', 'DESC', ''),
            ('editadas', 'p.num_edits', 'DESC', ''),
            ('recentes', 'p.modified_at', 'DESC', ''),
            ('colaborativas', 'p.num_followers', 'DESC', 'WHERE p.collaborative = TRUE'),
            ('menos-conhecidas', 'p.num_followers', 'ASC', ''),
        )
        for chave, coluna, direcao, filtro in metricas:
            with self.subTest(chave=chave):
                esperado = self.consulta(f'SELECT p.id FROM Playlist p {filtro} ORDER BY {coluna} {direcao}, p.id LIMIT 12')
                inicial = [r['id'] for r in dados if r['categoria'] == chave]
                mais = servidor.explorar(self.cursor, {'categoria': [chave], 'inicio': ['3']})['linhas']
                self.assertEqual(inicial + [r['id'] for r in mais], [r['id'] for r in esperado])

    def test_favoritos_buscam_ids_sem_repeticao(self):
        dados = servidor.favoritos(self.cursor, {'id': ['123', '123', '4294967295']})
        self.assertEqual([r['id'] for r in dados['linhas']], [123])


if __name__ == '__main__':
    unittest.main()
