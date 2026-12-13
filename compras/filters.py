from django_filters import rest_framework as filters

from clientes.models import Cliente
from produtos.models import Produto

from .models import Compra


class CompraFilter(filters.FilterSet):
    """?cliente=1 (compras do cliente) e ?produto=3 (compras que têm o produto)"""

    cliente = filters.ModelChoiceFilter(queryset=Cliente.objects.all())
    produto = filters.ModelChoiceFilter(
        field_name="itens__produto", queryset=Produto.objects.all(), distinct=True
    )

    class Meta:
        model = Compra
        fields = ["cliente", "produto"]
