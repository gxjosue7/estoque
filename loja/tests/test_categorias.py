from ..models import Produto
from .base import VALIDO, BaseAPI


class CategoriaTests(BaseAPI):
    def test_crud_basico(self):
        self.logar()
        r = self.client.post("/api/categorias/", {"nome": "Áudio"}, format="json")
        self.assertEqual(r.status_code, 201)
        r2 = self.client.post("/api/categorias/", {"nome": "Áudio"}, format="json")
        self.assertEqual(r2.status_code, 400)
        p = self.client.post("/api/produtos/", {**VALIDO, "categoria": r.data["id"]}, format="json")
        self.assertEqual(p.data["categoria_nome"], "Áudio")
        self.client.delete(f"/api/categorias/{r.data['id']}/")
        self.assertIsNone(Produto.objects.get(pk=p.data["id"]).categoria)
        self.assertEqual(self.client.get("/api/categorias/999/").data, {"detail": "Categoria não encontrada."})
