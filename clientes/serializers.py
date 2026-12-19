import re
from decimal import Decimal

from rest_framework import serializers

from .models import Cliente


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ['id', 'nome', 'email', 'telefone', 'pontos', 'nivel', 'data_cadastro']
        read_only_fields = ['id', 'nivel', 'data_cadastro']
        # desliga as checagens automáticas para usar as nossas mensagens
        extra_kwargs = {
            'email': {'validators': []},
            'pontos': {'min_value': None},
        }

    def validate_email(self, value):
        value = value.strip().lower()
        clientes = Cliente.objects.filter(email__iexact=value)  # ignora maiúsculas
        if self.instance:  # é uma atualização: não comparar o cliente com ele mesmo
            clientes = clientes.exclude(pk=self.instance.pk)
        if clientes.exists():
            raise serializers.ValidationError('Já existe um cliente com este e-mail.')
        return value

    def validate_pontos(self, value):
        if value < 0:
            raise serializers.ValidationError('Os pontos não podem ser negativos.')
        return value

    def validate_telefone(self, value):
        if not value:
            return value
        if not re.fullmatch(r'\d{10,11}', value):
            raise serializers.ValidationError(
                'Informe somente números, com DDD (10 ou 11 dígitos).'
            )
        return value

class AdicionarPontosSerializer(serializers.Serializer):
    valor_compra = serializers.DecimalField(
        max_digits=10, decimal_places=2, min_value=Decimal('0.01'),
        error_messages={'min_value': 'O valor da compra precisa ser maior que zero.'},
    )
