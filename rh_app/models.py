from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
import datetime
import uuid # Importez le module uuid pour générer des identifiants uniques

# --- 1. Module de Gestion des Employés ---

class Employe(models.Model):
    # Informations Personnelles
    matricule = models.CharField(max_length=20, unique=True, help_text="Numéro matricule unique de l'employé")
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    date_naissance = models.DateField()
    adresse = models.TextField(blank=True, null=True)
    telephone = models.CharField(max_length=20, blank=True, null=True)
    email_personnel = models.EmailField(unique=True, blank=True, null=True)
    
    photo_profil = models.ImageField(upload_to='photos_profils/', blank=True, null=True)
    
    # Informations Professionnelles
    date_embauche = models.DateField()
    poste = models.CharField(max_length=100)
    departement = models.ForeignKey('Departement', on_delete=models.SET_NULL, null=True, blank=True)
    type_contrat = models.CharField(max_length=50, choices=[
        ('CDI', 'Contrat Privé'),
        ('CDD', 'Contrat Fonctionnaire'),
        ('Stage', 'Stage'),
        ('Alternance', 'Alternance'),
    ])
    statut = models.CharField(max_length=50, choices=[
        ('Actif', 'Actif'),
        ('En congé', 'En congé'),
        ('Suspendu', 'Suspendu'),
        ('Départ', 'Départ'),
    ], default='Actif')
    
    # Pour le scan de code-barres
    # Le champ est blank=True et null=True pour permettre la génération automatique
    code_barres_id = models.CharField(
        max_length=50, unique=True, blank=True, null=True, 
        help_text="Identifiant unique pour le badge code-barres. Généré automatiquement si vide."
    )

    # Informations salariales de base (détaillées dans EtatDeSalaire)
    salaire_base_mensuel = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    class Meta:
        verbose_name = "Employé"
        verbose_name_plural = "Employés"
        ordering = ['nom', 'prenom']

    def __str__(self):
        return f"{self.nom} {self.prenom} ({self.matricule})"

    # Surcharge de la méthode save pour générer le code_barres_id automatiquement
    def save(self, *args, **kwargs):
        if not self.code_barres_id:
            # Génère un UUID (Universally Unique Identifier) comme code_barres_id
            self.code_barres_id = str(uuid.uuid4())
        super().save(*args, **kwargs)

class Departement(models.Model):
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = "Département"
        verbose_name_plural = "Départements"

    def __str__(self):
        return self.nom

# --- 7. Module de Connexion et Gestion des Utilisateurs RH (Custom User Model) ---
# Utilisation de AbstractUser pour étendre le modèle User par défaut de Django

class UtilisateurRH(AbstractUser):
    # Vous pouvez ajouter des champs spécifiques aux utilisateurs RH ici si nécessaire
    # Par exemple, un lien vers l'employé si l'utilisateur RH est lui-même un employé
    employe = models.OneToOneField(Employe, on_delete=models.SET_NULL, null=True, blank=True, 
                                   related_name='compte_utilisateur_rh',
                                   help_text="Lien vers l'employé si cet utilisateur est aussi un employé")

    class Meta:
        verbose_name = "Utilisateur RH"
        verbose_name_plural = "Utilisateurs RH"

    def __str__(self):
        return self.username

# --- 2. Module de Gestion du Temps (Scan Code-Barres & Présence) ---

