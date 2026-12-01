from rest_framework import mixins, viewsets
from rest_framework.permissions import IsAuthenticated

from ..models import Movimentacao
from ..serializers import MovimentacaoSerializer


class MovimentacaoViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = Movimentacao.objects.select_related("produto", "usuario")
    serializer_class = MovimentacaoSerializer
    permission_classes = [IsAuthenticated]
