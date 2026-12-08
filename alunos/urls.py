from django.urls import path
from . import views

urlpatterns = [
    path('', views.pesquisar_livros, name='pesquisar_livros'),
    path('compartilhar/', views.compartilhar_livro, name='compartilhar_livro'),
    path('painel-admin/', views.painel_admin, name='painel_admin'),
    path('livros/aprovar/<int:id>/', views.aprovar_livro, name='aprovar_livro'),
    path('livros/novo/', views.cadastrar_livro, name='cadastrar_livro'),
    path('livros/editar/<int:id>/', views.editar_livro, name='editar_livro'),
    path('livros/excluir/<int:id>/', views.excluir_livro, name='excluir_livro'),
    path('livros/importar/', views.importar_dataset, name='importar_dataset'),

    # Autenticação
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('perfil/foto/', views.editar_foto_perfil, name='editar_foto_perfil'),
]