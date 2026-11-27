"""Padroniza os erros no formato do contrato do curso: {"detail": ...}."""
from rest_framework.views import exception_handler

NAO_ENCONTRADO = {
    "Produto": "Produto não encontrado.",
    "Categoria": "Categoria não encontrada.",
    "Movimentacao": "Movimentação não encontrada.",
}


def _primeira_mensagem(valor):
    if isinstance(valor, (list, tuple)):
        return str(valor[0]) if valor else ""
    return str(valor)


def tratar_excecao(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    if response.status_code == 404:
        view = context.get("view")
        model = getattr(getattr(view, "queryset", None), "model", None)
        mensagem = NAO_ENCONTRADO.get(model.__name__ if model else "", "Recurso não encontrado.")
        response.data = {"detail": mensagem}

    elif response.status_code == 400 and isinstance(response.data, dict) and "detail" not in response.data:
        erros = {campo: _primeira_mensagem(msgs) for campo, msgs in response.data.items()}
        if list(erros) == ["non_field_errors"]:
            response.data = {"detail": erros["non_field_errors"]}
        else:
            response.data = {"detail": erros}

    return response
