# Grupo 30 – Cafeteria com Fidelidade

API em Django REST Framework onde a cafeteria cadastra clientes e dá pontos de fidelidade a cada compra.

## Como rodar

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # opcional, para usar o /admin
python manage.py runserver
```

Abra <http://127.0.0.1:8000/api/clientes/> (o DRF mostra uma página para testar no navegador).

Testes: `python manage.py test`

## Recurso principal: `clientes`

| Campo | Tipo | Regra |
|---|---|---|
| `nome` | texto | obrigatório |
| `email` | e-mail | **único** |
| `telefone` | texto | opcional |
| `pontos` | inteiro | **não pode ser negativo** (começa em 0) |
| `nivel` | bronze / prata / ouro | calculado sozinho pelos pontos (só leitura) |
| `data_cadastro` | data/hora | automático (só leitura) |

Nível: **bronze** até 99 pontos, **prata** a partir de 100 e **ouro** a partir de 300.

## Rotas

| Método | Rota | O que faz |
|---|---|---|
| GET | `/api/clientes/` | lista os clientes |
| GET | `/api/clientes/?nivel=prata` | filtra por nível (`bronze`, `prata`, `ouro`) |
| POST | `/api/clientes/` | cadastra um cliente |
| GET / PUT / PATCH / DELETE | `/api/clientes/{id}/` | ver, editar e apagar um cliente |
| POST | `/api/clientes/{id}/adicionar_pontos/` | soma pontos de uma compra |

### Ação extra: adicionar pontos

1 ponto a cada R$ 10,00, arredondando para baixo (R$ 57,90 = 5 pontos). O nível é atualizado na hora.

```http
POST /api/clientes/1/adicionar_pontos/
Content-Type: application/json

{"valor_compra": 57.90}
```

Resposta: o cliente atualizado, com o campo extra `pontos_ganhos`. Se `valor_compra` faltar, for zero, negativo ou não for número, a resposta é 400.

## Estrutura

```
config/            configurações do projeto (settings, urls)
clientes/
  models.py        modelo Cliente + regra do nível
  admin.py         cadastro no /admin
  serializers.py   validações (e-mail único, pontos >= 0, valor_compra > 0)
  filters.py       filtro ?nivel=
  views.py         ViewSet + ação adicionar_pontos
  urls.py          rotas do app
  tests.py         testes automáticos
```

## Equipe e divisão do trabalho

| Integrante | Parte |
|---|---|
| Lauro Andrade Silva (líder) | Repositório, revisão e merge dos PRs, testes automáticos, ajudar quem travar |
| Izaque de Brito Silva | Apresentação de sexta (roteiro e demonstração) + exemplos de uso no README |
| Allan Lima Alves | Modelo `Cliente` + admin + migrations |
| Felipe Robledo Carvalho Torres | Serializer, validações (e-mail único, pontos ≥ 0) e filtro `?nivel=` |
| Caio Eduardo Lima Araújo | Rotas, views e a ação `adicionar_pontos` (pontos e nível) |

Fluxo: cada pessoa trabalha numa branch própria e abre um Pull Request para a `main`; o líder revisa e faz o merge.

## Prévia da Entrega 2

Novos apps/recursos previstos: `Compra`, `Produto` e `Resgate`. A ideia é que uma `Compra` chame a mesma regra de `adicionar_pontos` e que o `Resgate` desconte pontos (sem deixar ficar negativo).
