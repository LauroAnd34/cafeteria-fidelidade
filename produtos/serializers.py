from decimal import Decimal

from rest_framework import serializers

from .models import Produto


class ProdutoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Produto
        fields = ["id", "nome", "descricao", "preco", "disponivel", "criado_em"]
        read_only_fields = ["id", "criado_em"]
        # desliga as checagens automáticas para usar as nossas mensagens
        extra_kwargs = {
            "nome": {"validators": []},
            "preco": {"min_value": None},
        }

    def validate_nome(self, value):
        value = value.strip()
        produtos = Produto.objects.filter(nome__iexact=value)  # ignora maiúsculas
        if self.instance:  # atualização: não comparar o produto com ele mesmo
            produtos = produtos.exclude(pk=self.instance.pk)
        if produtos.exists():
            raise serializers.ValidationError("Já existe um produto com este nome.")
        return value

    def validate_preco(self, value):
        if value < Decimal("0.01"):
            raise serializers.ValidationError("O preço precisa ser maior que zero.")
        return value
