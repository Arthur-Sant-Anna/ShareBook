from django.db import models


class Livro(models.Model):
    titulo = models.CharField(max_length=255)
    autor = models.CharField(max_length=255)
    isbn = models.CharField(max_length=20, unique=True, null=True, blank=True)
    paginas = models.PositiveIntegerField()
    ano = models.IntegerField()

    class Meta:
        db_table = 'livro'
        ordering = ['titulo']

    def __str__(self):
        return f"{self.titulo} - {self.autor} ({self.ano})"