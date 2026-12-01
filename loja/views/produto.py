from django_filters.rest_framework import DjangoFilterBackend

from ..filters import ProdutoFilter, buscar_e_ordenar
from ..models import Produto
from ..serializers import ProdutoSerializer
from .base import CrudSemPatchViewSet


class ProdutoViewSet(CrudSemPatchViewSet):
    queryset = Produto.objects.select_related("categoria")
    serializer_class = ProdutoSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_class = ProdutoFilter

    def filter_queryset(self, queryset):
        if self.action != "list":
            return queryset
        filtrados = super().filter_queryset(queryset)
        return buscar_e_ordenar(filtrados, self.request.query_params)
