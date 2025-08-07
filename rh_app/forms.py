from django import forms
from .models import (
    Employe, Departement, Pointage, Conge,
    Permission, Recuperation, EtatDeSalaire
)

# --- Formulaire pour le modèle Employe ---
class EmployeForm(forms.ModelForm):
    """
    Formulaire pour la création et la modification d'un employé.
    """
    class Meta:
        model = Employe
        # Incluez tous les champs que vous souhaitez rendre éditables via le formulaire.
        # Vous pouvez exclure certains champs si vous voulez qu'ils soient gérés automatiquement
        # ou uniquement via l'admin Django.
        fields = [
            'matricule', 'nom', 'prenom', 'date_naissance', 'adresse',
            'telephone', 'email_personnel', 'date_embauche', 'poste',
            'departement', 'type_contrat', 'statut', 'code_barres_id',
            'salaire_base_mensuel','photo_profil'
        ]
        widgets = {
            'date_naissance': forms.DateInput(attrs={'type': 'text'}),
            'date_embauche': forms.DateInput(attrs={'type': 'text'}),
        }

# --- Formulaire pour le modèle Departement ---
class DepartementForm(forms.ModelForm):
    """
    Formulaire pour la création et la modification d'un département.
    """
    class Meta:
        model = Departement
        fields = ['nom', 'description']

# --- Formulaire pour le modèle Pointage ---
class PointageForm(forms.ModelForm):
    """
    Formulaire pour la création et la modification d'un pointage manuel.
    Le champ 'type_pointage' sera défini à 'Manuel' dans la vue.
    """
    class Meta:
        model = Pointage
        fields = ['employe', 'date_pointage', 'heure_entree', 'heure_sortie']
        widgets = {
            'date_pointage': forms.DateInput(attrs={'type': 'date'}),
            'heure_entree': forms.TimeInput(attrs={'type': 'time'}),
            'heure_sortie': forms.TimeInput(attrs={'type': 'time'}),
        }

# --- Formulaire pour le modèle Conge ---
class CongeForm(forms.ModelForm):
    """
    Formulaire pour la demande et la modification d'un congé.
    Les champs 'demande_par' et 'approuve_par' sont gérés dans la vue ou l'admin.
    """
    class Meta:
        model = Conge
        fields = [
            'employe', 'type_conge', 'date_debut', 'date_fin',
            'motif', 'statut'
        ]
        widgets = {
            'date_debut': forms.DateInput(attrs={'type': 'text'}),
            'date_fin': forms.DateInput(attrs={'type': 'text'}),
        }

# --- Formulaire pour le modèle Permission ---
class PermissionForm(forms.ModelForm):
    """
    Formulaire pour la demande et la modification d'une permission.
    Le champ 'approuve_par' est géré dans la vue ou l'admin.
    """
    class Meta:
        model = Permission
        fields = [
            'employe', 'date_permission', 'heure_debut', 'heure_fin',
            'motif', 'statut'
        ]
        widgets = {
            'date_permission': forms.DateInput(attrs={'type': 'text'}),
            'heure_debut': forms.TimeInput(attrs={'type': 'time'}),
            'heure_fin': forms.TimeInput(attrs={'type': 'time'}),
        }

# --- Formulaire pour le modèle Recuperation ---
class RecuperationForm(forms.ModelForm):
    """
    Formulaire pour la demande et la modification d'une récupération.
    Les champs 'demande_par' et 'approuve_par' sont gérés dans la vue ou l'admin.
    """
    class Meta:
        model = Recuperation
        fields = [
            'employe', 'date_heures_supp', 'nombre_heures_supp',
            'type_compensation', 'statut', 'date_recuperation_prise',
            'heures_recuperees'
        ]
        widgets = {
            'date_heures_supp': forms.DateInput(attrs={'type': 'text'}),
            'date_recuperation_prise': forms.DateInput(attrs={'type': 'text'}),
        }

# --- Formulaire pour le modèle EtatDeSalaire ---
class EtatDeSalaireForm(forms.ModelForm):
    """
    Formulaire pour la création et la modification d'un état de salaire.
    Le champ 'genere_par' est géré dans la vue.
    """
    class Meta:
        model = EtatDeSalaire
        fields = [
            'employe', 'periode_paie', 'salaire_brut', 'cotisations_sociales',
            'impots', 'avantages_nature', 'primes', 'heures_supp_payees',
            'deductions_diverses', 'salaire_net', 'date_paiement',
            'nombre_jours_conge_sans_solde', 'nombre_heures_permissions',
            'heures_absence_non_justifiee'
        ]
        widgets = {
            'periode_paie': forms.DateInput(attrs={'type': 'text'}),
            'date_paiement': forms.DateInput(attrs={'type': 'text'}),
        }
