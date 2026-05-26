from django import forms
from .models import Fichier


class FichierForm(forms.ModelForm):
    class Meta:
        model = Fichier
        fields = ['nom', 'fichier', 'description']
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Nom du fichier (optionnel)',
            }),
            'fichier': forms.ClearableFileInput(attrs={
                'class': 'form-file',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-input',
                'rows': 2,
                'placeholder': 'Description (optionnelle)',
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['nom'].required = False
        self.fields['description'].required = False

    def save(self, commit=True):
        instance = super().save(commit=False)
        # Si pas de nom donné, utiliser le nom du fichier
        if not instance.nom and instance.fichier:
            instance.nom = instance.fichier.name
        if commit:
            instance.save()
        return instance
