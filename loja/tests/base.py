from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from ..models import Produto

VALIDO = {"nome": "Monitor Ultra", "preco": 1200.5, "marca": "Dell", "estoque": 8, "descricao": "Painel IPS"}


class BaseAPI(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("ana", password="senha123")
        self.token = Token.objects.create(user=self.user)

    def logar(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")

    def criar(self, **kw):
        dados = {**VALIDO, **kw}
        return Produto.objects.create(**dados)
