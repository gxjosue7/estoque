from django.conf import settings
from django.db import models


class Categoria(models.Model):
    nome = models.CharField(max_length=60, unique=True)

    class Meta:
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class Produto(models.Model):
    nome = models.CharField(max_length=100)
    preco = models.DecimalField(max_digits=10, decimal_places=2)
    marca = models.CharField(max_length=50)
    estoque = models.PositiveIntegerField(default=0)
    descricao = models.TextField(max_length=500, blank=True, default="")
    categoria = models.ForeignKey(
        Categoria, null=True, blank=True, on_delete=models.SET_NULL, related_name="produtos"
    )

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.nome


class Movimentacao(models.Model):
    ENTRADA = "ENTRADA"
    SAIDA = "SAIDA"
    TIPOS = [(ENTRADA, "Entrada"), (SAIDA, "Saída")]

    produto = models.ForeignKey(Produto, on_delete=models.CASCADE, related_name="movimentacoes")
    tipo = models.CharField(max_length=7, choices=TIPOS)
    quantidade = models.PositiveIntegerField()
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return f"{self.tipo} {self.quantidade} x {self.produto}"


class Historico(models.Model):
    CRIOU = "CRIOU"
    EDITOU = "EDITOU"
    EXCLUIU = "EXCLUIU"
    ACOES = [(CRIOU, "Criou"), (EDITOU, "Editou"), (EXCLUIU, "Excluiu")]

    acao = models.CharField(max_length=7, choices=ACOES)
    entidade = models.CharField(max_length=12)
    objeto_id = models.PositiveBigIntegerField()
    descricao = models.TextField()
    # Estado do item antes e depois da ação, usado para reverter.
    antes = models.JSONField(null=True)
    depois = models.JSONField(null=True)
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    criado_em = models.DateTimeField(auto_now_add=True)
    revertido_em = models.DateTimeField(null=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return self.descricao
