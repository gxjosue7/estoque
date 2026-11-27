from decimal import Decimal

from django.contrib.auth.models import User
from django.db import transaction
from rest_framework import serializers

from .models import Categoria, Movimentacao, Produto


class InteiroEstrito(serializers.IntegerField):
    """Aceita apenas inteiros JSON (rejeita string, float e booleano)."""

    default_error_messages = {
        "required": "O campo é obrigatório.",
        "null": "O campo não pode ser nulo.",
        "invalid": "O campo deve ser um número inteiro.",
        "min_value": "O valor deve ser maior ou igual a {min_value}.",
    }

    def to_internal_value(self, data):
        if isinstance(data, bool) or not isinstance(data, int):
            self.fail("invalid")
        return super().to_internal_value(data)


class TextoEstrito(serializers.CharField):
    """Aceita apenas strings JSON (rejeita número, booleano, lista...)."""

    default_error_messages = {
        "required": "O campo é obrigatório.",
        "null": "O campo não pode ser nulo.",
        "blank": "O campo não pode ser vazio.",
        "invalid": "O campo deve ser uma string.",
        "min_length": "O campo deve ter no mínimo {min_length} caracteres.",
        "max_length": "O campo deve ter no máximo {max_length} caracteres.",
    }

    def to_internal_value(self, data):
        if not isinstance(data, str):
            self.fail("invalid")
        return super().to_internal_value(data)


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ["id", "nome"]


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
    estoque = InteiroEstrito(min_value=0, error_messages={"min_value": "O estoque não pode ser negativo."})
    descricao = TextoEstrito(
        required=False, allow_blank=True, allow_null=True, max_length=500
    )
    categoria_nome = serializers.CharField(source="categoria.nome", read_only=True, default=None)

    class Meta:
        model = Produto
        fields = ["id", "nome", "preco", "marca", "estoque", "descricao", "categoria", "categoria_nome"]

    def validate_descricao(self, valor):
        return valor or ""


class MovimentacaoSerializer(serializers.ModelSerializer):
    quantidade = InteiroEstrito(min_value=1, error_messages={"min_value": "A quantidade deve ser maior que zero."})
    produto_nome = serializers.CharField(source="produto.nome", read_only=True)
    usuario = serializers.CharField(source="usuario.username", read_only=True)

    class Meta:
        model = Movimentacao
        fields = ["id", "produto", "produto_nome", "tipo", "quantidade", "usuario", "criado_em"]
        read_only_fields = ["criado_em"]

    def create(self, validated_data):
        usuario = self.context["request"].user
        with transaction.atomic():
            produto = Produto.objects.select_for_update().get(pk=validated_data["produto"].pk)
            qtd = validated_data["quantidade"]
            if validated_data["tipo"] == Movimentacao.SAIDA:
                if qtd > produto.estoque:
                    raise serializers.ValidationError(
                        {"quantidade": f"Estoque insuficiente (disponível: {produto.estoque})."}
                    )
                produto.estoque -= qtd
            else:
                produto.estoque += qtd
            produto.save(update_fields=["estoque"])
            return Movimentacao.objects.create(usuario=usuario, **validated_data)


class RegistroSerializer(serializers.Serializer):
    username = serializers.CharField(min_length=3, max_length=150)
    password = serializers.CharField(min_length=6, max_length=128, write_only=True)

    def validate_username(self, valor):
        if User.objects.filter(username__iexact=valor).exists():
            raise serializers.ValidationError("Este nome de usuário já está em uso.")
        return valor

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
