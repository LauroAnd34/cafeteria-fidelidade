# Validação da Entrega 2

## Banco

O MySQL 8.0 é iniciado pelo `docker-compose.yml` no serviço `db`, com o container `mysql-desafio`. A aplicação usa o usuário `desafio_user`, sem utilizar `root`.

Tabelas principais criadas pelas migrations:

```text
clientes_cliente
produtos_produto
compras_compra
compras_itemcompra
resgates_resgate
```

## Comandos executados

```bash
docker compose config
docker compose up -d
python manage.py check
python manage.py migrate
python manage.py makemigrations --check
python manage.py test
```

Resultado: container saudável, nenhuma migration pendente e 63 testes aprovados.

## Diagrama

O diagrama ER da modelagem está em [`diagrama_er.md`](diagrama_er.md).
