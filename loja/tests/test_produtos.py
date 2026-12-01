from .base import VALIDO, BaseAPI


class CrudTests(BaseAPI):
    def setUp(self):
        super().setUp()
        self.logar()

    def test_post_201_e_get_por_id(self):
        r = self.client.post("/api/produtos/", VALIDO, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["preco"], 1200.5)
        r2 = self.client.get(f"/api/produtos/{r.data['id']}/")
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.data["nome"], "Monitor Ultra")

    def test_descricao_opcional(self):
        dados = {k: v for k, v in VALIDO.items() if k != "descricao"}
        self.assertEqual(self.client.post("/api/produtos/", dados, format="json").status_code, 201)
        self.assertEqual(self.client.post("/api/produtos/", {**dados, "descricao": None}, format="json").status_code, 201)

    def test_nome_com_trim(self):
        r = self.client.post("/api/produtos/", {**VALIDO, "nome": "  Mouse  "}, format="json")
        self.assertEqual(r.data["nome"], "Mouse")

    def test_put_completo_200(self):
        p = self.criar()
        r = self.client.put(f"/api/produtos/{p.id}/", {**VALIDO, "marca": "Lenovo"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["marca"], "Lenovo")

    def test_put_incompleto_400(self):
        p = self.criar()
        r = self.client.put(f"/api/produtos/{p.id}/", {"nome": "Só nome"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("preco", r.data["detail"])

    def test_patch_nao_permitido(self):
        p = self.criar()
        self.assertEqual(self.client.patch(f"/api/produtos/{p.id}/", {"nome": "X1"}, format="json").status_code, 405)

    def test_delete_204_e_depois_404(self):
        p = self.criar()
        self.assertEqual(self.client.delete(f"/api/produtos/{p.id}/").status_code, 204)
        r = self.client.get(f"/api/produtos/{p.id}/")
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.data, {"detail": "Produto não encontrado."})
        self.assertEqual(self.client.delete(f"/api/produtos/{p.id}/").status_code, 404)

    def test_put_inexistente_404(self):
        self.assertEqual(self.client.put("/api/produtos/999/", VALIDO, format="json").status_code, 404)
