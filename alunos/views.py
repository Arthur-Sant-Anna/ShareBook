from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required

from .models import Aluno
from .forms import AlunoForm


def index(request):
    return render(request, 'alunos/index.html', {})


def sobre(request):
    return render(request, 'alunos/sobre.html', {'nome_projeto': 'Universidade'})


@login_required(login_url='login')
def listar_alunos(request):
    alunos = Aluno.objects.all()
    return render(request, 'alunos/listar_alunos.html', {'alunos': alunos})


@login_required(login_url='login')
def detalhar_aluno(request, id):
    aluno = Aluno.objects.filter(pk=id).first()
    return render(request, 'alunos/detalhar_aluno.html', {'aluno': aluno})


@login_required(login_url='login')
def cadastrar_aluno(request):
    if request.method == 'POST':
        form = AlunoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Aluno cadastrado com sucesso.")
            return redirect('listar_alunos')
        messages.error(request, "Erro no preenchimento do formulário.")
        return render(request, 'alunos/form_aluno.html', {'form': form})
    form = AlunoForm()
    return render(request, 'alunos/form_aluno.html', {'form': form})


@login_required(login_url='login')
def alterar_aluno(request, id):
    aluno = get_object_or_404(Aluno, pk=id)
    if request.method == 'POST':
        form = AlunoForm(request.POST, instance=aluno)
        if form.is_valid():
            form.save()
            messages.success(request, "Aluno alterado com sucesso.")
            return redirect('listar_alunos')
        messages.error(request, "Erro no preenchimento do formulário.")
        return render(request, 'alunos/form_aluno.html', {'form': form, 'editar': True})
    form = AlunoForm(instance=aluno)
    return render(request, 'alunos/form_aluno.html', {'form': form, 'editar': True})


@login_required(login_url='login')
def excluir_aluno(request, id):
    aluno = get_object_or_404(Aluno, pk=id)
    if request.method == 'POST':
        aluno.delete()
        messages.success(request, "Aluno deletado com sucesso.")
        return redirect('listar_alunos')
    return render(request, 'alunos/excluir_aluno.html', {'aluno': aluno})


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
            messages.success(request, "Usuário criado com sucesso!")
            return redirect('login')

    return render(request, 'register.html')


def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('listar_alunos')
        messages.error(request, "Usuário ou senha inválidos!")
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')