# Diagrama Entidade-Relacionamento — Cafeteria com Fidelidade (Entrega 2)

```mermaid
erDiagram
    clientes_cliente ||--o{ compras_compra : "realiza (1:N)"
    clientes_cliente ||--o{ resgates_resgate : "efetua (1:N)"
    compras_compra ||--|{ compras_itemcompra : "contem (1:N)"
    produtos_produto ||--o{ compras_itemcompra : "compoe (1:N)"
    produtos_produto |o--o{ resgates_resgate : "premiado em (0..1:N)"

    clientes_cliente {
        bigint id PK
        varchar nome
        varchar email UK "unique case-insensitive"
        varchar telefone
        int pontos "check >= 0"
        varchar nivel "bronze | prata | ouro"
        datetime data_cadastro
    }

    produtos_produto {
        bigint id PK
        varchar nome UK
        longtext descricao
        decimal preco "check >= 0.01"
        boolean disponivel
        datetime criado_em
    }

    compras_compra {
        bigint id PK
        bigint cliente_id FK "PROTECT"
        decimal valor_total
        int pontos_gerados
        varchar observacao
        datetime data_compra
    }

    compras_itemcompra {
        bigint id PK
        bigint compra_id FK "CASCADE"
        bigint produto_id FK "PROTECT"
        int quantidade "check >= 1"
        decimal preco_unitario "preco praticado"
    }

    resgates_resgate {
        bigint id PK
        bigint cliente_id FK "PROTECT"
        bigint produto_id FK "PROTECT (opcional)"
        int pontos_utilizados "check >= 1"
        varchar descricao
        datetime data_resgate
    }
```

## Resumo dos relacionamentos e regras de integridade

| Relação | Cardinalidade | Chave / Tabela | `on_delete` | Regra de negócio |
|---|---|---|---|---|
| `Cliente` → `Compra` | `1:N` | `compras_compra.cliente_id` | `PROTECT` | Impede excluir cliente com histórico de compras (suporta HTTP `409`). |
| `Compra` ↔ `Produto` | `N:N` via `ItemCompra` | `compras_itemcompra` | `CASCADE` (compra) / `PROTECT` (produto) | Registra `quantidade` e `preco_unitario` praticado; impede duplicar o mesmo produto na mesma compra (`produto_unico_por_compra`) e bloqueia excluir produto já vendido. |
| `Cliente` → `Resgate` | `1:N` | `resgates_resgate.cliente_id` | `PROTECT` | Impede excluir cliente com histórico de resgates; `clean()` bloqueia resgate maior que `cliente.pontos`. |
| `Produto` → `Resgate` | `0..1:N` | `resgates_resgate.produto_id` | `PROTECT` | Vínculo opcional ao produto resgatado; impede excluir produto já utilizado em resgate. |
