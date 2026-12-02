from rest_framework.test import APITestCase

from .models import Cliente


class ClienteAPITest(APITestCase):
    def setUp(self):
        self.cliente = Cliente.objects.create(nome='Ana', email='ana@email.com', telefone='98999990000')

    def test_cria_cliente_comeca_bronze(self):
        r = self.client.post('/api/clientes/', {'nome': 'Bruno', 'email': 'bruno@email.com'}, format='json')
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data['nivel'], 'bronze')
        self.assertEqual(r.data['pontos'], 0)

    def test_email_unico(self):
        r = self.client.post('/api/clientes/', {'nome': 'Outra Ana', 'email': 'ana@email.com'}, format='json')
        self.assertEqual(r.status_code, 400)
        self.assertIn('email', r.data)

    def test_pontos_nao_negativos(self):
        r = self.client.post('/api/clientes/', {'nome': 'Caio', 'email': 'caio@email.com', 'pontos': -5}, format='json')
        self.assertEqual(r.status_code, 400)
        self.assertIn('pontos', r.data)

    def test_filtro_por_nivel(self):
        Cliente.objects.create(nome='Davi', email='davi@email.com', pontos=150)
        r = self.client.get('/api/clientes/?nivel=prata')
        self.assertEqual(r.status_code, 200)
        self.assertEqual([c['nome'] for c in r.data], ['Davi'])

    def test_adicionar_pontos_arredonda_para_baixo(self):
        r = self.client.post(f'/api/clientes/{self.cliente.id}/adicionar_pontos/', {'valor_compra': '57.90'}, format='json')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['pontos'], 5)
        self.assertEqual(r.data['pontos_ganhos'], 5)

    def test_sobe_para_prata_e_ouro(self):
        url = f'/api/clientes/{self.cliente.id}/adicionar_pontos/'
        r = self.client.post(url, {'valor_compra': '1000.00'}, format='json')
        self.assertEqual((r.data['pontos'], r.data['nivel']), (100, 'prata'))
        r = self.client.post(url, {'valor_compra': '2000.00'}, format='json')
        self.assertEqual((r.data['pontos'], r.data['nivel']), (300, 'ouro'))

    def test_valor_compra_invalido(self):
        url = f'/api/clientes/{self.cliente.id}/adicionar_pontos/'
        for valor in ('0', '-10', 'abc'):
            r = self.client.post(url, {'valor_compra': valor}, format='json')
            self.assertEqual(r.status_code, 400)
