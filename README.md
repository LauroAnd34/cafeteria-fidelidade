# Grupo 30 – Cafeteria com Fidelidade

API em Django REST Framework onde a cafeteria cadastra clientes e dá pontos de fidelidade a cada compra.

## Como rodar

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/Mac: source .venv/bin/activate
# Windows (PowerShell)
Copy-Item .env.example .env
# Linux/macOS
cp .env.example .env
pip install -r requirements.txt
docker compose up -d
python manage.py migrate
python manage.py createsuperuser   # opcional, para usar o /admin
python manage.py runserver
```

Abra <http://127.0.0.1:8000/api/clientes/> (o DRF mostra uma página para testar no navegador).

Testes: `python manage.py check && python manage.py test`

Sem configurar nada, o projeto roda em modo de desenvolvimento. Para colocar no ar, defina as variáveis de ambiente:

| Variável | Exemplo | Para quê |
|---|---|---|
| `DJANGO_DEBUG` | `0` | desliga o modo de desenvolvimento e liga as proteções de HTTPS |
| `DJANGO_SECRET_KEY` | uma chave aleatória longa | chave secreta (a padrão é só para desenvolvimento) |
| `DJANGO_ALLOWED_HOSTS` | `meusite.com` | endereços que podem acessar a API |

## Recurso principal: `clientes`

| Campo | Tipo | Regra |
|---|---|---|
| `nome` | texto | obrigatório |
| `email` | e-mail | **único** (sem diferenciar maiúsculas, na API e no /admin) |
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
| GET | `/api/clientes/?search=ana` | busca por parte do nome ou do e-mail |
| GET | `/api/clientes/?ordering=-pontos` | ordena por `nome`, `pontos` ou `data_cadastro` (com `-` fica decrescente) |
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

## Exemplos de uso

Com o servidor rodando (`python manage.py runserver`). Dá para testar pelo navegador (página do DRF), pelo Postman/Insomnia ou com `curl`:

**1. Cadastrar um cliente** (começa com 0 pontos e nível bronze)

```bash
curl -X POST http://127.0.0.1:8000/api/clientes/ -H "Content-Type: application/json" \
  -d '{"nome": "Ana Souza", "email": "ana@email.com", "telefone": "98999990000"}'
```
```json
{"id": 1, "nome": "Ana Souza", "email": "ana@email.com", "telefone": "98999990000", "pontos": 0, "nivel": "bronze", "data_cadastro": "2026-12-03T08:49:57-03:00"}
```

**2. Listar todos**, **filtrar por nível**, **buscar** e **ordenar**

```bash
curl http://127.0.0.1:8000/api/clientes/
curl "http://127.0.0.1:8000/api/clientes/?nivel=prata"
curl "http://127.0.0.1:8000/api/clientes/?search=ana"
curl "http://127.0.0.1:8000/api/clientes/?ordering=-pontos"   # quem tem mais pontos primeiro
```

**3. Registrar uma compra de R$ 57,90** (ganha 5 pontos)

```bash
curl -X POST http://127.0.0.1:8000/api/clientes/1/adicionar_pontos/ -H "Content-Type: application/json" \
  -d '{"valor_compra": 57.90}'
