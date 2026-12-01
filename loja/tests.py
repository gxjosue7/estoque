from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase

from .models import Categoria, Produto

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


class ListagemTests(BaseAPI):
    def setUp(self):
        super().setUp()
        self.criar(nome="Notebook Pro", marca="Dell", preco=3500, estoque=15, descricao="Tela OLED")
        self.criar(nome="Mouse USB", marca="Logitech", preco=80, estoque=0, descricao="Sem fio")
        self.criar(nome="Monitor 4K", marca="LG", preco=2800, estoque=8, descricao="Painel IPS com USB-C")
        self.criar(nome="Teclado", marca="dell", preco=150, estoque=30, descricao="")

    def get(self, qs=""):
        r = self.client.get(f"/api/produtos/?{qs}")
        return r

    def nomes(self, qs=""):
        r = self.get(qs)
        self.assertEqual(r.status_code, 200)
        return [p["nome"] for p in r.data["results"]]

    def test_formato_paginado(self):
        r = self.get()
        self.assertEqual(set(r.data), {"page", "page_size", "total_pages", "results"})
        self.assertEqual((r.data["page"], r.data["page_size"], r.data["total_pages"]), (1, 10, 1))

    def test_filtro_marca_case_insensitive(self):
        self.assertEqual(self.nomes("marca=DELL"), ["Notebook Pro", "Teclado"])
        self.assertEqual(self.nomes("marca=Fantasma"), [])
        self.assertEqual(self.get("marca=Fantasma").data["total_pages"], 0)

    def test_filtros_preco(self):
        self.assertEqual(self.nomes("preco_minimo=2000"), ["Notebook Pro", "Monitor 4K"])
        self.assertEqual(self.nomes("preco_maximo=100"), ["Mouse USB"])
        self.assertEqual(self.nomes("preco_minimo=100&preco_maximo=3000"), ["Monitor 4K", "Teclado"])

    def test_filtros_estoque(self):
        self.assertEqual(self.nomes("estoque_minimo=10"), ["Notebook Pro", "Teclado"])
        self.assertEqual(self.nomes("estoque_maximo=5"), ["Mouse USB"])
        self.assertEqual(self.nomes("estoque_minimo=8&estoque_maximo=15"), ["Notebook Pro", "Monitor 4K"])

    def test_filtro_combinado(self):
        self.assertEqual(self.nomes("marca=Dell&preco_minimo=1000&estoque_minimo=1"), ["Notebook Pro"])

    def test_filtros_invalidos_400(self):
        for qs, campo in [("preco_minimo=abc", "preco_minimo"), ("estoque_minimo=abc", "estoque_minimo"),
                          ("estoque_maximo=-1", "estoque_maximo"), ("preco_maximo=NaN", "preco_maximo")]:
            r = self.get(qs)
            self.assertEqual(r.status_code, 400, qs)
            self.assertIn(campo, r.data["detail"])

    def test_filtro_categoria(self):
        redes = Categoria.objects.create(nome="Redes")
        self.criar(nome="Roteador", categoria=redes)
        self.assertEqual(self.nomes(f"categoria={redes.id}"), ["Roteador"])
        self.assertIn("categoria", self.get("categoria=abc").data["detail"])

    def test_filtro_estoque_decimal_400(self):
        r = self.get("estoque_minimo=1.5")
        self.assertEqual(r.status_code, 400)
        self.assertIn("estoque_minimo", r.data["detail"])

    def test_busca_nome_marca_descricao(self):
        self.assertEqual(self.nomes("search=MOUSE"), ["Mouse USB"])
        self.assertEqual(self.nomes("search=logi"), ["Mouse USB"])
        self.assertEqual(self.nomes("search=oled"), ["Notebook Pro"])
        self.assertEqual(self.nomes("search=usb-c"), ["Monitor 4K"])
        self.assertEqual(self.nomes("search=termoinexistente"), [])

    def test_busca_nao_inclui_estoque(self):
        self.assertEqual(self.nomes("search=30"), [])

    def test_ordenacao(self):
        self.assertEqual(self.nomes("ordering=nome"), ["Monitor 4K", "Mouse USB", "Notebook Pro", "Teclado"])
        self.assertEqual(self.nomes("ordering=-preco"), ["Notebook Pro", "Monitor 4K", "Teclado", "Mouse USB"])
        self.assertEqual(self.nomes("ordering=estoque"), ["Mouse USB", "Monitor 4K", "Notebook Pro", "Teclado"])
        self.assertEqual(self.nomes("ordering=marca")[0], "Notebook Pro")
        self.assertEqual(self.nomes("ordering=-descricao")[0], "Notebook Pro")
        self.assertEqual(self.nomes("ordering=descricao")[0], "Teclado")

    def test_ordenacao_invalida(self):
        r = self.get("ordering=cor")
        self.assertEqual(r.status_code, 400)
        self.assertIn("ordering", r.data["detail"])

    def test_paginacao(self):
        for i in range(26):
            self.criar(nome=f"Item {i:02d}")
        r = self.get("page_size=10")
        self.assertEqual((r.data["total_pages"], len(r.data["results"])), (3, 10))
        self.assertEqual(len(self.get("page=3").data["results"]), 10)
        self.assertEqual(self.get("page=99").data["results"], [])
        self.assertEqual(self.get("page=99").status_code, 200)

    def test_paginacao_invalida(self):
        for qs in ["page=0", "page=-1", "page=abc", "page_size=0", "page_size=101"]:
            self.assertEqual(self.get(qs).status_code, 400, qs)

    def test_paginacao_com_filtro_busca_ordenacao(self):
        for i in range(12):
            self.criar(nome=f"Cabo {i:02d}", marca="Ugreen", preco=10 + i)
        r = self.get("search=cabo&ordering=-preco&page=2&page_size=5")
        self.assertEqual(r.data["total_pages"], 3)
        self.assertEqual([p["nome"] for p in r.data["results"]], ["Cabo 06", "Cabo 05", "Cabo 04", "Cabo 03", "Cabo 02"])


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
