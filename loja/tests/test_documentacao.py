from rest_framework.test import APITestCase


class DocumentacaoTests(APITestCase):
    def test_paginas_abrem(self):
        for url in ["/api/docs/", "/api/redoc/"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_schema_descreve_a_listagem(self):
        r = self.client.get("/api/schema/?format=json")
        self.assertEqual(r.status_code, 200)
        listagem = r.json()["paths"]["/api/produtos/"]["get"]
        nomes = {parametro["name"] for parametro in listagem["parameters"]}
        esperados = {"marca", "preco_minimo", "search", "ordering", "page", "page_size"}
        self.assertLessEqual(esperados, nomes)
