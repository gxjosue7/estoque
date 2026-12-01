from django.db import transaction
from rest_framework import mixins, viewsets
from rest_framework.permissions import IsAuthenticated

from ..historico import registrar
from ..models import Historico, Movimentacao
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

    @transaction.atomic
    def perform_create(self, serializer):
        registrar(self.request.user, Historico.CRIOU, serializer.save())
