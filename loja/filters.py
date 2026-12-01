from django import forms
from django.db.models import F
from django.db.models.functions import Lower
from django_filters import rest_framework as filters
from rest_framework.exceptions import ValidationError
from rest_framework.filters import OrderingFilter

from .models import Produto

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


class OrdenacaoProdutos(OrderingFilter):
    def filter_queryset(self, request, queryset, view):
        pedido = request.query_params.get(self.ordering_param, "").strip()
        if not pedido:
            return queryset.order_by("id")

        campo = pedido.removeprefix("-")
        if campo not in view.ordering_fields:
            raise ValidationError({"ordering": "Campo de ordenação inválido."})

        expressao = Lower(campo) if campo in CAMPOS_TEXTO else F(campo)
        if pedido.startswith("-"):
            return queryset.order_by(expressao.desc(), "id")
        return queryset.order_by(expressao.asc(), "id")
