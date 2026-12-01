from ..models import Categoria, Historico, Movimentacao, Produto
from .base import VALIDO, BaseAPI


class HistoricoTests(BaseAPI):
    def setUp(self):
        super().setUp()
        self.logar()

    def novo(self, rota, dados):
        r = self.client.post(f"/api/{rota}/", dados, format="json")
        self.assertEqual(r.status_code, 201, r.data)
        return r.data["id"]

    def reverter(self, codigo=200, registro=None):
        """Sem registro, reverte o mais recente que ainda não foi revertido."""
        registro = registro or Historico.objects.filter(revertido_em=None).first()
        r = self.client.post(f"/api/historico/{registro.pk}/reverter/")
        self.assertEqual(r.status_code, codigo, r.data)
        return r

    def test_desfaz_toda_a_sequencia_na_ordem_inversa(self):
        categoria = self.novo("categorias", {"nome": "Áudio"})
        produto = self.novo("produtos", {**VALIDO, "categoria": categoria})
        self.client.put(f"/api/categorias/{categoria}/", {"nome": "Som"}, format="json")
        self.novo("movimentacoes", {"produto": produto, "tipo": "SAIDA", "quantidade": 3})
        original = Movimentacao.objects.get()
        self.client.delete(f"/api/produtos/{produto}/")
        self.client.delete(f"/api/categorias/{categoria}/")

        self.reverter()  # exclusão da categoria
        self.assertEqual(Categoria.objects.get(pk=categoria).nome, "Som")
        self.reverter()  # exclusão do produto
        restaurado = Produto.objects.get(pk=produto)
        self.assertEqual((restaurado.categoria_id, restaurado.estoque), (categoria, 5))
        volta = Movimentacao.objects.get()
        self.assertEqual((volta.pk, volta.usuario), (original.pk, self.user))
        self.assertLess(abs((volta.criado_em - original.criado_em).total_seconds()), 0.01)
        self.reverter()  # saída: estorna sem apagar
        self.assertEqual(Produto.objects.get(pk=produto).estoque, 8)
        self.assertEqual(Movimentacao.objects.count(), 2)
        self.reverter()  # edição da categoria
        self.assertEqual(Categoria.objects.get(pk=categoria).nome, "Áudio")
        r = self.reverter(400)  # criação do produto apagaria as movimentações
        self.assertIn("movimentações", r.data["detail"])

    def test_exclusao_de_categoria_devolve_os_produtos(self):
        categoria = Categoria.objects.create(nome="Redes")
        produto = self.criar(categoria=categoria)
        self.client.delete(f"/api/categorias/{categoria.pk}/")
        self.reverter()
        produto.refresh_from_db()
        self.assertEqual(produto.categoria_id, categoria.pk)

    def test_restauracao_exige_a_ordem_quando_ha_dependencia(self):
        categoria = Categoria.objects.create(nome="Redes")
        produto = self.criar(categoria=categoria)
        self.client.delete(f"/api/categorias/{categoria.pk}/")
        da_categoria = Historico.objects.first()
        self.client.delete(f"/api/produtos/{produto.pk}/")
        self.reverter(400, da_categoria)  # o produto dela ainda está excluído
        self.reverter()
        self.reverter(registro=da_categoria)
        self.assertEqual(Produto.objects.get().categoria_id, categoria.pk)

    def test_reverte_criacao_uma_unica_vez(self):
        self.novo("categorias", {"nome": "Áudio"})
        registro = Historico.objects.get()
        self.reverter()
        self.assertFalse(Categoria.objects.exists())
        self.reverter(400, registro)

    def test_edicao_mantem_mudancas_em_outros_campos(self):
        produto = self.criar()
        url = f"/api/produtos/{produto.pk}/"
        self.client.put(url, {**VALIDO, "nome": "Outro"}, format="json")
        renomeado = Historico.objects.get()
        self.client.put(url, {**VALIDO, "nome": "Outro", "preco": 10}, format="json")
        self.reverter(registro=renomeado)
        produto.refresh_from_db()
        self.assertEqual((produto.nome, produto.preco), (VALIDO["nome"], 10))

    def test_recusa_conflitos_sem_mudar_nada(self):
        categoria = self.novo("categorias", {"nome": "Áudio"})
        url = f"/api/categorias/{categoria}/"
        self.client.put(url, {"nome": "Som"}, format="json")
        primeira = Historico.objects.first()
        self.client.put(url, {"nome": "Vídeo"}, format="json")
        self.reverter(400, primeira)  # há edição mais recente
        self.client.delete(url)
        Categoria.objects.create(nome="Vídeo")
        self.reverter(400)  # nome já ocupado
        self.assertFalse(Categoria.objects.filter(pk=categoria).exists())
        self.assertFalse(Historico.objects.exclude(revertido_em=None).exists())

    def test_estorno_sem_estoque_e_recusado(self):
        produto = self.criar(estoque=0)
        self.novo("movimentacoes", {"produto": produto.pk, "tipo": "ENTRADA", "quantidade": 2})
        Produto.objects.update(estoque=1)
        self.reverter(400)
        self.assertEqual(Movimentacao.objects.count(), 1)

    def test_edicao_sem_mudanca_nao_registra_e_exige_login(self):
        produto = self.criar()
        self.client.put(f"/api/produtos/{produto.pk}/", VALIDO, format="json")
        self.assertFalse(Historico.objects.exists())
        self.client.credentials()
        self.assertEqual(self.client.get("/api/historico/").status_code, 401)
        self.assertEqual(self.client.post("/api/historico/1/reverter/").status_code, 401)
