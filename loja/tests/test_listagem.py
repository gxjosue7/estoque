from ..models import Categoria
from .base import BaseAPI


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

    def test_busca_com_varias_palavras(self):
        self.assertEqual(self.nomes("search=monitor ips"), ["Monitor 4K"])
        self.assertEqual(self.nomes("search=monitor oled"), [])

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
