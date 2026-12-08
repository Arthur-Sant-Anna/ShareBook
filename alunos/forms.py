from django import forms
from .models import Livro


class LivroForm(forms.ModelForm):
    class Meta:
        model = Livro
        fields = ['titulo', 'autor', 'isbn', 'paginas', 'ano']
        widgets = {
            'titulo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Recursão'}),
            'autor': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Blake Crouch'}),
            'isbn': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 9788551005378'}),
            'paginas': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'placeholder': 'Ex: 320'}),
            'ano': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 2020'}),
        }
        labels = {
            'titulo': 'Título do Livro',
            'autor': 'Autor',
            'isbn': 'ISBN',
            'paginas': 'Número de Páginas',
            'ano': 'Ano de Publicação',
        }


class ImportarDatasetForm(forms.Form):
    arquivo = forms.FileField(
        label='Arquivo do Dataset (.csv ou .json)',
        widget=forms.FileInput(attrs={'accept': '.csv,.json', 'class': 'form-control'})
    )