class Pointage(models.Model):
    employe = models.ForeignKey(Employe, on_delete=models.CASCADE, related_name='pointages')
    date_pointage = models.DateField(default=timezone.now)
    heure_entree = models.DateTimeField()
    heure_sortie = models.DateTimeField(blank=True, null=True) # Peut être null si l'employé n'a pas encore pointé de sortie
    
    # Pour indiquer comment le pointage a été fait (manuel, scan, etc.)
    type_pointage = models.CharField(max_length=50, choices=[
        ('Scan', 'Scan Code-barres'),
        ('Manuel', 'Saisie Manuelle'),
    ], default='Scan')

    class Meta:
        verbose_name = "Pointage"
        verbose_name_plural = "Pointages"
        # Contrainte pour s'assurer qu'un employé ne peut avoir qu'un seul pointage d'entrée par jour
        # sauf s'il a déjà pointé de sortie. C'est une simplification.
        # Vous pourriez vouloir gérer des entrées/sorties multiples dans la même journée.
        unique_together = ('employe', 'date_pointage', 'heure_entree') 
        ordering = ['-date_pointage', '-heure_entree'] # Ordre décroissant pour les plus récents

    def __str__(self):
        return f"Pointage de {self.employe.nom} le {self.date_pointage} de {self.heure_entree.time()}"

    @property
    def heures_travaillees(self):
        if self.heure_entree and self.heure_sortie:
            duree = self.heure_sortie - self.heure_entree
            return duree.total_seconds() / 3600  # Convertir en heures
        return 0

# --- 3. Module de Gestion des Congés ---

class Conge(models.Model):
    employe = models.ForeignKey(Employe, on_delete=models.CASCADE, related_name='conges')
    type_conge = models.CharField(max_length=50, choices=[
        ('Annuel', 'Congé Annuel'),
        ('Maladie', 'Congé Maladie'),
        ('Maternite', 'Congé Maternité'),
        ('Paternite', 'Congé Paternité'),
        ('Exceptionnel', 'Congé Exceptionnel'),
        ('Sans Solde', 'Congé Sans Solde'),
    ])
    date_debut = models.DateField()
    date_fin = models.DateField()
    motif = models.TextField(blank=True, null=True)
    statut = models.CharField(max_length=50, choices=[
        ('En attente', 'En attente'),
        ('Approuve', 'Approuvé'),
        ('Refuse', 'Refusé'),
        ('Annule', 'Annulé'),
    ], default='En attente')
    demande_par = models.ForeignKey(UtilisateurRH, on_delete=models.SET_NULL, null=True, blank=True, 
                                   related_name='demandes_conge_soumises',
                                   help_text="Utilisateur RH qui a soumis la demande (si pas l'employé lui-même)")
    approuve_par = models.ForeignKey(UtilisateurRH, on_delete=models.SET_NULL, null=True, blank=True, 
                                    related_name='conges_approuves',
                                    help_text="Utilisateur RH/Manager qui a approuvé ou refusé")
    date_demande = models.DateTimeField(auto_now_add=True)
    date_traitement = models.DateTimeField(blank=True, null=True)

    class Meta:
        verbose_name = "Congé"
        verbose_name_plural = "Congés"
        ordering = ['-date_demande']

    def __str__(self):
        return f"Congé de {self.employe.nom} du {self.date_debut} au {self.date_fin} ({self.statut})"

    @property
    def nombre_jours(self):
        return (self.date_fin - self.date_debut).days + 1 if self.date_debut and self.date_fin else 0

# --- 4. Module de Gestion des Permissions ---

class Permission(models.Model):
    employe = models.ForeignKey(Employe, on_delete=models.CASCADE, related_name='permissions')
    date_permission = models.DateField()
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    motif = models.TextField()
    statut = models.CharField(max_length=50, choices=[
        ('En attente', 'En attente'),
        ('Approuve', 'Approuvé'),
        ('Refuse', 'Refusé'),
    ], default='En attente')
    approuve_par = models.ForeignKey(UtilisateurRH, on_delete=models.SET_NULL, null=True, blank=True, 
                                    related_name='permissions_approuvees')
    date_demande = models.DateTimeField(auto_now_add=True)
    date_traitement = models.DateTimeField(blank=True, null=True)

    class Meta:
        verbose_name = "Permission"
        verbose_name_plural = "Permissions"
        ordering = ['-date_demande']

    def __str__(self):
        return f"Permission de {self.employe.nom} le {self.date_permission} de {self.heure_debut} à {self.heure_fin}"

    @property
    def duree_heures(self):
        # Calcule la durée en heures
        if self.heure_debut and self.heure_fin:
            # Convertir en timedelta pour soustraire
            dt_debut = datetime.datetime.combine(self.date_permission, self.heure_debut)
            dt_fin = datetime.datetime.combine(self.date_permission, self.heure_fin)
            duree = dt_fin - dt_debut
            return duree.total_seconds() / 3600
        return 0

