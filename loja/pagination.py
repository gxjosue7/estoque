import math
import re

from rest_framework.exceptions import ValidationError
from rest_framework.pagination import BasePagination
from rest_framework.response import Response


class PaginacaoPadrao(BasePagination):
    tamanho_padrao = 10
    tamanho_maximo = 100

    def paginate_queryset(self, queryset, request, view=None):
        self.page = self._inteiro_positivo(request, "page", 1)
        self.page_size = self._inteiro_positivo(
            request, "page_size", self.tamanho_padrao
        )
        if self.page_size > self.tamanho_maximo:
            raise ValidationError(
                {"page_size": f"O valor máximo é {self.tamanho_maximo}."}
            )

        self.total_pages = math.ceil(queryset.count() / self.page_size)
        inicio = (self.page - 1) * self.page_size
        return list(queryset[inicio : inicio + self.page_size])

    def get_paginated_response(self, data):
        return Response(
            {
                "page": self.page,
                "page_size": self.page_size,
                "total_pages": self.total_pages,
                "results": data,
            }
        )

    def get_schema_operation_parameters(self, view):
        return [
            {
                "name": nome,
                "in": "query",
                "required": False,
                "schema": {"type": "integer"},
            }
            for nome in ["page", "page_size"]
        ]

    def get_paginated_response_schema(self, schema):
        inteiro = {"type": "integer"}
        return {
            "type": "object",
            "properties": {
                "page": inteiro,
                "page_size": inteiro,
                "total_pages": inteiro,
                "results": schema,
            },
        }

    def _inteiro_positivo(self, request, campo, padrao):
        valor = request.query_params.get(campo, "")
        if valor == "":
            return padrao
        if not re.fullmatch(r"\d+", valor) or int(valor) < 1:
            raise ValidationError(
                {campo: "O valor deve ser um número inteiro positivo."}
            )
        return int(valor)
