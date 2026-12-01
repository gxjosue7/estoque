from ..models import Categoria
from ..serializers import CategoriaSerializer
from .base import CrudSemPatchViewSet


class CategoriaViewSet(CrudSemPatchViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
