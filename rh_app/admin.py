from django.contrib import admin
from django.contrib.auth.admin import UserAdmin # Pour personnaliser l'admin de l'utilisateur RH
from django.utils.translation import gettext_lazy as _ # Pour la traduction des libellés
from import_export.admin import ImportExportModelAdmin # Importez ceci
from .resources import EmployeResource
# Importe tous les modèles de votre application rh_app/models.py
from .models import (
    Employe, Departement, UtilisateurRH, Pointage,
    Conge, Permission, Recuperation, EtatDeSalaire
)

# --- Personnalisation de l'Administration des Utilisateurs RH ---
# Nous allons personnaliser l'administration de UtilisateurRH car il hérite de AbstractUser.

@admin.register(UtilisateurRH)
class UtilisateurRHAdmin(UserAdmin):
    """
    Personnalisation de l'interface d'administration pour le modèle UtilisateurRH.
    Hérite de UserAdmin pour conserver les fonctionnalités par défaut de Django.
    """
    # Ajoute le champ 'employe' au formulaire d'ajout/modification
    fieldsets = UserAdmin.fieldsets + (
        (_('Informations RH'), {'fields': ('employe',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (_('Informations RH'), {'fields': ('employe',)}),
    )
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'employe')
    search_fields = ('username', 'email', 'employe__nom', 'employe__prenom')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'groups')


# --- Administration des Données de Base (Département et Employé) ---

@admin.register(Departement)
class DepartementAdmin(admin.ModelAdmin):
    """
    Interface d'administration pour le modèle Département.
    """
    list_display = ('nom', 'description')
    search_fields = ('nom',)
    ordering = ('nom',) # Tri par nom par défaut


@admin.register(Employe)
class EmployeAdmin(ImportExportModelAdmin): # Changez ModelAdmin en ImportExportModelAdmin
    """
    Interface d'administration pour le modèle Employe avec fonctionnalités d'import/export.
    """
    resource_class = EmployeResource # Associez la ressource que vous avez créée

    list_display = (
        'matricule', 'nom', 'prenom', 'poste', 'departement', 
        'date_embauche', 'statut', 'code_barres_id','photo_profil',
    )
    list_filter = ('statut', 'departement', 'type_contrat')
    search_fields = ('matricule', 'nom', 'prenom', 'poste', 'code_barres_id')
    raw_id_fields = ('departement',) # Utilise le widget raw ID pour la sélection du département
    fieldsets = (
        (_('Informations Personnelles'), {
            'fields': ('matricule', 'nom', 'prenom', 'date_naissance', 'adresse', 'telephone', 'email_personnel','photo_profil')
        }),
        (_('Informations Professionnelles'), {
            'fields': ('date_embauche', 'poste', 'departement', 'type_contrat', 'statut', 'salaire_base_mensuel')
        }),
        (_('Code-barres'), {
            'fields': ('code_barres_id',),
            'description': _('Cet identifiant est utilisé pour le scan de présence de l\'employé.')
        }),
    )
    ordering = ('nom', 'prenom') # Tri par nom et prénom par défaut
    import_id_fields = ('id',)



# --- Administration de la Gestion du Temps (Pointage) ---

@admin.register(Pointage)
class PointageAdmin(admin.ModelAdmin):
    """
    Interface d'administration pour le modèle Pointage.
    """
    list_display = ('employe', 'date_pointage', 'heure_entree', 'heure_sortie', 'heures_travaillees', 'type_pointage')
    list_filter = ('date_pointage', 'type_pointage')
    search_fields = ('employe__nom', 'employe__prenom', 'employe__matricule')
    date_hierarchy = 'date_pointage' # Permet de naviguer par date
    raw_id_fields = ('employe',) # Utile si vous avez beaucoup d'employés
    readonly_fields = ('heures_travaillees',) # Le champ calculé est en lecture seule
    ordering = ('-date_pointage', '-heure_entree') # Tri par date et heure de pointage décroissantes


# --- Administration de la Gestion des Congés et Permissions ---

@admin.register(Conge)
class CongeAdmin(admin.ModelAdmin):
    """
    Interface d'administration pour le modèle Congé.
    """
    list_display = (
        'employe', 'type_conge', 'date_debut', 'date_fin', 
        'nombre_jours', 'statut', 'demande_par', 'approuve_par'
    )
    list_filter = ('statut', 'type_conge', 'date_demande', 'approuve_par')
    search_fields = ('employe__nom', 'employe__prenom', 'employe__matricule', 'motif')
    date_hierarchy = 'date_demande'
    raw_id_fields = ('employe', 'demande_par', 'approuve_par')
    readonly_fields = ('nombre_jours',) # Le champ calculé est en lecture seule
    ordering = ('-date_demande',) # Tri par date de demande décroissante


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    """
    Interface d'administration pour le modèle Permission.
    """
    list_display = (
        'employe', 'date_permission', 'heure_debut', 'heure_fin', 
        'duree_heures', 'statut', 'approuve_par'
    )
    list_filter = ('statut', 'date_permission', 'approuve_par')
    search_fields = ('employe__nom', 'employe__prenom', 'employe__matricule', 'motif')
    date_hierarchy = 'date_permission'
    raw_id_fields = ('employe', 'approuve_par')
    readonly_fields = ('duree_heures',) # Le champ calculé est en lecture seule
    ordering = ('-date_demande',) # Tri par date de demande décroissante


# --- Administration de la Gestion des Récupérations ---

@admin.register(Recuperation)
class RecuperationAdmin(admin.ModelAdmin):
    """
    Interface d'administration pour le modèle Récupération.
    """
    list_display = (
        'employe', 'date_heures_supp', 'nombre_heures_supp', 'type_compensation', 
        'statut', 'date_recuperation_prise', 'heures_recuperees'
    )
    list_filter = ('statut', 'type_compensation', 'date_heures_supp', 'approuve_par')
    search_fields = ('employe__nom', 'employe__prenom', 'employe__matricule')
    date_hierarchy = 'date_heures_supp'
    raw_id_fields = ('employe', 'demande_par', 'approuve_par')
    ordering = ('-date_demande',) # Tri par date de demande décroissante


# --- Administration de l'État de Salaire ---

@admin.register(EtatDeSalaire)
class EtatDeSalaireAdmin(admin.ModelAdmin):
    """
    Interface d'administration pour le modèle EtatDeSalaire.
    """
    list_display = (
        'employe', 'periode_paie', 'salaire_brut', 'salaire_net', 
        'date_paiement', 'genere_par', 'date_generation'
    )
    list_filter = ('periode_paie', 'date_paiement', 'genere_par')
    search_fields = ('employe__nom', 'employe__prenom', 'employe__matricule')
    date_hierarchy = 'periode_paie'
    raw_id_fields = ('employe', 'genere_par')
    fieldsets = (
        (None, {
            'fields': ('employe', 'periode_paie', 'date_paiement')
        }),
        (_('Détails Financiers'), {
            'fields': (
                'salaire_brut', 'primes', 'heures_supp_payees', 'avantages_nature',
                'cotisations_sociales', 'impots', 'deductions_diverses', 'salaire_net'
            )
        }),
        (_('Impacts RH sur la Paie'), {
            'fields': (
                'nombre_jours_conge_sans_solde', 'nombre_heures_permissions', 
                'heures_absence_non_justifiee'
            ),
            'description': _('Ces champs reflètent l\'impact des événements RH sur la paie.')
        }),
        (_('Audit'), {
            'fields': ('genere_par', 'date_generation'),
            'classes': ('collapse',) # Rend cette section pliable dans l'admin
        }),
    )
    ordering = ('-periode_paie', 'employe__nom') # Tri par période de paie décroissante et nom d'employé
