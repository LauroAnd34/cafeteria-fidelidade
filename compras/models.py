from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from clientes.models import Cliente
from produtos.models import Produto


class Compra(models.Model):
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name="compras",
    )
    produtos = models.ManyToManyField(
        Produto,
        through="ItemCompra",
        related_name="compras",
    )
    valor_total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    pontos_gerados = models.PositiveIntegerField(default=0, editable=False)
    observacao = models.CharField(max_length=255, blank=True)
    data_compra = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-data_compra"]
        verbose_name = "Compra"
        verbose_name_plural = "Compras"

    def __str__(self):
        return f"Compra #{self.pk or 'nova'} - {self.cliente.nome} (R$ {self.valor_total:.2f})"

    @staticmethod
    def calcular_pontos(valor_total):
        """Mantem a regra de 1 ponto a cada R$ 10,00 arredondado para baixo."""
        return int(Decimal(valor_total) // 10)

    def save(self, *args, **kwargs):
        self.pontos_gerados = self.calcular_pontos(self.valor_total)
        super().save(*args, **kwargs)


class ItemCompra(models.Model):
    compra = models.ForeignKey(
        Compra,
        on_delete=models.CASCADE,
        related_name="itens",
    )
    produto = models.ForeignKey(
        Produto,
        on_delete=models.PROTECT,
        related_name="itens_compra",
    )
    quantidade = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    preco_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )

    class Meta:
        ordering = ["id"]
        verbose_name = "Item da compra"
        verbose_name_plural = "Itens da compra"
        constraints = [
            models.UniqueConstraint(
                fields=["compra", "produto"],
                name="produto_unico_por_compra",
            ),
        ]

    def __str__(self):
        return f"{self.quantidade}x {self.produto.nome}"

    @property
    def subtotal(self):
        return self.quantidade * self.preco_unitario

    def save(self, *args, **kwargs):
        if self.preco_unitario is None and self.produto_id:
            self.preco_unitario = self.produto.preco
        super().save(*args, **kwargs)
