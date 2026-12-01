from rest_framework import serializers

from ..models import Historico


class HistoricoSerializer(serializers.ModelSerializer):
    usuario = serializers.CharField(source="usuario.username", read_only=True)

    class Meta:
        model = Historico
        fields = ["id", "acao", "entidade", "descricao", "usuario", "criado_em", "revertido_em"]
