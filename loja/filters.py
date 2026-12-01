from django import forms
from django.db.models import F, Q
from django.db.models.functions import Lower
from django_filters import rest_framework as filters
from rest_framework.exceptions import ValidationError

from .models import Produto

CAMPOS_ORDENACAO = ["nome", "preco", "marca", "estoque", "descricao"]
CAMPOS_TEXTO = ["nome", "marca", "descricao"]


class FiltroInteiro(filters.NumberFilter):
    field_class = forms.IntegerField


class ProdutoFilter(filters.FilterSet):
    marca = filters.CharFilter(lookup_expr="iexact")
    categoria = FiltroInteiro(field_name="categoria_id", min_value=0)
    preco_minimo = filters.NumberFilter(field_name="preco", lookup_expr="gte")
    preco_maximo = filters.NumberFilter(field_name="preco", lookup_expr="lte")
    estoque_minimo = FiltroInteiro(
        field_name="estoque", lookup_expr="gte", min_value=0
    )
    estoque_maximo = FiltroInteiro(
        field_name="estoque", lookup_expr="lte", min_value=0
    )

    class Meta:
        model = Produto
        fields = []


def buscar_e_ordenar(produtos, parametros):
    termo = parametros.get("search", "").strip()
    if termo:
        produtos = produtos.filter(
            Q(nome__icontains=termo)
            | Q(marca__icontains=termo)
            | Q(descricao__icontains=termo)
        )

    ordering = parametros.get("ordering", "").strip()
    if not ordering:
        return produtos.order_by("id")

    campo = ordering.removeprefix("-")
    if campo not in CAMPOS_ORDENACAO:
        raise ValidationError({"ordering": "Campo de ordenação inválido."})

    expressao = Lower(campo) if campo in CAMPOS_TEXTO else F(campo)
    if ordering.startswith("-"):
        return produtos.order_by(expressao.desc(), "id")
    return produtos.order_by(expressao.asc(), "id")
