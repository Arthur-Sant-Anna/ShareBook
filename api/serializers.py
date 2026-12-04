from rest_framework import serializers
from alunos.models import Aluno, Solicitacao

class AlunoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Aluno
        fields = ['id', 'nome', 'email', 'matricula']


class SolicitacaoSerializer(serializers.ModelSerializer):

    aluno = AlunoSerializer()

    class Meta:
        model = Solicitacao
        fields = ['id', 'titulo', 'descricao', 'data', 'aluno']