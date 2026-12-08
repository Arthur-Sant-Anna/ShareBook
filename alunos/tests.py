import tempfile
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.files.storage import FileSystemStorage
from django.urls import reverse
from django.test import TestCase

from alunos.models import Livro, Perfil


class FotoPerfilTests(TestCase):
    def test_upload_exibe_avatar_pela_rota_de_perfil(self):
        with tempfile.TemporaryDirectory() as media_root:
            storage = FileSystemStorage(location=media_root)
            with patch.object(Perfil._meta.get_field('foto'), 'storage', storage):
                usuario = User.objects.create_user(username='leitor', password='senha-teste')
                self.client.force_login(usuario)

                resposta = self.client.post(
                    reverse('editar_foto_perfil'),
                    {
                        'foto': SimpleUploadedFile(
                            'avatar.png',
                            b'conteudo-da-imagem',
                            content_type='image/png',
                        ),
                    },
                    HTTP_REFERER='/alunos/',
                )

                self.assertRedirects(resposta, '/alunos/')
                perfil = usuario.perfil
                self.assertTrue(perfil.foto.name)

                nome_foto_anterior = perfil.foto.name
                resposta = self.client.post(
                    reverse('editar_foto_perfil'),
                    {
                        'foto': SimpleUploadedFile(
                            'nova-foto.webp',
                            b'conteudo-da-nova-imagem',
                            content_type='image/webp',
                        ),
                    },
                    HTTP_REFERER='/alunos/',
                )
                self.assertRedirects(resposta, '/alunos/')
                perfil.refresh_from_db()
                self.assertNotEqual(perfil.foto.name, nome_foto_anterior)
                self.assertTrue(perfil.foto.storage.exists(perfil.foto.name))

                pagina = self.client.get('/alunos/')
                self.assertContains(
                    pagina,
                    f'src="{reverse("editar_foto_perfil")}?v={perfil.foto.name}"',
                )
                self.assertTrue(perfil.foto.storage.exists(perfil.foto.name))
                resposta_foto = self.client.get(reverse('editar_foto_perfil'))
                self.assertEqual(resposta_foto.status_code, 200)
                try:
                    self.assertEqual(resposta_foto['Content-Type'], 'image/webp')
                    self.assertEqual(
                        b''.join(resposta_foto.streaming_content),
                        b'conteudo-da-nova-imagem',
                    )
                finally:
                    resposta_foto.close()

    def test_usuario_pode_enviar_livro_para_aprovacao(self):
        usuario = User.objects.create_user(username='leitor', password='senha-teste')
        self.client.force_login(usuario)

        resposta = self.client.post(reverse('compartilhar_livro'), {
            'titulo': 'Livro de teste',
            'autor': 'Autora de teste',
            'isbn': '',
            'paginas': 100,
            'ano': 2024,
        })

        livro = Livro.objects.get(titulo='Livro de teste')
        self.assertRedirects(resposta, reverse('compartilhar_livro'))
        self.assertFalse(livro.aprovado)
        self.assertEqual(livro.enviado_por, usuario)

    def test_admin_pode_aprovar_livro_pendente(self):
        admin = User.objects.create_superuser(username='admin', password='senha-teste')
        livro = Livro.objects.create(
            titulo='Livro pendente',
            autor='Autora de teste',
            paginas=100,
            ano=2024,
            aprovado=False,
        )
        self.client.force_login(admin)

        resposta = self.client.post(reverse('aprovar_livro', args=[livro.pk]))

        livro.refresh_from_db()
        self.assertRedirects(resposta, reverse('painel_admin'))
        self.assertTrue(livro.aprovado)


class LoginRedirectionTests(TestCase):
    def test_leitor_e_redirecionado_automaticamente_para_pesquisa(self):
        User.objects.create_user(username='leitor', password='senha-teste')

        resposta = self.client.post(reverse('login'), {
            'username': 'leitor',
            'password': 'senha-teste',
            'perfil': 'admin',
        })

        self.assertRedirects(resposta, reverse('pesquisar_livros'))

    def test_administrador_e_redirecionado_automaticamente_para_painel(self):
        User.objects.create_superuser(username='admin', password='senha-teste')

        resposta = self.client.post(reverse('login'), {
            'username': 'admin',
            'password': 'senha-teste',
            'perfil': 'leitor',
        })

        self.assertRedirects(resposta, reverse('painel_admin'))
