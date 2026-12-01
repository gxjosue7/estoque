from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ..historico import reverter
from ..models import Historico
from ..serializers import HistoricoSerializer


class HistoricoViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Historico.objects.select_related("usuario")
    serializer_class = HistoricoSerializer
    permission_classes = [IsAuthenticated]

    @extend_schema(request=None, responses=HistoricoSerializer)
    @action(detail=True, methods=["post"])
    def reverter(self, request, pk=None):
        registro = reverter(self.get_object().pk, request)
        return Response(self.get_serializer(registro).data)
