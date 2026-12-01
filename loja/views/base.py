from django.db import transaction
from rest_framework import viewsets

from ..historico import foto, foto_para_exclusao, registrar
from ..models import Historico


class CrudSemPatchViewSet(viewsets.ModelViewSet):
    http_method_names = ["get", "post", "put", "delete", "head", "options"]

    @transaction.atomic
    def perform_create(self, serializer):
        obj = serializer.save()
        registrar(self.request.user, Historico.CRIOU, obj, depois=foto(obj))

    @transaction.atomic
    def perform_update(self, serializer):
        antes = foto(serializer.instance)
        obj = serializer.save()
        depois = foto(obj)
        if antes != depois:
            registrar(self.request.user, Historico.EDITOU, obj, antes, depois)

    @transaction.atomic
    def perform_destroy(self, instance):
        antes = foto_para_exclusao(instance)
        registrar(self.request.user, Historico.EXCLUIU, instance, antes=antes)
        instance.delete()
