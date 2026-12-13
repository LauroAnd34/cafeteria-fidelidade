from django.contrib import admin

from .models import Resgate


@admin.register(Resgate)
class ResgateAdmin(admin.ModelAdmin):
    list_display = ("id", "cliente", "produto", "pontos_utilizados", "data_resgate")
    list_filter = ("data_resgate",)
    search_fields = ("cliente__nome", "cliente__email", "produto__nome", "descricao")
    readonly_fields = ("data_resgate",)
    autocomplete_fields = ("cliente", "produto")
    date_hierarchy = "data_resgate"
    list_per_page = 20
