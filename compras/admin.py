from django.contrib import admin

from .models import Compra, ItemCompra


class ItemCompraInline(admin.TabularInline):
    model = ItemCompra
    extra = 1
    autocomplete_fields = ("produto",)


@admin.register(Compra)
class CompraAdmin(admin.ModelAdmin):
    list_display = ("id", "cliente", "valor_total", "pontos_gerados", "data_compra")
    list_filter = ("data_compra",)
    search_fields = ("cliente__nome", "cliente__email", "observacao")
    readonly_fields = ("pontos_gerados", "data_compra")
    autocomplete_fields = ("cliente",)
    date_hierarchy = "data_compra"
    list_per_page = 20
    inlines = [ItemCompraInline]


@admin.register(ItemCompra)
class ItemCompraAdmin(admin.ModelAdmin):
    list_display = ("compra", "produto", "quantidade", "preco_unitario")
    list_filter = ("produto",)
    search_fields = ("compra__cliente__nome", "produto__nome")
    autocomplete_fields = ("compra", "produto")
    list_per_page = 20
