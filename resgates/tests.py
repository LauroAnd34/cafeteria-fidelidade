from decimal import Decimal

from rest_framework.test import APITestCase

from clientes.models import Cliente
from produtos.models import Produto

from .models import Resgate


class ResgateAPITest(APITestCase):
    def setUp(self):
        self.cliente = Cliente.objects.create(nome="Ana", email="ana@email.com", pontos=50)
        self.cafe = Produto.objects.create(nome="Café", preco=Decimal("8.00"))

    def criar(self, **extra):
        corpo = {"cliente": self.cliente.id, "pontos_utilizados": 20, **extra}
        return self.client.post("/api/resgates/", corpo, format="json")

    def test_cria_resgate_e_desconta_pontos(self):
        r = self.criar(descricao="Café grátis", produto=self.cafe.id)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["produto_nome"], "Café")
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.pontos, 30)

    def test_resgate_sem_produto(self):
        r = self.criar()
        self.assertEqual(r.status_code, 201)
        self.assertIsNone(r.data["produto_nome"])

    def test_saldo_insuficiente_retorna_400_e_nao_altera_saldo(self):
        r = self.criar(pontos_utilizados=51)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(
            str(r.data["pontos_utilizados"][0]), "Saldo de pontos insuficiente para este resgate."
        )
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.pontos, 50)
        self.assertEqual(Resgate.objects.count(), 0)

    def test_pontos_zero_retorna_400(self):
        self.assertEqual(self.criar(pontos_utilizados=0).status_code, 400)

    def test_produto_indisponivel_retorna_400(self):
        parado = Produto.objects.create(nome="Sazonal", preco=Decimal("10.00"), disponivel=False)
        self.assertEqual(self.criar(produto=parado.id).status_code, 400)

    def test_nivel_desce_quando_o_saldo_cai(self):
        rico = Cliente.objects.create(nome="Rico", email="rico@email.com", pontos=100)
        self.assertEqual(rico.nivel, "prata")
        self.client.post(
            "/api/resgates/", {"cliente": rico.id, "pontos_utilizados": 10}, format="json"
        )
        rico.refresh_from_db()
        self.assertEqual((rico.pontos, rico.nivel), (90, "bronze"))

    def test_filtro_por_cliente(self):
        outro = Cliente.objects.create(nome="Bia", email="bia@email.com", pontos=30)
        self.criar()
        self.client.post(
            "/api/resgates/", {"cliente": outro.id, "pontos_utilizados": 5}, format="json"
        )
        r = self.client.get(f"/api/resgates/?cliente={outro.id}")
        self.assertEqual(r.status_code, 200)
        self.assertEqual([x["cliente_nome"] for x in r.data["results"]], ["Bia"])

    def test_patch_altera_so_a_descricao(self):
        resgate_id = self.criar(descricao="antiga").data["id"]
        r = self.client.patch(
            f"/api/resgates/{resgate_id}/",
            {"descricao": "nova", "pontos_utilizados": 1},
            format="json",
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["descricao"], "nova")
        self.assertEqual(r.data["pontos_utilizados"], 20)

    def test_apagar_resgate_devolve_os_pontos(self):
        resgate_id = self.criar().data["id"]
        r = self.client.delete(f"/api/resgates/{resgate_id}/")
        self.assertEqual(r.status_code, 204)
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.pontos, 50)

    def test_resgate_inexistente_404_em_portugues(self):
        r = self.client.get("/api/resgates/999/")
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.data["detail"], "Resgate não encontrado.")

    def test_apagar_cliente_com_resgate_retorna_409(self):
        self.criar()
        r = self.client.delete(f"/api/clientes/{self.cliente.id}/")
        self.assertEqual(r.status_code, 409)
