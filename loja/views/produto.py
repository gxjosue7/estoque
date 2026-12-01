from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter

from ..filters import OrdenacaoProdutos, ProdutoFilter
from ..models import Produto
from ..serializers import ProdutoSerializer
from .base import CrudSemPatchViewSet


class ProdutoViewSet(CrudSemPatchViewSet):
    queryset = Produto.objects.select_related("categoria")
    serializer_class = ProdutoSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrdenacaoProdutos]
    filterset_class = ProdutoFilter
    search_fields = ["nome", "marca", "descricao"]
    ordering_fields = ["nome", "preco", "marca", "estoque", "descricao"]
