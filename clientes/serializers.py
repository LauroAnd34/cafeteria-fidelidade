from decimal import Decimal

from rest_framework import serializers

from .models import Cliente


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ['id', 'nome', 'email', 'telefone', 'pontos', 'nivel', 'data_cadastro']
        read_only_fields = ['id', 'nivel', 'data_cadastro']

    def validate_pontos(self, value):
        if value < 0:
            raise serializers.ValidationError('Os pontos não podem ser negativos.')
        return value


class AdicionarPontosSerializer(serializers.Serializer):
    valor_compra = serializers.DecimalField(max_digits=10, decimal_places=2, min_value=Decimal('0.01'))
