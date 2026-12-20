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

| Método | Rota | O que faz | Status esperado |
|---|---|---|---|
| GET | `/api/clientes/` | lista os clientes | 200 |
| GET | `/api/clientes/?nivel=prata` | filtra por nível (`bronze`, `prata`, `ouro`) | 200; 400 se o nível for inválido |
| GET | `/api/clientes/?search=ana` | busca por parte do nome ou do e-mail | 200 |
| GET | `/api/clientes/?ordering=-pontos` | ordena por `nome`, `pontos` ou `data_cadastro` (com `-` fica decrescente) | 200 |
| GET | `/api/clientes/resumo/` | retorna total de clientes, quantidade por nível e total de pontos | 200 |
| POST | `/api/clientes/` | cadastra um cliente | 201; 400 se os dados forem inválidos |
| GET | `/api/clientes/{id}/` | consulta um cliente | 200; 404 se não existir |
| PUT / PATCH | `/api/clientes/{id}/` | substitui ou edita um cliente | 200; 400/404 |
| DELETE | `/api/clientes/{id}/` | apaga um cliente | 204; 404 se não existir |
| POST | `/api/clientes/{id}/adicionar_pontos/` | soma pontos de uma compra | 200; 400/404 |

### Ação extra: adicionar pontos

1 ponto a cada R$ 10,00, arredondando para baixo (R$ 57,90 = 5 pontos). O nível é atualizado na hora.

```http
POST /api/clientes/1/adicionar_pontos/
Content-Type: application/json

{"valor_compra": 57.90}
```

Resposta: o cliente atualizado, com o campo extra `pontos_ganhos`. Se `valor_compra` faltar, for zero, negativo ou não for número, a resposta é 400.

### Resumo dos clientes

```http
GET /api/clientes/resumo/
```

Exemplo de resposta:

```json
{
  "total_clientes": 4,
  "por_nivel": {
    "bronze": 2,
    "prata": 1,
    "ouro": 1
  },
  "total_pontos": 509
}
```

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

## Entrega 2 — infraestrutura, API e banco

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

As novas rotas, regras e exemplos estão integrados à `main`. A API de `clientes` continua disponível junto com os recursos novos.

### Divisão de implementação

| Responsável | Entregas |
|---|---|
| Lauro Andrade — líder/infra | Docker, MySQL, variáveis de ambiente, configuração do Django, revisão dos PRs e integração final. |
| Izaque de Brito Silva — banco/admin | Models, migrations, Django Admin e diagrama ER. |
| Felipe Robledo Carvalho Torres — API/regras | Serializers, ViewSets, rotas, filtros, cálculo de pontos e resposta `409` para registros em uso. |
| Allan Lima Alves — testes/docs | Testes das novas rotas e regras, atualização do README e exemplos de requisições. |

> Observação sobre a formação: Caio Eduardo Lima Araújo não participou da Entrega 2; não respondeu às mensagens nem procurou o grupo durante a organização e execução das tarefas. Por isso, não há commits dele nem uma atribuição de tarefa em seu nome neste repositório.

### Fluxo de integração

Cada integrante deve trabalhar em uma branch própria e abrir um Pull Request para `main`. Antes do merge, execute:

```bash
python manage.py check
python manage.py test
python manage.py makemigrations --check
```

Depois de clonar, rode `python manage.py migrate` para criar todas as tabelas no MySQL. O diagrama ER está em [`docs/diagrama_er.md`](docs/diagrama_er.md).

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
| Lauro Andrade Silva (líder) | Infraestrutura Docker/MySQL, integração, revisão e documentação final |
| Izaque de Brito Silva | Apresentação de sexta, busca (`?search=`), ordenação (`?ordering=`) e testes extras |
| Allan Lima Alves | Modelo `Cliente` + admin + migrations |
| Felipe Robledo Carvalho Torres | Serializer, validações (e-mail único, pontos ≥ 0) e filtro `?nivel=` |

Fluxo: cada pessoa trabalha numa branch própria e abre um Pull Request para a `main`; o líder revisa e faz o merge.

## Evidências e validação

