from django.db import models
from django.contrib.auth.models import User


class Perfil(models.Model):
    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='perfil',
    )
    foto = models.FileField(upload_to='perfis/', blank=True, null=True)

    def __str__(self):
        return f"Perfil de {self.usuario.username}"


class Livro(models.Model):
    titulo = models.CharField(max_length=255)
    autor = models.CharField(max_length=255)
    isbn = models.CharField(max_length=20, unique=True, null=True, blank=True)
    paginas = models.PositiveIntegerField()
    ano = models.IntegerField()
    arquivo = models.FileField(upload_to='livros/', null=True, blank=True)
    aprovado = models.BooleanField(default=True)
    enviado_por = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='livros_enviados'
    )

    class Meta:
        db_table = 'livro'
        ordering = ['titulo']

    def __str__(self):
        return f"{self.titulo} - {self.autor} ({self.ano})"