
from rest_framework.test import APITestCase

from .models import Cliente


class ClienteResumoAPITest(APITestCase):
    url = "/api/clientes/resumo/"

    def test_resumo_sem_clientes(self):
        resposta = self.client.get(self.url)

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data, {
            "total_clientes": 0,
            "por_nivel": {
                "bronze": 0,
                "prata": 0,
                "ouro": 0,
            },
            "total_pontos": 0,
        })

    def test_resumo_com_clientes_de_niveis_diferentes(self):
        Cliente.objects.create(nome="Ana", email="ana@email.com", pontos=0)
        Cliente.objects.create(nome="Bruno", email="bruno@email.com", pontos=50)
        Cliente.objects.create(nome="Caio", email="caio@email.com", pontos=150)
        Cliente.objects.create(nome="Davi", email="davi@email.com", pontos=309)

        resposta = self.client.get(self.url)

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data, {
            "total_clientes": 4,
            "por_nivel": {
                "bronze": 2,
                "prata": 1,
                "ouro": 1,
            },
            "total_pontos": 509,
        })

    def test_resumo_atualiza_apos_adicionar_pontos(self):
        cliente = Cliente.objects.create(
            nome="Eva",
            email="eva@email.com",
            pontos=0,
        )

        self.client.post(
            f"/api/clientes/{cliente.id}/adicionar_pontos/",
            {"valor_compra": "1000.00"},
            format="json",
        )

        resposta = self.client.get(self.url)

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data["total_clientes"], 1)
        self.assertEqual(resposta.data["por_nivel"]["prata"], 1)
        self.assertEqual(resposta.data["total_pontos"], 100)

    def test_resumo_nao_permite_post(self):
        resposta = self.client.post(self.url, {}, format="json")

        self.assertEqual(resposta.status_code, 405)

    def test_rotas_de_detalhes_continuam_funcionando(self):
        cliente = Cliente.objects.create(
            nome="Felipe",
            email="felipe@email.com",
        )

        resposta = self.client.get(f"/api/clientes/{cliente.id}/")

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data["nome"], "Felipe")