```
```json
{"id": 1, "nome": "Ana Souza", "pontos": 5, "nivel": "bronze", "pontos_ganhos": 5, "...": "..."}
```

Com R$ 1.000,00 em compras o cliente chega a 100 pontos e vira **prata**; com R$ 3.000,00 chega a 300 e vira **ouro**.

**4. Editar** (só o telefone) e **apagar**

```bash
curl -X PATCH http://127.0.0.1:8000/api/clientes/1/ -H "Content-Type: application/json" -d '{"telefone": "98988887777"}'
curl -X DELETE http://127.0.0.1:8000/api/clientes/1/        # resposta 204 (sem conteúdo)
```

**5. Erros tratados**

| Situação | Código | Resposta |
|---|---|---|
| E-mail já cadastrado (mesmo com maiúsculas, ex.: `ANA@email.com`) | 400 | `{"email": ["Já existe um cliente com este e-mail."]}` |
| Pontos negativos (`"pontos": -5`) | 400 | `{"pontos": ["Os pontos não podem ser negativos."]}` |
| Compra com valor zero ou negativo | 400 | `{"valor_compra": ["O valor da compra precisa ser maior que zero."]}` |
| Cliente que não existe (`/api/clientes/99/`) | 404 | `{"detail": "Cliente não encontrado."}` |

## Entrega 2 — infraestrutura e próximos recursos

Esta entrega está sendo preparada para trabalhar com MySQL 8.0 em Docker. A configuração de infraestrutura já está disponível na branch `main`:

- `docker-compose.yml`: inicia o MySQL 8.0, cria o banco e o usuário da aplicação, mantém um volume persistente e verifica a saúde do serviço.
- `.env.example`: modelo das variáveis necessárias, sem credenciais reais.
- `config/settings.py`: lê o `.env` com `python-dotenv` e conecta o Django ao MySQL usando `utf8mb4`.
- `requirements.txt`: inclui `mysqlclient` e `python-dotenv`.

### Como iniciar o banco da Entrega 2

Na raiz do projeto, copie `.env.example` para `.env`, ajuste as senhas se necessário e execute:

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
docker compose up -d
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Para conferir o estado do banco:

```bash
docker compose ps
docker compose logs db
```

O `.env` contém credenciais locais e não deve ser enviado ao GitHub. O arquivo correto para compartilhar com a equipe é o `.env.example`.

### Escopo funcional da Entrega 2

| Recurso | Objetivo |
|---|---|
| `Produto` | Cadastrar produtos da cafeteria, com nome, preço e disponibilidade. |
| `Compra` | Registrar uma compra vinculada a um cliente e calcular os pontos correspondentes. |
| `ItemCompra` | Relacionar produtos e compras, registrando quantidade e preço praticado. |
| `Resgate` | Registrar o uso de pontos sem permitir saldo negativo. |

As rotas e os exemplos de JSON da Entrega 2 devem ser documentados quando a implementação da API for integrada à `main`. Até essa integração, a API de `clientes` continua sendo a referência funcional da Entrega 1.

### Divisão de implementação

| Responsável | Entregas |
|---|---|
| Lauro Andrade — líder/infra | Docker, MySQL, variáveis de ambiente, configuração do Django, revisão dos PRs e integração final. |
| Pessoa 2 — banco/admin | Models, migrations, Django Admin e diagrama ER. |
| Pessoa 3 — API/regras | Serializers, ViewSets, rotas, filtros, cálculo de pontos e resposta `409` para registros em uso. |
| Pessoa 4 — testes/docs | Testes das novas rotas e regras, atualização do README e exemplos de requisições. |

### Fluxo de integração

Cada integrante deve trabalhar em uma branch própria e abrir um Pull Request para `main`. Antes do merge, execute:

```bash
python manage.py check
python manage.py test
python manage.py makemigrations --check
```

Depois que os novos models forem integrados, rode `python manage.py migrate` novamente e atualize o diagrama ER e os exemplos da API neste README.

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
| Lauro Andrade Silva (líder) | Repositório, revisão e merge dos PRs, rotas, views e a ação `adicionar_pontos`, testes automáticos |
| Izaque de Brito Silva | Apresentação de sexta, busca (`?search=`), ordenação (`?ordering=`) e testes extras |
| Allan Lima Alves | Modelo `Cliente` + admin + migrations |
| Felipe Robledo Carvalho Torres | Serializer, validações (e-mail único, pontos ≥ 0) e filtro `?nivel=` |

Fluxo: cada pessoa trabalha numa branch própria e abre um Pull Request para a `main`; o líder revisa e faz o merge.

## Prévia da Entrega 2

Novos apps/recursos previstos: `Compra`, `Produto` e `Resgate`. A ideia é que uma `Compra` chame a mesma regra de `adicionar_pontos` e que o `Resgate` desconte pontos (sem deixar ficar negativo).

## Testes e documentação da Entrega 2

Antes de integrar os PRs das novas entidades, a suíte existente cobre o cadastro de clientes, validações de e-mail e pontos, filtros, busca, ordenação, cálculo de pontos, atualização e exclusão.

Depois que os models e ViewSets forem publicados, a Parte 4 deve acrescentar testes para:

- `GET`, `POST`, `PATCH` e `DELETE` de `/api/produtos/`;
- `GET`, `POST`, `PATCH` e `DELETE` de `/api/compras/`;
- `GET`, `POST`, `PATCH` e `DELETE` de `/api/resgates/`;
- filtros por cliente, por exemplo `?cliente=1`;
- cálculo e atualização dos pontos do cliente ao registrar uma compra;
- rejeição de resgate quando o saldo de pontos for insuficiente;
- resposta HTTP `409` ao tentar apagar um registro que ainda esteja sendo usado por outro registro;
- validações de campos obrigatórios, valores negativos, quantidades inválidas e IDs inexistentes.

Com a implementação integrada, os testes devem ser executados com:

```bash
python manage.py check
python manage.py makemigrations --check
python manage.py test
```

Os exemplos de JSON, as rotas finais e as imagens do DBeaver devem ser atualizados neste README somente após a conferência do contrato real da API e das tabelas criadas pelas migrations.
