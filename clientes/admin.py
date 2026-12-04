from django.contrib import admin

from .models import Cliente


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("nome", "email", "telefone", "pontos", "nivel", "data_cadastro")
    list_filter = ("nivel",)
    search_fields = ("nome", "email", "telefone")
    readonly_fields = ("nivel", "data_cadastro")
    date_hierarchy = "data_cadastro"
    list_per_page = 20