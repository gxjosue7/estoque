from django.contrib import admin

from .models import Categoria, Movimentacao, Produto

admin.site.register(Categoria)
admin.site.register(Produto)
admin.site.register(Movimentacao)
