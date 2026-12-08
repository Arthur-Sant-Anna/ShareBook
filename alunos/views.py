import csv
import io
import json
from functools import wraps

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from .models import Livro
from .forms import LivroForm, CompartilharLivroUsuarioForm, ImportarDatasetForm


def admin_required(view_func):
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')
        if not request.user.is_staff:
            messages.error(request, "Acesso restrito a administradores.")
            return redirect('pesquisar_livros')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


@login_required(login_url='login')
def pesquisar_livros(request):
    livros = Livro.objects.filter(aprovado=True)

    titulo = request.GET.get('titulo', '').strip()
    autor = request.GET.get('autor', '').strip()
    ano = request.GET.get('ano', '').strip()
    paginas_min = request.GET.get('paginas_min', '').strip()
    paginas_max = request.GET.get('paginas_max', '').strip()

    if titulo:
        livros = livros.filter(titulo__icontains=titulo)
    if autor:
        livros = livros.filter(autor__icontains=autor)
    if ano.isdigit():
        livros = livros.filter(ano=int(ano))
    if paginas_min.isdigit():
        livros = livros.filter(paginas__gte=int(paginas_min))
    if paginas_max.isdigit():
        livros = livros.filter(paginas__lte=int(paginas_max))

    contexto = {
        'livros': livros,
        'filtros': {
            'titulo': titulo,
            'autor': autor,
            'ano': ano,
            'paginas_min': paginas_min,
            'paginas_max': paginas_max,
        },
        'total_encontrados': livros.count(),
    }
    return render(request, 'alunos/pesquisar_livros.html', contexto)


@login_required(login_url='login')
def compartilhar_livro(request):
    if request.method == 'POST':
        form = CompartilharLivroUsuarioForm(request.POST, request.FILES)
        if form.is_valid():
            livro = form.save(commit=False)
            livro.aprovado = False
            livro.enviado_por = request.user
            livro.save()
            messages.success(
                request,
                "Livro enviado com sucesso! Ele ficará disponível para outros usuários assim que um administrador aprovar."
            )
            return redirect('compartilhar_livro')
        messages.error(request, "Verifique os dados e o arquivo selecionado.")
    else:
        form = CompartilharLivroUsuarioForm()

    meus_envios = Livro.objects.filter(enviado_por=request.user).order_by('-id')
    return render(request, 'alunos/compartilhar_livro.html', {
        'form': form,
        'meus_envios': meus_envios,
    })


@admin_required
def painel_admin(request):
    livros_pendentes = Livro.objects.filter(aprovado=False).order_by('-id')
    livros_aprovados = Livro.objects.filter(aprovado=True)
    form_import = ImportarDatasetForm()
    return render(request, 'alunos/painel_admin.html', {
        'livros_pendentes': livros_pendentes,
        'livros': livros_aprovados,
        'form_import': form_import,
    })


@admin_required
def aprovar_livro(request, id):
    if request.method == 'POST':
        livro = get_object_or_404(Livro, pk=id)
        livro.aprovado = True
        livro.save()
        messages.success(request, f'O livro "{livro.titulo}" foi aprovado e já está visível para todos os usuários!')
    return redirect('painel_admin')


@admin_required
def cadastrar_livro(request):
    if request.method == 'POST':
        form = LivroForm(request.POST, request.FILES)
        if form.is_valid():
            livro = form.save(commit=False)
            livro.aprovado = True
            livro.enviado_por = request.user
            livro.save()
            messages.success(request, "Livro cadastrado com sucesso!")
            return redirect('painel_admin')
        messages.error(request, "Verifique os dados informados.")
    else:
        form = LivroForm()
    return render(request, 'alunos/form_livro.html', {'form': form, 'editar': False})


@admin_required
def editar_livro(request, id):
    livro = get_object_or_404(Livro, pk=id)
    if request.method == 'POST':
        form = LivroForm(request.POST, request.FILES, instance=livro)
        if form.is_valid():
            form.save()
            messages.success(request, "Livro atualizado com sucesso!")
            return redirect('painel_admin')
        messages.error(request, "Verifique os dados informados.")
    else:
        form = LivroForm(instance=livro)
    return render(request, 'alunos/form_livro.html', {'form': form, 'editar': True})


