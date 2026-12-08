from rest_framework import serializers
from alunos.models import Livro


class LivroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Livro
        fields = ['id', 'titulo', 'autor', 'isbn', 'paginas', 'ano']