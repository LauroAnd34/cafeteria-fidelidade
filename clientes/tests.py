from django.core.exceptions import ValidationError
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

    def test_email_unico_ignora_maiusculas(self):
        r = self.client.post('/api/clientes/', {'nome': 'Ana 2', 'email': 'ANA@Email.com'}, format='json')
        self.assertEqual(r.status_code, 400)
        self.assertEqual(str(r.data['email'][0]), 'Já existe um cliente com este e-mail.')

    def test_editar_cliente_mantendo_o_mesmo_email(self):
        r = self.client.patch(f'/api/clientes/{self.cliente.id}/', {'nome': 'Ana Maria', 'email': 'ana@email.com'}, format='json')
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['nome'], 'Ana Maria')

    def test_email_unico_tambem_no_admin(self):
        with self.assertRaises(ValidationError):
            Cliente(nome='Ana 3', email='Ana@EMAIL.com').full_clean()

    def test_cliente_inexistente_404_em_portugues(self):
        r = self.client.get('/api/clientes/999/')
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.data['detail'], 'Cliente não encontrado.')

    def test_pontos_nao_negativos(self):
        r = self.client.post('/api/clientes/', {'nome': 'Caio', 'email': 'caio@email.com', 'pontos': -5}, format='json')
        self.assertEqual(r.status_code, 400)
        self.assertIn('pontos', r.data)

    def test_filtro_por_nivel(self):
        Cliente.objects.create(nome='Davi', email='davi@email.com', pontos=150)
        r = self.client.get('/api/clientes/?nivel=prata')
        self.assertEqual(r.status_code, 200)
        self.assertEqual([c['nome'] for c in r.data["results"]], ['Davi'])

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

    def test_nivel_e_recalculado_ao_salvar_cliente(self):
        self.cliente.pontos = 300
        self.cliente.save()
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.nivel, 'ouro')

    def test_cadastro_sem_email_retorna_400(self):
        r = self.client.post('/api/clientes/', {'nome': 'Sem e-mail'}, format='json')
        self.assertEqual(r.status_code, 400)
        self.assertIn('email', r.data)

    def test_ordenacao_por_nome_crescente(self):
        Cliente.objects.create(nome='Zeca', email='zeca@email.com')
        Cliente.objects.create(nome='Bruna', email='bruna@email.com')
        r = self.client.get('/api/clientes/?ordering=nome')
        self.assertEqual(r.status_code, 200)
        self.assertEqual([c['nome'] for c in r.data["results"]], ['Ana', 'Bruna', 'Zeca'])

    def test_valor_compra_invalido(self):
        url = f'/api/clientes/{self.cliente.id}/adicionar_pontos/'
        for valor in ('0', '-10', 'abc'):
            r = self.client.post(url, {'valor_compra': valor}, format='json')
            self.assertEqual(r.status_code, 400)

    def test_listar_clientes(self):
        Cliente.objects.create(nome='Bruno', email='bruno@email.com')
        r = self.client.get('/api/clientes/')
        self.assertEqual(r.status_code, 200)
        self.assertEqual([c['nome'] for c in r.data["results"]], ['Ana', 'Bruno'])

    def test_atualizar_telefone_e_normalizar_email(self):
        r = self.client.patch(
            f'/api/clientes/{self.cliente.id}/',
            {'telefone': '98988887777', 'email': '  ANA.SILVA@Email.COM  '},
            format='json',
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['telefone'], '98988887777')
        self.assertEqual(r.data['email'], 'ana.silva@email.com')

    def test_remover_cliente_retorna_204(self):
        r = self.client.delete(f'/api/clientes/{self.cliente.id}/')
        self.assertEqual(r.status_code, 204)
        self.assertEqual(self.client.get(f'/api/clientes/{self.cliente.id}/').status_code, 404)

    def test_compra_abaixo_de_dez_reais_nao_soma_pontos(self):
        r = self.client.post(
            f'/api/clientes/{self.cliente.id}/adicionar_pontos/',
            {'valor_compra': '9.90'},
            format='json',
        )
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data['pontos_ganhos'], 0)
        self.assertEqual(r.data['pontos'], 0)

    def test_filtro_nivel_invalido_retorna_400(self):
        r = self.client.get('/api/clientes/?nivel=diamante')
        self.assertEqual(r.status_code, 400)

    def test_editar_email_para_outro_ja_existente_retorna_400(self):
        outro = Cliente.objects.create(nome='Davi', email='davi@email.com')
        r = self.client.patch(f'/api/clientes/{outro.id}/', {'email': 'ANA@email.com'}, format='json')
        self.assertEqual(r.status_code, 400)
        self.assertIn('email', r.data)

    def test_nao_permite_forcar_nivel_no_cadastro(self):
        r = self.client.post(
            '/api/clientes/',
            {'nome': 'Eva', 'email': 'eva@email.com', 'nivel': 'ouro'},
            format='json',
        )
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data['nivel'], 'bronze')

    def test_busca_por_nome_ou_email(self):
        Cliente.objects.create(nome='Davi', email='davi@cafeteria.com')
        por_nome = self.client.get('/api/clientes/?search=davi')
        por_email = self.client.get('/api/clientes/?search=ana@email.com')
        self.assertEqual(por_nome.status_code, 200)
        self.assertEqual([c['nome'] for c in por_nome.data["results"]], ['Davi'])
        self.assertEqual([c['nome'] for c in por_email.data["results"]], ['Ana'])

    def test_ordenacao_por_pontos_decrescente(self):
        Cliente.objects.create(nome='Bruno', email='bruno@email.com', pontos=120)
        Cliente.objects.create(nome='Clara', email='clara@email.com', pontos=350)
        r = self.client.get('/api/clientes/?ordering=-pontos')
        self.assertEqual(r.status_code, 200)
        self.assertEqual([c['nome'] for c in r.data["results"]], ['Clara', 'Bruno', 'Ana'])

    def test_adicionar_pontos_cliente_inexistente_404(self):
        r = self.client.post('/api/clientes/999/adicionar_pontos/', {'valor_compra': '20.00'}, format='json')
        self.assertEqual(r.status_code, 404)
        self.assertEqual(r.data['detail'], 'Cliente não encontrado.')
