from decimal import Decimal

from rest_framework.test import APITestCase

from clientes.models import Cliente
from produtos.models import Produto

from .models import Compra


class CompraAPITest(APITestCase):
    def setUp(self):
        self.cliente = Cliente.objects.create(nome="Ana", email="ana@email.com")
        self.cafe = Produto.objects.create(nome="Café", preco=Decimal("8.00"))
        self.bolo = Produto.objects.create(nome="Bolo", preco=Decimal("12.50"))
        self.sazonal = Produto.objects.create(
            nome="Sazonal", preco=Decimal("10.00"), disponivel=False
        )

    def criar(self, itens, **extra):
        corpo = {"cliente": self.cliente.id, "itens": itens, **extra}
        return self.client.post("/api/compras/", corpo, format="json")

    def test_cria_compra_calcula_total_e_pontos(self):
        r = self.criar([
            {"produto": self.cafe.id, "quantidade": 3},   # 24,00
            {"produto": self.bolo.id, "quantidade": 2},   # 25,00
        ])
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Decimal(r.data["valor_total"]), Decimal("49.00"))
        self.assertEqual(r.data["pontos_gerados"], 4)
        self.assertEqual(len(r.data["itens"]), 2)
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.pontos, 4)

    def test_preco_do_item_vem_do_produto(self):
        r = self.criar([{"produto": self.cafe.id, "quantidade": 1}])
        self.assertEqual(Decimal(r.data["itens"][0]["preco_unitario"]), Decimal("8.00"))

    def test_preco_enviado_e_respeitado(self):
        r = self.criar([{"produto": self.cafe.id, "quantidade": 2, "preco_unitario": "5.00"}])
        self.assertEqual(r.status_code, 201)
        self.assertEqual(Decimal(r.data["valor_total"]), Decimal("10.00"))
        self.assertEqual(r.data["pontos_gerados"], 1)

    def test_cliente_sobe_de_nivel_com_a_compra(self):
        r = self.criar([{"produto": self.bolo.id, "quantidade": 80}])  # R$ 1000 = 100 pontos
        self.assertEqual(r.status_code, 201)
        self.cliente.refresh_from_db()
        self.assertEqual((self.cliente.pontos, self.cliente.nivel), (100, "prata"))

    def test_valor_total_enviado_pelo_cliente_e_ignorado(self):
        r = self.criar([{"produto": self.cafe.id, "quantidade": 1}], valor_total="9999.00")
        self.assertEqual(Decimal(r.data["valor_total"]), Decimal("8.00"))

    def test_produto_indisponivel_retorna_400_e_nao_salva_nada(self):
        r = self.criar([{"produto": self.sazonal.id, "quantidade": 1}])
        self.assertEqual(r.status_code, 400)
        self.assertEqual(Compra.objects.count(), 0)
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.pontos, 0)

    def test_produto_repetido_retorna_400(self):
        r = self.criar([
            {"produto": self.cafe.id, "quantidade": 1},
            {"produto": self.cafe.id, "quantidade": 2},
        ])
        self.assertEqual(r.status_code, 400)
        self.assertIn("itens", r.data)

    def test_compra_sem_itens_retorna_400(self):
        self.assertEqual(self.criar([]).status_code, 400)
        r = self.client.post("/api/compras/", {"cliente": self.cliente.id}, format="json")
        self.assertEqual(r.status_code, 400)

    def test_quantidade_zero_retorna_400(self):
        r = self.criar([{"produto": self.cafe.id, "quantidade": 0}])
        self.assertEqual(r.status_code, 400)

    def test_cliente_inexistente_retorna_400(self):
        corpo = {"cliente": 999, "itens": [{"produto": self.cafe.id, "quantidade": 1}]}
        r = self.client.post("/api/compras/", corpo, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("cliente", r.data)

    def test_compra_inexistente_404_em_portugues(self):
        r = self.client.get("/api/compras/999/")
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.data["detail"], "Compra não encontrada.")

    def test_filtro_por_cliente(self):
        outro = Cliente.objects.create(nome="Bia", email="bia@email.com")
        self.criar([{"produto": self.cafe.id, "quantidade": 1}])
        self.client.post(
            "/api/compras/",
            {"cliente": outro.id, "itens": [{"produto": self.bolo.id, "quantidade": 1}]},
            format="json",
        )
        r = self.client.get(f"/api/compras/?cliente={outro.id}")
        self.assertEqual(r.status_code, 200)
        self.assertEqual([c["cliente_nome"] for c in r.data["results"]], ["Bia"])

    def test_filtro_por_produto(self):
        self.criar([{"produto": self.cafe.id, "quantidade": 1}])
        self.criar([{"produto": self.bolo.id, "quantidade": 1}])
        r = self.client.get(f"/api/compras/?produto={self.bolo.id}")
        self.assertEqual(len(r.data["results"]), 1)

    def test_filtro_cliente_invalido_retorna_400(self):
        self.assertEqual(self.client.get("/api/compras/?cliente=999").status_code, 400)

    def test_patch_altera_so_a_observacao(self):
        compra_id = self.criar([{"produto": self.cafe.id, "quantidade": 1}]).data["id"]
        r = self.client.patch(
            f"/api/compras/{compra_id}/",
            {"observacao": "sem açúcar", "valor_total": "1.00"},
            format="json",
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["observacao"], "sem açúcar")
        self.assertEqual(Decimal(r.data["valor_total"]), Decimal("8.00"))

    def test_apagar_compra_estorna_os_pontos(self):
        compra_id = self.criar([{"produto": self.bolo.id, "quantidade": 80}]).data["id"]
        r = self.client.delete(f"/api/compras/{compra_id}/")
        self.assertEqual(r.status_code, 204)
        self.cliente.refresh_from_db()
        self.assertEqual((self.cliente.pontos, self.cliente.nivel), (0, "bronze"))

    def test_estorno_nao_deixa_o_saldo_negativo(self):
        compra_id = self.criar([{"produto": self.bolo.id, "quantidade": 8}]).data["id"]  # R$ 100 = 10 pts
        self.client.post(
            "/api/resgates/",
            {"cliente": self.cliente.id, "pontos_utilizados": 8},
            format="json",
        )
        r = self.client.delete(f"/api/compras/{compra_id}/")
        self.assertEqual(r.status_code, 204)
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.pontos, 0)

    def test_apagar_cliente_com_compra_retorna_409(self):
        self.criar([{"produto": self.cafe.id, "quantidade": 1}])
        r = self.client.delete(f"/api/clientes/{self.cliente.id}/")
        self.assertEqual(r.status_code, 409)
        self.assertTrue(Cliente.objects.filter(pk=self.cliente.pk).exists())
