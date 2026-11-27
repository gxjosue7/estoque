"""Filtros, busca e ordenação da listagem de produtos (ordem: filtro -> busca -> ordenação)."""
import re
from decimal import Decimal, InvalidOperation

from django.db.models import Q
from django.db.models.functions import Lower
from rest_framework.exceptions import ValidationError

CAMPOS_ORDENACAO = ["nome", "preco", "marca", "estoque", "descricao"]
CAMPOS_TEXTO = {"nome", "marca", "descricao"}


def _decimal(valor, campo, erros):
    try:
        numero = Decimal(valor)
        if not numero.is_finite():
            raise InvalidOperation
        return numero
    except InvalidOperation:
        erros[campo] = "O valor deve ser numérico."


def _inteiro(valor, campo, erros):
    if not re.fullmatch(r"\d+", valor):
        erros[campo] = "O valor deve ser um número inteiro não negativo."
        return None
    return int(valor)


def aplicar_filtros(qs, params):
    erros = {}

    # --- Filtros ---
    marca = params.get("marca", "").strip()
    if marca:
        qs = qs.filter(marca__iexact=marca)  # exato, sem diferenciar maiúsculas

    categoria = params.get("categoria", "")
    if categoria:
        valor = _inteiro(categoria, "categoria", erros)
        if valor is not None:
            qs = qs.filter(categoria_id=valor)

    for campo, lookup in (("preco_minimo", "preco__gte"), ("preco_maximo", "preco__lte")):
        bruto = params.get(campo, "")
        if bruto != "":
            valor = _decimal(bruto, campo, erros)
            if valor is not None:
                qs = qs.filter(**{lookup: valor})

    for campo, lookup in (("estoque_minimo", "estoque__gte"), ("estoque_maximo", "estoque__lte")):
        bruto = params.get(campo, "")
        if bruto != "":
            valor = _inteiro(bruto, campo, erros)
            if valor is not None:
                qs = qs.filter(**{lookup: valor})

    # --- Busca (nome, marca ou descrição; estoque NÃO participa) ---
    termo = params.get("search", "").strip()
    if termo:
        qs = qs.filter(
            Q(nome__icontains=termo) | Q(marca__icontains=termo) | Q(descricao__icontains=termo)
        )

    # --- Ordenação: nome, preco, marca, estoque, descricao (prefixo "-" = decrescente) ---
    ordem = ["id"]
    ordering = params.get("ordering", "").strip()
    if ordering:
        decrescente = ordering.startswith("-")
        campo = ordering[1:] if decrescente else ordering
        if campo not in CAMPOS_ORDENACAO:
            erros["ordering"] = "Campo de ordenação inválido."
        else:
            expr = Lower(campo) if campo in CAMPOS_TEXTO else campo
            if isinstance(expr, str):
                ordem = [("-" + expr) if decrescente else expr, "id"]
            else:
                ordem = [expr.desc() if decrescente else expr.asc(), "id"]

    if erros:
        raise ValidationError(erros)
    return qs.order_by(*ordem)
