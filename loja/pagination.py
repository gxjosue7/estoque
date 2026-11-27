import math
import re

from rest_framework.exceptions import ValidationError
from rest_framework.pagination import BasePagination
from rest_framework.response import Response


class PaginacaoPadrao(BasePagination):
    """page (padrão 1), page_size (padrão 10, máx. 100).
    Resposta: {page, page_size, total_pages, results}."""

    tamanho_padrao = 10
    tamanho_maximo = 100

    def _inteiro_positivo(self, valor, campo, padrao):
        if valor is None or valor == "":
            return padrao
        if not re.fullmatch(r"\d+", valor) or int(valor) < 1:
            raise ValidationError({campo: "O valor deve ser um número inteiro positivo."})
        return int(valor)

    def paginate_queryset(self, queryset, request, view=None):
        self.page = self._inteiro_positivo(request.query_params.get("page"), "page", 1)
        self.page_size = self._inteiro_positivo(
            request.query_params.get("page_size"), "page_size", self.tamanho_padrao
        )
        if self.page_size > self.tamanho_maximo:
            raise ValidationError({"page_size": f"O valor máximo é {self.tamanho_maximo}."})

        total = queryset.count()
        self.total_pages = math.ceil(total / self.page_size)
        inicio = (self.page - 1) * self.page_size
        return list(queryset[inicio : inicio + self.page_size])  # além do limite => lista vazia

    def get_paginated_response(self, data):
        return Response(
            {
                "page": self.page,
                "page_size": self.page_size,
                "total_pages": self.total_pages,
                "results": data,
            }
        )