O banco foi executado com MySQL 8.0 em Docker usando o usuário da aplicação (`desafio_user`). As tabelas da Entrega 2 são criadas pelas migrations dos apps `produtos`, `compras` e `resgates`; o diagrama entidade-relacionamento está em [`docs/diagrama_er.md`](docs/diagrama_er.md).

### Evidências visuais

![Tabelas do banco no DBeaver](docs/dbeaver-tabelas.png)

![Diagrama ER no DBeaver](docs/dbeaver-diagrama.png)

Validações executadas no ambiente local:

```text
docker compose config       OK
container mysql-desafio     healthy
python manage.py check      OK
python manage.py migrate    OK
python manage.py test       63 testes aprovados
python manage.py makemigrations --check  OK
```

## Entrega 2 — API, testes e documentação

A Entrega 2 inclui os models, migrations, Admin, API REST, regras de pontos, filtros e testes das novas entidades. O diagrama entidade-relacionamento está em [`docs/diagrama_er.md`](docs/diagrama_er.md).

### Endpoints da Entrega 2

| Método | Rota | Descrição | Status esperado |
|---|---|---|---|
| GET | `/api/produtos/` | Lista produtos. | 200 |
| POST | `/api/produtos/` | Cadastra produtos. | 201; 400 se os dados forem inválidos |
| GET | `/api/produtos/{id}/` | Consulta um produto. | 200; 404 |
| PATCH/PUT | `/api/produtos/{id}/` | Altera um produto. | 200; 400/404 |
| DELETE | `/api/produtos/{id}/` | Remove um produto. | 204; 409 se estiver em uso |
| GET | `/api/compras/` | Lista compras. | 200 |
| POST | `/api/compras/` | Registra compras com seus itens. | 201; 400 se os dados forem inválidos |
| GET | `/api/compras/{id}/` | Consulta uma compra. | 200; 404 |
| PATCH/PUT | `/api/compras/{id}/` | Altera uma compra. | 200; 400/404 |
| DELETE | `/api/compras/{id}/` | Remove uma compra. | 204; 404 |
| GET | `/api/resgates/` | Lista resgates de pontos. | 200 |
| POST | `/api/resgates/` | Registra um resgate. | 201; 400 se o saldo for insuficiente |
| GET | `/api/resgates/{id}/` | Consulta um resgate. | 200; 404 |
| PATCH/PUT | `/api/resgates/{id}/` | Altera um resgate. | 200; 400/404 |
| DELETE | `/api/resgates/{id}/` | Remove um resgate. | 204; 404 |

Filtros disponíveis:

```text
/api/produtos/?disponivel=true&preco_min=5&preco_max=20&search=cafe&ordering=-preco
/api/compras/?cliente=1
/api/compras/?produto=3
/api/resgates/?cliente=1
/api/resgates/?produto=3
```

Uma coleção opcional de requisições para importar no Postman ou Insomnia está em [`docs/colecao-api.json`](docs/colecao-api.json).

### Exemplos de JSON

Cadastrar um produto:

```json
{
  "nome": "Café expresso",
  "descricao": "Café curto",
  "preco": "8.00",
  "disponivel": true
}
```

Registrar uma compra. O servidor calcula `valor_total`, `pontos_gerados` e atualiza os pontos do cliente:

```json
{
  "cliente": 1,
  "itens": [
    {"produto": 1, "quantidade": 2},
    {"produto": 2, "quantidade": 1, "preco_unitario": "12.50"}
  ],
  "observacao": "pedido para viagem"
}
```

Registrar um resgate:

```json
{
  "cliente": 1,
  "produto": 1,
  "pontos_utilizados": 10,
  "descricao": "Café grátis"
}
```

Uma compra soma pontos conforme o valor total. Um resgate desconta pontos e retorna `400` quando o saldo é insuficiente. Exclusões de clientes ou produtos que possuam registros protegidos retornam `409`.

### Testes

A suíte cobre cadastro, filtros, ordenação, validações, compras, cálculo e estorno de pontos, resgates, saldo insuficiente, exclusões protegidas e respostas `404`/`409`.

Execute:

```bash
python manage.py check
python manage.py makemigrations --check
python manage.py test
```
