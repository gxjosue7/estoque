"""Registro das ações feitas pela API e reversão delas."""

import json

from django.core.serializers.json import DjangoJSONEncoder
from django.db import IntegrityError, transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import Categoria, Historico, Movimentacao, Produto
from .serializers import MovimentacaoSerializer

CAMPOS = {
    Categoria: ["nome"],
    Produto: ["nome", "preco", "marca", "estoque", "descricao", "categoria_id"],
}
MODELOS = {"categoria": Categoria, "produto": Produto}
ARTIGOS = {"categoria": "a categoria", "produto": "o produto"}
ROTULOS = {"preco": "preço", "descricao": "descrição", "categoria_id": "categoria"}
ALTERADO = "O item foi alterado depois desta ação; reverta primeiro a alteração mais recente."


def _json(valor):
    return json.loads(json.dumps(valor, cls=DjangoJSONEncoder))


def foto(obj):
    """Lê o estado atual no banco, travando a linha até o fim da transação."""
    modelo = type(obj)
    linha = modelo.objects.select_for_update().values(*CAMPOS[modelo]).get(pk=obj.pk)
    return _json(linha)


def foto_para_exclusao(obj):
    """Inclui o que a exclusão afeta: produtos da categoria ou movimentações do produto."""
    dados = foto(obj)
    if isinstance(obj, Categoria):
        dados["produtos"] = list(obj.produtos.values_list("id", flat=True))
    else:
        campos = ["id", "tipo", "quantidade", "usuario_id", "criado_em"]
        dados["movimentacoes"] = _json(list(obj.movimentacoes.values(*campos)))
    return dados


def registrar(usuario, acao, obj, antes=None, depois=None):
    entidade = obj._meta.model_name
    if entidade == "movimentacao":
        tipo = obj.get_tipo_display().lower()
        descricao = f'Registrou {tipo} de {obj.quantidade} x "{obj.produto.nome}"'
    else:
        nome = (antes or depois)["nome"]
        descricao = f'{dict(Historico.ACOES)[acao]} {ARTIGOS[entidade]} "{nome}"'
        if acao == Historico.EDITOU:
            mudou = [ROTULOS.get(c, c) for c in antes if antes[c] != depois[c]]
            descricao += f" ({', '.join(mudou)})"
    Historico.objects.create(
        usuario=usuario,
        acao=acao,
        entidade=entidade,
        objeto_id=obj.pk,
        descricao=descricao,
        antes=antes,
        depois=depois,
    )


def reverter(pk, request):
    try:
        with transaction.atomic():
            registro = Historico.objects.select_for_update().get(pk=pk)
            if registro.revertido_em:
                _recusar("Esta ação já foi revertida.")
            if registro.entidade == "movimentacao":
                _estornar(registro, request)
            elif registro.acao == Historico.CRIOU:
                _desfazer_criacao(registro)
            elif registro.acao == Historico.EDITOU:
                _desfazer_edicao(registro)
            else:
                _desfazer_exclusao(registro)
            registro.revertido_em = timezone.now()
            registro.save(update_fields=["revertido_em"])
    except IntegrityError:
        _recusar("Não foi possível reverter: os dados relacionados mudaram.")
    return registro


def _recusar(mensagem):
    raise ValidationError({"detail": mensagem})


def _atual(modelo, pk):
    obj = modelo.objects.select_for_update().filter(pk=pk).first()
    if obj is None:
        _recusar("O item não existe mais; reverta a exclusão antes.")
    return obj


def _conferir(modelo, dados, pk):
    if modelo is Categoria:
        if Categoria.objects.filter(nome=dados.get("nome")).exclude(pk=pk).exists():
            _recusar("Já existe outra categoria com esse nome.")
    categoria = dados.get("categoria_id")
    if categoria and not Categoria.objects.filter(pk=categoria).exists():
        _recusar("A categoria deste produto foi excluída; reverta a exclusão dela antes.")


def _estornar(registro, request):
    # Movimentações não são apagadas: a reversão registra a operação contrária.
    original = Movimentacao.objects.filter(pk=registro.objeto_id).first()
    if original is None:
        _recusar("O produto desta movimentação foi excluído; reverta a exclusão antes.")
    entrada = original.tipo == Movimentacao.ENTRADA
    serializer = MovimentacaoSerializer(
        data={
            "produto": original.produto_id,
            "tipo": Movimentacao.SAIDA if entrada else Movimentacao.ENTRADA,
            "quantidade": original.quantidade,
        },
        context={"request": request},
    )
    serializer.is_valid(raise_exception=True)
    serializer.save()


def _desfazer_criacao(registro):
    modelo = MODELOS[registro.entidade]
    obj = _atual(modelo, registro.objeto_id)
    if foto(obj) != registro.depois:
        _recusar(ALTERADO)
    if modelo is Categoria and obj.produtos.exists():
        _recusar("A categoria tem produtos; retire-os dela antes de reverter.")
    if modelo is Produto and obj.movimentacoes.exists():
        _recusar("O produto tem movimentações, que seriam apagadas pela reversão.")
    obj.delete()


def _desfazer_edicao(registro):
    modelo = MODELOS[registro.entidade]
    obj = _atual(modelo, registro.objeto_id)
    atual = foto(obj)
    antes, depois = registro.antes, registro.depois
    # Só os campos desta edição voltam; mudanças posteriores nos outros são mantidas.
    mudou = [c for c in antes if antes[c] != depois[c]]
    if any(atual[c] != depois[c] for c in mudou):
        _recusar(ALTERADO)
    volta = {c: antes[c] for c in mudou}
    _conferir(modelo, volta, obj.pk)
    modelo.objects.filter(pk=obj.pk).update(**volta)


def _desfazer_exclusao(registro):
    modelo = MODELOS[registro.entidade]
    pk = registro.objeto_id
    if modelo.objects.filter(pk=pk).exists():
        _recusar("O item já existe.")
    dados = dict(registro.antes)
    produtos = dados.pop("produtos", [])
    movimentacoes = dados.pop("movimentacoes", [])
    excluidos = Historico.objects.filter(
        entidade="produto",
        acao=Historico.EXCLUIU,
        objeto_id__in=produtos,
        revertido_em=None,
    )
    if excluidos.exists():
        _recusar("Reverta antes a exclusão dos produtos desta categoria.")
    _conferir(modelo, dados, pk)
    # O mesmo id mantém válidos os registros anteriores do histórico.
    modelo.objects.create(pk=pk, **dados)
    Produto.objects.filter(pk__in=produtos, categoria=None).update(categoria_id=pk)
    for movimentacao in movimentacoes:
        criado_em = movimentacao.pop("criado_em")
        Movimentacao.objects.create(produto_id=pk, **movimentacao)
        # auto_now_add ignora o valor no create; o update restaura a data original.
        Movimentacao.objects.filter(pk=movimentacao["id"]).update(criado_em=criado_em)
