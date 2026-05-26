from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, Http404
from django.db.models import Q, Sum
from .models import Fichier
from .forms import FichierForm


@login_required
def accueil(request):
    """Page d'accueil avec liste des fichiers"""
    filtre = request.GET.get('type', 'all')
    recherche = request.GET.get('q', '')

    fichiers = Fichier.objects.filter(owner=request.user)

    if filtre != 'all':
        fichiers = fichiers.filter(type_fichier=filtre)

    if recherche:
        fichiers = fichiers.filter(
            Q(nom__icontains=recherche) | Q(description__icontains=recherche)
        )

    # Stats
    total_fichiers = Fichier.objects.filter(owner=request.user).count()
    total_taille = Fichier.objects.filter(owner=request.user).aggregate(
        total=Sum('taille'))['total'] or 0

    # Formatage taille totale
    taille_lisible = total_taille
    for unit in ['o', 'Ko', 'Mo', 'Go', 'To']:
        if taille_lisible < 1024:
            taille_str = f"{taille_lisible:.1f} {unit}"
            break
        taille_lisible /= 1024
    else:
        taille_str = f"{taille_lisible:.1f} Po"

    context = {
        'fichiers': fichiers,
        'filtre': filtre,
        'recherche': recherche,
        'total_fichiers': total_fichiers,
        'total_taille': taille_str,
    }
    return render(request, 'drive/accueil.html', context)


@login_required
def upload(request):
    """Upload d'un nouveau fichier"""
    if request.method == 'POST':
        form = FichierForm(request.POST, request.FILES)
        if form.is_valid():
            fichier = form.save(commit=False)
            fichier.owner = request.user
            fichier.save()
            messages.success(request, f'Fichier "{fichier.nom}" uploadé avec succès !')
            return redirect('accueil')
    else:
        form = FichierForm()

    return render(request, 'drive/upload.html', {'form': form})


@login_required
def detail(request, fichier_id):
    """Voir le détail d'un fichier"""
    fichier = get_object_or_404(Fichier, id=fichier_id, owner=request.user)
    return render(request, 'drive/detail.html', {'fichier': fichier})


@login_required
def telecharger(request, fichier_id):
    """Télécharger un fichier"""
    fichier = get_object_or_404(Fichier, id=fichier_id, owner=request.user)
    try:
        response = FileResponse(
            open(fichier.fichier.path, 'rb'),
            as_attachment=True,
            filename=fichier.nom
        )
        return response
    except FileNotFoundError:
        raise Http404("Fichier introuvable sur le serveur")


@login_required
def supprimer(request, fichier_id):
    """Supprimer un fichier"""
    fichier = get_object_or_404(Fichier, id=fichier_id, owner=request.user)
    if request.method == 'POST':
        nom = fichier.nom
        fichier.delete()
        messages.success(request, f'Fichier "{nom}" supprimé.')
        return redirect('accueil')
    return render(request, 'drive/supprimer.html', {'fichier': fichier})