@admin_required
def excluir_livro(request, id):
    livro = get_object_or_404(Livro, pk=id)
    if request.method == 'POST':
        if livro.arquivo:
            livro.arquivo.delete(save=False)
        livro.delete()
        messages.success(request, "Livro removido com sucesso.")
        return redirect('painel_admin')
    return render(request, 'alunos/excluir_livro.html', {'livro': livro})


@admin_required
def importar_dataset(request):
    if request.method != 'POST':
        return redirect('painel_admin')

    form = ImportarDatasetForm(request.POST, request.FILES)
    if not form.is_valid():
        messages.error(request, "Selecione um arquivo válido (.csv ou .json).")
        return redirect('painel_admin')

    arquivo = request.FILES['arquivo']
    nome = arquivo.name.lower()

    try:
        conteudo = arquivo.read().decode('utf-8-sig')
        registros = []

        if nome.endswith('.json'):
            dados = json.loads(conteudo)
            if isinstance(dados, dict):
                for valor in dados.values():
                    if isinstance(valor, list):
                        dados = valor
                        break
            registros = dados

        elif nome.endswith('.csv'):
            amostra = conteudo[:2048]
            delimitador = ';' if amostra.count(';') > amostra.count(',') else ','
            leitor = csv.DictReader(io.StringIO(conteudo), delimiter=delimitador)
            registros = list(leitor)

        else:
            messages.error(request, "Formato não suportado. Envie um arquivo .csv ou .json.")
            return redirect('painel_admin')

        importados = 0
        for item in registros:
            item_norm = {str(k).strip().lower(): v for k, v in item.items() if k is not None}

            titulo = str(item_norm.get('titulo') or item_norm.get('title') or '').strip()
            autor = str(item_norm.get('autor') or item_norm.get('author') or '').strip()
            isbn_raw = item_norm.get('isbn')
            isbn = str(isbn_raw).strip() if isbn_raw not in (None, '') else None

            try:
                paginas = int(float(item_norm.get('paginas') or item_norm.get('pages') or 0))
                ano = int(float(item_norm.get('ano') or item_norm.get('year') or 0))
            except (ValueError, TypeError):
                continue

            if not titulo or not autor or paginas <= 0 or ano <= 0:
                continue

            if isbn:
                Livro.objects.update_or_create(
                    isbn=isbn,
                    defaults={
                        'titulo': titulo,
                        'autor': autor,
                        'paginas': paginas,
                        'ano': ano,
                        'aprovado': True,
                    }
                )
            else:
                Livro.objects.get_or_create(
                    titulo=titulo,
                    autor=autor,
                    ano=ano,
                    defaults={'paginas': paginas, 'aprovado': True}
                )
            importados += 1

        messages.success(request, f"{importados} livro(s) importado(s) com sucesso!")
    except Exception as e:
        messages.error(request, f"Erro ao processar o arquivo: {e}")

    return redirect('painel_admin')


def register_view(request):
    if request.method == "POST":
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if not username or not password:
            messages.error(request, "Preencha usuário e senha!")
        elif password != confirm_password:
            messages.error(request, "As senhas não conferem!")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "Este nome de usuário já está em uso!")
        else:
            User.objects.create_user(username=username, password=password)
            messages.success(request, "Conta criada com sucesso! Faça login para continuar.")
            return redirect('login')

    return render(request, 'register.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('painel_admin' if request.user.is_staff else 'pesquisar_livros')

    if request.method == "POST":
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        perfil = request.POST.get('perfil', 'leitor')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            if perfil == 'admin' and not user.is_staff:
                messages.error(request, "Esta conta não possui permissão de Administrador.")
                return render(request, 'login.html')

            login(request, user)
            if perfil == 'admin' and user.is_staff:
                return redirect('painel_admin')
            return redirect('pesquisar_livros')

        messages.error(request, "Usuário ou senha inválidos!")
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')