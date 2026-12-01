from .base import VALIDO, BaseAPI


class AutenticacaoTests(BaseAPI):
    def test_registro_login_logout(self):
        r = self.client.post("/api/registro/", {"username": "bia", "password": "abc123"}, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertIn("token", r.data)
        r = self.client.post("/api/login/", {"username": "bia", "password": "abc123"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {r.data['token']}")
        self.assertEqual(self.client.post("/api/logout/").status_code, 204)

    def test_registro_invalido(self):
        r = self.client.post("/api/registro/", {"username": "ab", "password": "123"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("username", r.data["detail"])
        self.assertIn("password", r.data["detail"])

    def test_login_invalido(self):
        r = self.client.post("/api/login/", {"username": "ana", "password": "errada"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIsInstance(r.data["detail"], str)

    def test_leitura_publica_escrita_protegida(self):
        self.assertEqual(self.client.get("/api/produtos/").status_code, 200)
        r = self.client.post("/api/produtos/", VALIDO, format="json")
        self.assertEqual(r.status_code, 401)
        self.assertIn("detail", r.data)