# --- 5. Module de Gestion des Récupérations ---

class Recuperation(models.Model):
    employe = models.ForeignKey(Employe, on_delete=models.CASCADE, related_name='recuperations')
    date_heures_supp = models.DateField(help_text="Date à laquelle les heures supplémentaires ont été effectuées")
    nombre_heures_supp = models.DecimalField(max_digits=5, decimal_places=2, 
                                             help_text="Nombre d'heures supplémentaires à récupérer ou payer")
    type_compensation = models.CharField(max_length=50, choices=[
        ('Recuperation', 'Récupération'),
        ('Paiement', 'Paiement'),
    ])
    statut = models.CharField(max_length=50, choices=[
        ('En attente', 'En attente'),
        ('Approuve', 'Approuvé'),
        ('Refuse', 'Refusé'),
        ('Converti', 'Converti en récupération/paiement'),
    ], default='En attente')
    
    # Pour les heures de récupération posées
    date_recuperation_prise = models.DateField(blank=True, null=True, 
                                               help_text="Date à laquelle l'employé a posé sa récupération")
    heures_recuperees = models.DecimalField(max_digits=5, decimal_places=2, default=0.00,
                                            help_text="Nombre d'heures de récupération utilisées")

    demande_par = models.ForeignKey(UtilisateurRH, on_delete=models.SET_NULL, null=True, blank=True, 
                                   related_name='recuperations_demandees')
    approuve_par = models.ForeignKey(UtilisateurRH, on_delete=models.SET_NULL, null=True, blank=True, 
                                    related_name='recuperations_approuvees')
    date_demande = models.DateTimeField(auto_now_add=True)
    date_traitement = models.DateTimeField(blank=True, null=True)

    class Meta:
        verbose_name = "Récupération"
        verbose_name_plural = "Récupérations"
        ordering = ['-date_demande']

    def __str__(self):
        return f"Récupération de {self.employe.nom} - {self.nombre_heures_supp}h le {self.date_heures_supp}"

# --- 6. Module de Gestion de l'État de Salaire (Paie) ---

class EtatDeSalaire(models.Model):
    employe = models.ForeignKey(Employe, on_delete=models.CASCADE, related_name='etats_salaire')
    periode_paie = models.DateField(help_text="Date de fin de la période de paie (ex: fin du mois)")
    salaire_brut = models.DecimalField(max_digits=10, decimal_places=2)
    cotisations_sociales = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    impots = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    avantages_nature = models.DecimalField(max_digits=10, decimal_places=2, default=0.00) # Ex: logement, véhicule
    primes = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    heures_supp_payees = models.DecimalField(max_digits=10, decimal_places=2, default=0.00) # Montant des HS payées
    deductions_diverses = models.DecimalField(max_digits=10, decimal_places=2, default=0.00) # Ex: avances sur salaire, amendes
    salaire_net = models.DecimalField(max_digits=10, decimal_places=2)
    date_paiement = models.DateField()
    
    # Liens pour l'audit et la traçabilité du calcul
    # Note: La logique de calcul intégrera les données des modules précédents
    # Ces champs sont plus pour l'historique ou les ajustements manuels
    nombre_jours_conge_sans_solde = models.DecimalField(max_digits=5, decimal_places=1, default=0.0)
    nombre_heures_permissions = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    heures_absence_non_justifiee = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)

    genere_par = models.ForeignKey(UtilisateurRH, on_delete=models.SET_NULL, null=True, blank=True, 
                                  related_name='etats_salaire_generes',
                                  help_text="Utilisateur RH qui a généré ce bulletin de paie")
    date_generation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "État de Salaire"
        verbose_name_plural = "États de Salaire"
        unique_together = ('employe', 'periode_paie') # Un seul bulletin par employé par période
        ordering = ['-periode_paie', 'employe__nom']

    def __str__(self):
        return f"Salaire de {self.employe.nom} pour la période se terminant le {self.periode_paie}"

