from import_export import resources
from .models import Employe, Departement

class EmployeResource(resources.ModelResource):
    """
    Définit la ressource d'import/export pour le modèle Employe.
    Ceci indique à django-import-export comment lire/écrire les données.
    """
    # Si vous avez des champs ForeignKey comme 'departement', vous devrez les gérer
    # pour que l'importation fonctionne correctement.
    # Par exemple, vous pouvez mapper le nom du département à l'objet Département.
    # Pour simplifier, nous allons supposer que le fichier Excel contient le 'nom' du département.
    
    # Exemple de champ personnalisé pour le département:
    # departement = fields.Field(
    #     column_name='Departement', # Nom de la colonne dans votre fichier Excel
    #     attribute='departement',
    #     widget=ForeignKeyWidget(Departement, 'nom') # Cherche le département par son nom
    # )

    class Meta:
        model = Employe
        # Définissez les champs que vous voulez importer/exporter.
        # Assurez-vous que les noms de colonnes dans votre fichier Excel correspondent à ces noms de champs.
        # Ou utilisez 'fields' et 'export_order' pour spécifier l'ordre et les noms.
        fields = (
            'matricule', 'nom', 'prenom', 'date_naissance', 'adresse',
            'telephone', 'email_personnel', 'date_embauche', 'poste',
            'departement__nom', # Pour importer/exporter le nom du département
            'type_contrat', 'statut', 'salaire_base_mensuel'
        )
        # Si vous utilisez 'departement__nom', assurez-vous que les départements existent déjà
        # ou que votre logique d'importation les crée si nécessaire.
        # Pour le champ 'departement__nom', l'importateur tentera de trouver un département avec ce nom.
        # Si le département n'existe pas, l'importation de cette ligne échouera par défaut.

        # Les champs qui ne sont pas inclus ici ne seront pas importés/exportés par défaut.
        # 'code_barres_id' est généré automatiquement, donc pas besoin de l'importer.
        # Si vous voulez l'importer, ajoutez-le ici.
        
        # Pour les dates, assurez-vous que le format dans votre Excel est reconnu par Django (YYYY-MM-DD).
        # Si non, vous devrez utiliser un widget personnalisé pour les dates.
        
        # Exemple de configuration pour ignorer les lignes avec des erreurs:
        # skip_unchanged = True
        # report_skipped = True
        # import_id_fields = ('matricule',) # Utilisez le matricule comme identifiant unique pour les mises à jour
