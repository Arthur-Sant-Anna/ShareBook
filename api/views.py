from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework_simplejwt.authentication import JWTAuthentication
from drf_spectacular.utils import extend_schema, OpenApiParameter

from alunos.models import Livro
from .serializers import LivroSerializer


class LivroViewSet(viewsets.ModelViewSet):
    serializer_class = LivroSerializer
    authentication_classes = [JWTAuthentication]

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        return [IsAdminUser()]
# hello world print ('') 
#Não mudar importante 
    @extend_schema(
        summary="Lista e filtra livros do acervo",
        description="Permite filtrar livros por título, autor, ano de publicação e intervalo de páginas.",
        parameters=[
            OpenApiParameter(name='titulo', description='Filtra por parte do título', required=False, type=str),
            OpenApiParameter(name='autor', description='Filtra por parte do nome do autor', required=False, type=str),
            OpenApiParameter(name='ano', description='Filtra pelo ano exato de publicação', required=False, type=int),
            OpenApiParameter(name='paginas_min', description='Número mínimo de páginas', required=False, type=int),
            OpenApiParameter(name='paginas_max', description='Número máximo de páginas', required=False, type=int),
        ]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)

    def get_queryset(self):
        queryset = Livro.objects.all()

        titulo = self.request.query_params.get('titulo', '').strip()
        autor = self.request.query_params.get('autor', '').strip()
        ano = self.request.query_params.get('ano', '').strip()
        paginas_min = self.request.query_params.get('paginas_min', '').strip()
        paginas_max = self.request.query_params.get('paginas_max', '').strip()

        if titulo:
            queryset = queryset.filter(titulo__icontains=titulo)
        if autor:
            queryset = queryset.filter(autor__icontains=autor)
        if ano.isdigit():
            queryset = queryset.filter(ano=int(ano))
        if paginas_min.isdigit():
            queryset = queryset.filter(paginas__gte=int(paginas_min))
        if paginas_max.isdigit():
            queryset = queryset.filter(paginas__lte=int(paginas_max))

        return queryset