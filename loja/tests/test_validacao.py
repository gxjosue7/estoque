from .base import VALIDO, BaseAPI


class ValidacaoTests(BaseAPI):
    def setUp(self):
        super().setUp()
        self.logar()

    def erro(self, campo, valor):
        r = self.client.post("/api/produtos/", {**VALIDO, campo: valor}, format="json")
        self.assertEqual(r.status_code, 400, f"{campo}={valor!r}")
        self.assertIn(campo, r.data["detail"])
        self.assertIsInstance(r.data["detail"][campo], str)

    def test_nome(self):
        for v in ["", "  ", "A", "x" * 101, 123]:
            self.erro("nome", v)

    def test_preco(self):
        for v in [0, -5, 10.123, "abc"]:
            self.erro("preco", v)

    def test_marca(self):
        for v in ["", " ", "A", "x" * 51, 7]:
            self.erro("marca", v)

    def test_estoque(self):
        for v in [-1, "dez", 5.5, True]:
            self.erro("estoque", v)

    def test_estoque_zero_valido(self):
        r = self.client.post("/api/produtos/", {**VALIDO, "estoque": 0}, format="json")
        self.assertEqual(r.status_code, 201)

    def test_descricao_longa(self):
        self.erro("descricao", "x" * 501)
        self.erro("descricao", 123)

    def test_campos_obrigatorios(self):
        r = self.client.post("/api/produtos/", {}, format="json")
        self.assertEqual(r.status_code, 400)
        for campo in ["nome", "preco", "marca", "estoque"]:
            self.assertIn(campo, r.data["detail"])
        self.assertNotIn("descricao", r.data["detail"])
