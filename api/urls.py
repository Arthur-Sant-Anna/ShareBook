from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AlunoViewSet, SolicitacaoViewSet

router = DefaultRouter()
router.register(r'alunos', AlunoViewSet, basename='aluno')
router.register(r'solicitacoes', SolicitacaoViewSet, basename='solicitacao')

urlpatterns = [
    path('', include(router.urls)),
]
