from ..models import Produto
from .base import VALIDO, BaseAPI


class MovimentacaoTests(BaseAPI):
    def setUp(self):
        super().setUp()
        self.p = Produto.objects.create(**VALIDO)

    def test_exige_login(self):
        self.assertEqual(self.client.get("/api/movimentacoes/").status_code, 401)

    def test_entrada_e_saida_atualizam_estoque(self):
        self.logar()
        r = self.client.post("/api/movimentacoes/", {"produto": self.p.id, "tipo": "ENTRADA", "quantidade": 5}, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["usuario"], "ana")
        self.p.refresh_from_db()
        self.assertEqual(self.p.estoque, 13)
        r = self.client.post("/api/movimentacoes/", {"produto": self.p.id, "tipo": "SAIDA", "quantidade": 3}, format="json")
        self.assertEqual(r.status_code, 201)
        self.p.refresh_from_db()
        self.assertEqual(self.p.estoque, 10)

    def test_saida_maior_que_estoque(self):
        self.logar()
        r = self.client.post("/api/movimentacoes/", {"produto": self.p.id, "tipo": "SAIDA", "quantidade": 99}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("quantidade", r.data["detail"])
        self.p.refresh_from_db()
        self.assertEqual(self.p.estoque, 8)

    def test_quantidade_invalida(self):
        self.logar()
        for q in [0, -1, "x", 1.5]:
            r = self.client.post("/api/movimentacoes/", {"produto": self.p.id, "tipo": "ENTRADA", "quantidade": q}, format="json")
            self.assertEqual(r.status_code, 400, q)
