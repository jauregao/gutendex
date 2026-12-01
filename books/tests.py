import os
import shutil
import tempfile

from django.test import SimpleTestCase, override_settings


class BookHtmlTests(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.pasta = tempfile.mkdtemp()
        with open(os.path.join(cls.pasta, 'en_1342.html'), 'w', encoding='utf-8') as f:
            f.write('<html>en 1342</html>')
        with open(os.path.join(cls.pasta, 'pt_100.html'), 'w', encoding='utf-8') as f:
            f.write('<html>pt 100</html>')
        cls.override = override_settings(BOOKS_HTML_DIR=cls.pasta)
        cls.override.enable()

    @classmethod
    def tearDownClass(cls):
        cls.override.disable()
        shutil.rmtree(cls.pasta, ignore_errors=True)
        super().tearDownClass()

    def test_serve_livro_em_ingles(self):
        resposta = self.client.get('/books/1342/html/')
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta['Content-Type'], 'text/html; charset=utf-8')
        self.assertEqual(b''.join(resposta.streaming_content), b'<html>en 1342</html>')

    def test_serve_livro_em_portugues(self):
        resposta = self.client.get('/books/100/html/')
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(b''.join(resposta.streaming_content), b'<html>pt 100</html>')

    def test_permite_iframe_de_outra_origem(self):
        resposta = self.client.get('/books/1342/html/')
        self.assertNotIn('X-Frame-Options', resposta)

    def test_livro_publicado_redireciona_para_pages(self):
        # 84 está na lista de ids publicados e não existe na pasta de teste
        resposta = self.client.get('/books/84/html/')
        self.assertEqual(resposta.status_code, 302)
        self.assertEqual(resposta['Location'], 'https://jauregao.github.io/html-livros/84.html')

    def test_livro_sem_html_retorna_404(self):
        self.assertEqual(self.client.get('/books/999999/html/').status_code, 404)

    def test_id_invalido_retorna_404(self):
        self.assertEqual(self.client.get('/books/abc/html/').status_code, 404)
