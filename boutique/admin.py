from django.contrib import admin
from django.utils.html import format_html

from .models import Message, Produit


@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):
    list_display = ('apercu', 'nom', 'prix', 'proprietaire', 'date_ajout')
    list_display_links = ('nom',)
    search_fields = ('nom', 'description', 'proprietaire__username')
    list_filter = ('date_ajout',)
    date_hierarchy = 'date_ajout'
    readonly_fields = ('date_ajout', 'apercu')
    fields = ('nom', 'description', 'prix', 'image', 'proprietaire', 'apercu', 'date_ajout')

    @admin.display(description='Aperçu')
    def apercu(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" alt="{}" style="height:56px;width:56px;object-fit:cover;border-radius:10px;" />',
                obj.image.url,
                obj.nom,
            )
        return '—'


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('expediteur', 'destinataire', 'produit', 'date_envoi', 'lu')
    list_display_links = ('expediteur',)
    search_fields = ('corps', 'expediteur__username', 'destinataire__username', 'produit__nom')
    list_filter = ('lu', 'date_envoi')
    date_hierarchy = 'date_envoi'
    readonly_fields = ('date_envoi',)
