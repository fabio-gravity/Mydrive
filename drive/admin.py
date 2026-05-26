from django.contrib import admin
from .models import Fichier


@admin.register(Fichier)
class FichierAdmin(admin.ModelAdmin):
    list_display = ('nom', 'type_fichier', 'owner', 'taille_lisible', 'date_upload')
    list_filter = ('type_fichier', 'date_upload', 'owner')
    search_fields = ('nom', 'description')
    readonly_fields = ('date_upload', 'taille')
