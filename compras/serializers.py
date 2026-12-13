from decimal import Decimal

from django.db import transaction
from rest_framework import serializers

from clientes.models import Cliente

from .models import Compra, ItemCompra

# valor_total é DecimalField(max_digits=10, decimal_places=2)
LIMITE_VALOR_TOTAL = Decimal("99999999.99")


def calcular_total(itens):
    """Soma quantidade x preço de cada item (preço do produto se não vier um)."""
    return sum(
        (i["quantidade"] * i.get("preco_unitario", i["produto"].preco) for i in itens),
        Decimal("0.00"),
    )


class ItemCompraSerializer(serializers.ModelSerializer):
    produto_nome = serializers.CharField(source="produto.nome", read_only=True)
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = ItemCompra
        fields = ["id", "produto", "produto_nome", "quantidade", "preco_unitario", "subtotal"]
        read_only_fields = ["id"]
        # se o preço não for enviado, usamos o preço atual do produto
        extra_kwargs = {"preco_unitario": {"required": False}}

    def validate_produto(self, produto):
        if not produto.disponivel:
            raise serializers.ValidationError(f"O produto '{produto.nome}' está indisponível.")
        return produto


class CompraSerializer(serializers.ModelSerializer):
    cliente_nome = serializers.CharField(source="cliente.nome", read_only=True)
    itens = ItemCompraSerializer(many=True)

    class Meta:
        model = Compra
        fields = [
            "id", "cliente", "cliente_nome", "itens",
            "valor_total", "pontos_gerados", "observacao", "data_compra",
        ]
        # valor_total e pontos_gerados são calculados aqui no servidor
        read_only_fields = ["id", "valor_total", "pontos_gerados", "data_compra"]

    def validate_itens(self, itens):
        if not itens:
            raise serializers.ValidationError("A compra precisa ter pelo menos um item.")
        ids = [item["produto"].pk for item in itens]
        if len(ids) != len(set(ids)):
            raise serializers.ValidationError(
                "O mesmo produto não pode aparecer duas vezes na compra. Some as quantidades."
            )
        return itens

    def validate(self, attrs):
        if calcular_total(attrs["itens"]) > LIMITE_VALOR_TOTAL:
            raise serializers.ValidationError(
                {"itens": "O valor total da compra excede o limite permitido."}
            )
        return attrs

    def create(self, validated_data):
        itens = validated_data.pop("itens")
        total = calcular_total(itens)
        # tudo ou nada: se algo falhar, nem a compra nem os pontos são salvos
        with transaction.atomic():
            # trava a linha do cliente para duas compras simultâneas não se atropelarem
            cliente = Cliente.objects.select_for_update().get(pk=validated_data["cliente"].pk)
            validated_data["cliente"] = cliente
            compra = Compra.objects.create(valor_total=total, **validated_data)  # save() calcula pontos_gerados
            ItemCompra.objects.bulk_create(
                ItemCompra(
                    compra=compra,
                    produto=item["produto"],
                    quantidade=item["quantidade"],
                    preco_unitario=item.get("preco_unitario", item["produto"].preco),
                )
                for item in itens
            )
            cliente.creditar_pontos(compra.pontos_gerados)  # save() recalcula o nível
        return compra


class CompraAtualizarSerializer(CompraSerializer):
    """PUT/PATCH: a compra é um registro histórico, só a observação pode mudar."""

    itens = ItemCompraSerializer(many=True, read_only=True)

    class Meta(CompraSerializer.Meta):
        read_only_fields = [
            "id", "cliente", "valor_total", "pontos_gerados", "data_compra",
        ]

    def validate(self, attrs):
        return attrs  # não há itens para conferir na atualização
