from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
import os


def user_directory_path(instance, filename):
    """Stocke les fichiers dans media/user_<id>/filename"""
    return f'user_{instance.owner.id}/{filename}'


class Fichier(models.Model):
    TYPE_CHOICES = [
        ('image', 'Image'),
        ('video', 'Vidéo'),
        ('document', 'Document'),
        ('autre', 'Autre'),
    ]

    nom = models.CharField(max_length=255)
    fichier = models.FileField(upload_to=user_directory_path)
    type_fichier = models.CharField(max_length=20, choices=TYPE_CHOICES, default='autre')
    taille = models.BigIntegerField(default=0)  # en octets
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fichiers')
    date_upload = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['-date_upload']

    def __str__(self):
        return self.nom

    def save(self, *args, **kwargs):
        # Détection automatique du type
        if self.fichier:
            ext = os.path.splitext(self.fichier.name)[1].lower()
            if ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.svg']:
                self.type_fichier = 'image'
            elif ext in ['.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv', '.wmv']:
                self.type_fichier = 'video'
            elif ext in ['.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx', '.txt', '.odt']:
                self.type_fichier = 'document'
            else:
                self.type_fichier = 'autre'
            
            # Stocke la taille
            if hasattr(self.fichier, 'size'):
                self.taille = self.fichier.size
        
        super().save(*args, **kwargs)

    def taille_lisible(self):
        """Renvoie la taille au format lisible (Ko, Mo, Go)"""
        size = self.taille
        for unit in ['o', 'Ko', 'Mo', 'Go', 'To']:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} Po"

    def extension(self):
        return os.path.splitext(self.fichier.name)[1].lower().replace('.', '')

    def delete(self, *args, **kwargs):
        # Supprime le fichier physique en même temps
        if self.fichier:
            if os.path.isfile(self.fichier.path):
                os.remove(self.fichier.path)
        super().delete(*args, **kwargs)
