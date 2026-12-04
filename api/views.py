from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from alunos.models import Aluno, Solicitacao
from .serializers import AlunoSerializer, SolicitacaoSerializer
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema



class AlunoViewSet(viewsets.ModelViewSet):
    queryset = Aluno.objects.all()
    serializer_class = AlunoSerializer
    # Define que este ViewSet exige um token JWT válido
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]


    @extend_schema(
        summary="Retorna as solicitações de um aluno",
        description="O endpoint não requer autentição.",
        responses={200: str}
    )
    @action(detail=True, methods=['get'])
    def recuperar_solicitacoes(self, request, pk=None):
        solicitacoes = Solicitacao.objects.filter(aluno__id=pk)
        resposta = []
        for s in solicitacoes:
            resposta.append({
                'id': s.pk,
                'titulo': s.titulo,
                'descricao': s.descricao,
                'data': s.data
            })
        return Response({'status': 200, 'result': resposta})
    
class SolicitacaoViewSet(viewsets.ModelViewSet):
    queryset = Solicitacao.objects.all()
    serializer_class = SolicitacaoSerializer

    @action(detail=False, methods=['get'])
    def solicitacao_recente(self, request):
        solicitacao = Solicitacao.objects.all().order_by('-data').first()
        resposta = {
            'id': solicitacao.pk,
            'titulo': solicitacao.titulo,
            'descricao': solicitacao.descricao,
            'data': solicitacao.data,
            'aluno': solicitacao.aluno.nome
        }
        return Response({'msg': 200, 'result': resposta})