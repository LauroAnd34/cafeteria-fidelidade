
from django.db import transaction
from rest_framework import serializers

from clientes.models import Cliente

from .models import Resgate


class ResgateSerializer(serializers.ModelSerializer):
    cliente_nome = serializers.CharField(source="cliente.nome", read_only=True)
    produto_nome = serializers.CharField(
        source="produto.nome", read_only=True, default=None
    )

    class Meta:
        model = Resgate
        fields = [
            "id",
            "cliente",
            "cliente_nome",
            "produto",
            "produto_nome",
            "pontos_utilizados",
            "descricao",
            "data_resgate",
        ]
        read_only_fields = ["id", "data_resgate"]

    def validate_produto(self, produto):
        if produto is not None and not produto.disponivel:
            raise serializers.ValidationError(
                f"O produto '{produto.nome}' está indisponível."
            )
        return produto

    def create(self, validated_data):
        with transaction.atomic():
            cliente = Cliente.objects.select_for_update().get(
                pk=validated_data["cliente"].pk
            )

            try:
                cliente.debitar_pontos(validated_data["pontos_utilizados"])
            except ValueError:
                raise serializers.ValidationError(
                    {
                        "pontos_utilizados": [
                            "Saldo de pontos insuficiente para este resgate."
                        ]
                    }
                )

            validated_data["cliente"] = cliente
            return super().create(validated_data)


class ResgateAtualizarSerializer(ResgateSerializer):
    """PUT/PATCH: o resgate já descontou os pontos, só a descrição pode mudar."""

    class Meta(ResgateSerializer.Meta):
        read_only_fields = [
            "id",
            "cliente",
            "produto",
            "pontos_utilizados",
            "data_resgate",
        ]
