from django.db import transaction
from rest_framework import serializers

from ..models import Movimentacao, Produto
from .campos import InteiroEstrito


class MovimentacaoSerializer(serializers.ModelSerializer):
    quantidade = InteiroEstrito(
        min_value=1,
        error_messages={"min_value": "A quantidade deve ser maior que zero."},
    )
    produto_nome = serializers.CharField(source="produto.nome", read_only=True)
    usuario = serializers.CharField(source="usuario.username", read_only=True)

    class Meta:
        model = Movimentacao
        fields = [
            "id",
            "produto",
            "produto_nome",
            "tipo",
            "quantidade",
            "usuario",
            "criado_em",
        ]
        read_only_fields = ["criado_em"]

    def create(self, validated_data):
        with transaction.atomic():
            produto = Produto.objects.select_for_update().get(
                pk=validated_data["produto"].pk
            )
            self._atualizar_estoque(
                produto, validated_data["tipo"], validated_data["quantidade"]
            )
            return Movimentacao.objects.create(
                usuario=self.context["request"].user, **validated_data
            )

    def _atualizar_estoque(self, produto, tipo, quantidade):
        if tipo == Movimentacao.ENTRADA:
            produto.estoque += quantidade
        elif quantidade <= produto.estoque:
            produto.estoque -= quantidade
        else:
            raise serializers.ValidationError(
                {"quantidade": f"Estoque insuficiente (disponível: {produto.estoque})."}
            )
        produto.save(update_fields=["estoque"])
