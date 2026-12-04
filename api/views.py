from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.authentication import JWTAuthentication
from drf_spectacular.utils import extend_schema

from alunos.models import Aluno, Solicitacao
from .serializers import AlunoSerializer, SolicitacaoSerializer


class AlunoViewSet(viewsets.ModelViewSet):
    queryset = Aluno.objects.all()
    serializer_class = AlunoSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    @extend_schema(
        summary="Retorna as solicitações de um aluno",
        description="Endpoint público que lista todas as solicitações vinculadas ao ID do aluno.",
        responses={200: SolicitacaoSerializer(many=True)}
    )
    @action(detail=True, methods=['get'], permission_classes=[AllowAny])
    def recuperar_solicitacoes(self, request, pk=None):
        solicitacoes = Solicitacao.objects.filter(aluno__id=pk)
        serializer = SolicitacaoSerializer(solicitacoes, many=True)
        return Response({'status': 200, 'result': serializer.data})


class SolicitacaoViewSet(viewsets.ModelViewSet):
    queryset = Solicitacao.objects.all()
    serializer_class = SolicitacaoSerializer

    @action(detail=False, methods=['get'])
    def solicitacao_recente(self, request):
        solicitacao = Solicitacao.objects.order_by('-data').first()
        if not solicitacao:
            return Response(
                {'msg': 'Nenhuma solicitação encontrada.', 'result': None},
                status=status.HTTP_404_NOT_FOUND
            )
        resposta = {
            'id': solicitacao.pk,
            'titulo': solicitacao.titulo,
            'descricao': solicitacao.descricao,
            'data': solicitacao.data,
            'aluno': solicitacao.aluno.nome
        }
        return Response({'msg': 200, 'result': resposta})