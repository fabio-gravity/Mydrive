from django.urls import path
from . import views

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('upload/', views.upload, name='upload'),
    path('fichier/<int:fichier_id>/', views.detail, name='detail'),
    path('fichier/<int:fichier_id>/telecharger/', views.telecharger, name='telecharger'),
    path('fichier/<int:fichier_id>/supprimer/', views.supprimer, name='supprimer'),
]
