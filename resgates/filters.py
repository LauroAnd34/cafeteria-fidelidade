from django_filters import rest_framework as filters

from clientes.models import Cliente
from produtos.models import Produto

from .models import Resgate


class ResgateFilter(filters.FilterSet):
    """?cliente=1 (resgates do cliente) e ?produto=3 (resgates do produto)"""

    cliente = filters.ModelChoiceFilter(queryset=Cliente.objects.all())
    produto = filters.ModelChoiceFilter(queryset=Produto.objects.all())

    class Meta:
        model = Resgate
        fields = ["cliente", "produto"]
