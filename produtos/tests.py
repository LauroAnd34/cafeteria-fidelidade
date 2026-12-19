from decimal import Decimal

from rest_framework.test import APITestCase

from clientes.models import Cliente
from compras.models import Compra, ItemCompra
from resgates.models import Resgate

from .models import Produto


class ProdutoAPITest(APITestCase):
    def setUp(self):
        self.cafe = Produto.objects.create(nome="Café", preco=Decimal("8.00"))

    def test_cria_produto(self):
        r = self.client.post(
            "/api/produtos/", {"nome": "Bolo", "preco": "12.50"}, format="json"
        )
        self.assertEqual(r.status_code, 201)
        self.assertTrue(r.data["disponivel"])

    def test_nome_unico_ignora_maiusculas(self):
        r = self.client.post("/api/produtos/", {"nome": "CAFÉ", "preco": "5.00"}, format="json")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(str(r.data["nome"][0]), "Já existe um produto com este nome.")

    def test_editar_mantendo_o_mesmo_nome(self):
        r = self.client.patch(
            f"/api/produtos/{self.cafe.id}/", {"nome": "Café", "preco": "9.00"}, format="json"
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["preco"], "9.00")

    def test_preco_precisa_ser_positivo(self):
        for preco in ("0", "-3"):
            r = self.client.post("/api/produtos/", {"nome": "X", "preco": preco}, format="json")
            self.assertEqual(r.status_code, 400)
            self.assertIn("preco", r.data)

    def test_filtro_por_disponivel(self):
        Produto.objects.create(nome="Sazonal", preco=Decimal("10.00"), disponivel=False)
        r = self.client.get("/api/produtos/?disponivel=false")
        self.assertEqual(r.status_code, 200)
        self.assertEqual([p["nome"] for p in r.data["results"]], ["Sazonal"])

    def test_filtro_por_faixa_de_preco(self):
        Produto.objects.create(nome="Bolo", preco=Decimal("12.50"))
        r = self.client.get("/api/produtos/?preco_min=10")
        self.assertEqual([p["nome"] for p in r.data["results"]], ["Bolo"])

    def test_produto_inexistente_404(self):
        r = self.client.get("/api/produtos/999/")
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.data["detail"], "Produto não encontrado.")

    def test_apagar_produto_sem_uso_retorna_204(self):
        r = self.client.delete(f"/api/produtos/{self.cafe.id}/")
        self.assertEqual(r.status_code, 204)

    def test_apagar_produto_vendido_retorna_409(self):
        cliente = Cliente.objects.create(nome="Ana", email="ana@email.com")
        compra = Compra.objects.create(cliente=cliente, valor_total=Decimal("8.00"))
        ItemCompra.objects.create(
            compra=compra, produto=self.cafe, quantidade=1, preco_unitario=Decimal("8.00")
        )
        r = self.client.delete(f"/api/produtos/{self.cafe.id}/")
        self.assertEqual(r.status_code, 409)
        self.assertTrue(Produto.objects.filter(pk=self.cafe.pk).exists())

    def test_apagar_produto_usado_em_resgate_retorna_409(self):
        cliente = Cliente.objects.create(nome="Ana", email="ana@email.com", pontos=50)
        Resgate.objects.create(cliente=cliente, produto=self.cafe, pontos_utilizados=10)
        r = self.client.delete(f"/api/produtos/{self.cafe.id}/")
        self.assertEqual(r.status_code, 409)
