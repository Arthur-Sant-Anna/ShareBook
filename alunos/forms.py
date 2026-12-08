from pathlib import Path

from django import forms

from .models import Livro, Perfil


class PerfilForm(forms.ModelForm):
    class Meta:
        model = Perfil
        fields = ['foto']
        widgets = {
            'foto': forms.FileInput(attrs={
                'accept': 'image/png,image/jpeg,image/webp',
                'class': 'form-control',
            }),
        }
        labels = {
            'foto': 'Foto do perfil',
        }

    def clean_foto(self):
        foto = self.cleaned_data.get('foto')
        if not foto:
            return foto

        tipos_permitidos = ('image/jpeg', 'image/png', 'image/webp')
        if getattr(foto, 'content_type', None) not in tipos_permitidos:
            raise forms.ValidationError('Envie uma imagem JPG, PNG ou WebP.')
        if Path(foto.name).suffix.lower() not in ('.jpg', '.jpeg', '.png', '.webp'):
            raise forms.ValidationError('Use uma extensão JPG, PNG ou WebP.')
        if foto.size > 5 * 1024 * 1024:
            raise forms.ValidationError('A imagem deve ter no máximo 5 MB.')
        return foto


class LivroForm(forms.ModelForm):
    class Meta:
        model = Livro
        fields = ['titulo', 'autor', 'isbn', 'paginas', 'ano', 'arquivo']
        widgets = {
            'titulo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Recursão'}),
            'autor': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Blake Crouch'}),
            'isbn': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 9788551005378'}),
            'paginas': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'placeholder': 'Ex: 320'}),
            'ano': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 2020'}),
            'arquivo': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.epub,.mobi,.txt,.zip'}),
        }
        labels = {
            'titulo': 'Título do Livro',
            'autor': 'Autor',
            'isbn': 'ISBN (Opcional)',
            'paginas': 'Número de Páginas',
            'ano': 'Ano de Publicação',
            'arquivo': 'Arquivo do Livro (Opcional - PDF, EPUB, etc.)',
        }


class CompartilharLivroUsuarioForm(LivroForm):
    pass


class ImportarDatasetForm(forms.Form):
    arquivo = forms.FileField(
        label='Arquivo do Dataset (.csv ou .json)',
        widget=forms.FileInput(attrs={'accept': '.csv,.json', 'class': 'form-control'})
    )