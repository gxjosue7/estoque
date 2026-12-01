from decimal import Decimal

from rest_framework import serializers

from ..models import Produto
from .campos import InteiroEstrito, TextoEstrito


class ProdutoSerializer(serializers.ModelSerializer):
    nome = TextoEstrito(min_length=2, max_length=100)
    marca = TextoEstrito(min_length=2, max_length=50)
    preco = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("0.01"),
        error_messages={
            "required": "O campo é obrigatório.",
            "null": "O campo não pode ser nulo.",
            "invalid": "O campo deve ser numérico.",
            "min_value": "O preço deve ser maior que zero.",
            "max_decimal_places": "O preço deve ter no máximo 2 casas decimais.",
            "max_digits": "O preço excede o limite de 10 dígitos.",
            "max_whole_digits": "O preço excede o limite de 10 dígitos.",
        },
    )
    estoque = InteiroEstrito(
        min_value=0,
        error_messages={"min_value": "O estoque não pode ser negativo."},
    )
    descricao = TextoEstrito(
        required=False, allow_blank=True, allow_null=True, max_length=500
    )
    categoria_nome = serializers.CharField(
        source="categoria.nome", read_only=True, default=None
    )

    class Meta:
        model = Produto
        fields = [
            "id",
            "nome",
            "preco",
            "marca",
            "estoque",
            "descricao",
            "categoria",
            "categoria_nome",
        ]

    def validate_descricao(self, valor):
        return valor or ""
