from django.contrib import admin
from .models import Aluno

# Register your models here.
# 2. Customizing the Author admin view
@admin.register(Aluno)
class AlunoAdmin(admin.ModelAdmin):
    list_display = ("nome", "matricula", "email")
    search_fields = ("nome", "email")
