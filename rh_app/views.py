from datetime import timezone
from datetime import datetime

from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import (
    ListView, DetailView, CreateView, UpdateView, DeleteView
)
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib import messages # Pour les messages de succès/erreur
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.urls import reverse
from django.db.models import Q # Import Q for complex lookups

# Importe tous les modèles de votre application rh_app/models.py
from .models import (
    Employe, Departement, UtilisateurRH, Pointage,
    Conge, Permission, Recuperation, EtatDeSalaire
)
# Importe les formulaires (nous les créerons dans forms.py plus tard)
# Pour l'instant, les vues génériques peuvent utiliser ModelForm par défaut,
# mais il est bon de les prévoir.
from .forms import (
    EmployeForm, DepartementForm, PointageForm, CongeForm, 
    PermissionForm, RecuperationForm, EtatDeSalaireForm
)

# rh_app/views.py
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .models import Employe, Pointage


import barcode  # Importe la bibliothèque python-barcode
from barcode.writer import ImageWriter  # Pour générer l'image du code-barres
from io import BytesIO 
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from .models import Employe  


@csrf_exempt
def api_pointage_scan(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            code_barres_id = data.get('code_barres_id')
            pointage_action = data.get('action') # Récupère l'action explicite: 'Entrée' ou 'Sortie'
            pointage_type = data.get('type_pointage', 'Inconnu') # 'Scan' ou 'Manuel'

            if not code_barres_id or not pointage_action:
                return JsonResponse({'error': 'Code-barres/ID ou action de pointage manquant.'}, status=400)
            
            try:
                employe = Employe.objects.get(code_barres_id=code_barres_id)
            except Employe.DoesNotExist:
                return JsonResponse({'error': 'Employé non trouvé pour ce code-barres/ID.'}, status=404)

            today = timezone.localdate()
            
            if pointage_action == 'Entrée':
                # Vérifier s'il y a déjà un pointage d'entrée pour aujourd'hui sans sortie
                existing_entry = Pointage.objects.filter(
                    employe=employe,
                    date_pointage=today,
                    heure_sortie__isnull=True # Pointage d'entrée non complété
                ).first()

                if existing_entry:
                    return JsonResponse({'error': f"{employe.nom} {employe.prenom} a déjà un pointage d'entrée non complété pour aujourd'hui."}, status=409) # Conflit
                
                Pointage.objects.create(
                    employe=employe,
                    date_pointage=today,
                    heure_entree=datetime.now(),
                    type_pointage=pointage_type
                )
                message = f"Pointage d'entrée ({pointage_type}) enregistré pour {employe.nom} {employe.prenom}."
                return JsonResponse({'message': message}, status=200)

            elif pointage_action == 'Sortie':
                # Trouver le dernier pointage d'entrée pour aujourd'hui sans heure de sortie
                last_entry = Pointage.objects.filter(
                    employe=employe,
                    date_pointage=today,
                    heure_sortie__isnull=True
                ).order_by('-heure_entree').first()

                if not last_entry:
                    return JsonResponse({'error': f"Aucun pointage d'entrée actif trouvé pour {employe.nom} {employe.prenom} aujourd'hui."}, status=404)
                
                last_entry.heure_sortie = datetime.now()
                last_entry.save()
                message = f"Pointage de sortie ({pointage_type}) enregistré pour {employe.nom} {employe.prenom}."
                return JsonResponse({'message': message}, status=200)

            else:
                return JsonResponse({'error': 'Action de pointage invalide.'}, status=400)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Requête JSON invalide.'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    return JsonResponse({'error': 'Méthode non autorisée.'}, status=405)

import qrcode # Importez la bibliothèque qrcode
from io import BytesIO 
from django.shortcuts import get_object_or_404
from django.http import JsonResponse, HttpResponse


def generate_qrcode_png(request, pk):
    """
    Génère et renvoie le QR code d'un employé en tant qu'image PNG.
    Le contenu du QR code inclut le matricule, nom, prénom, poste,
    département et statut de l'employé.
    """
    employe = get_object_or_404(Employe, pk=pk)

    # Créez une chaîne de caractères contenant toutes les informations de l'employé
    # en utilisant un format lisible.
    qr_data = (
        f"Matricule: {employe.matricule}\n"
        f"Nom: {employe.nom}\n"
        f"Prénom: {employe.prenom}\n"
        f"Poste: {employe.poste}\n"
        f"Département: {employe.departement.nom if employe.departement else 'N/A'}\n"
        f"Statut: {employe.statut}\n"
        f"Laisser passer :\n"

        f"******************************\n"
        f"""Le Minitre de la Communication et de la Culture\n
            ordone aux Autorités Civiles et Militaires de l’Etat\n
            d’assurer lalibrecirvulationduTitulairedela\n
            présente carte dans l’exercice de ses fonctions et\n
            de lui preter aide et assistance en cas de besoin\n"""
        f"******************************\n"
        f"""Ny Minisitry ny Serasera sy ny Kolotsaina dia mandidy ny manampahefana Sivily sy Miaramila\n
            ao amin’ny Fanjakana hamela malalaka ny\n
            Tompon’ity karatra ity handeha na aiza na aiza ka\n
            hanampy sy hanohana ary hifarimbona aminy\n
            amin’ny andraikitra izay sahaniny raha ilaina\n
            izany.\n
            """
    )

    # Configure et génère le QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(qr_data)
    qr.make(fit=True)

    # Crée une image PIL (Python Imaging Library) à partir du QR code
    img = qr.make_image(fill_color="black", back_color="white")

    # Sauvegarde l'image dans un tampon de mémoire (BytesIO)
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0) # Remet le curseur au début du tampon

    # Crée une réponse HTTP avec l'image PNG
    response = HttpResponse(buffer.getvalue(), content_type="image/png")
    # Définit l'en-tête Content-Disposition pour forcer le téléchargement
    response['Content-Disposition'] = f'attachment; filename="qrcode_{employe.matricule}.png"'
    return response

# --- Vues d'Authentification ---

class RHLoginView(LoginView):
    """
    Vue de connexion pour les utilisateurs RH.
    Utilise le template par défaut de Django pour la connexion ou un custom.
    """
    template_name = 'rh_app/login.html'
    redirect_authenticated_user = True # Redirige les utilisateurs déjà connectés

    def get_success_url(self):
        """
        Définit l'URL de redirection après une connexion réussie.
        """
        return reverse_lazy('employe_list') # Redirige vers la liste des employés après connexion

class RHLogoutView(LogoutView):
    """
    Vue de déconnexion pour les utilisateurs RH.
    """
    next_page = reverse_lazy('rh_login') # Redirige vers la page de connexion après déconnexion


# --- Vues de Gestion des Employés ---

class EmployeListView(LoginRequiredMixin, ListView):
    """
    Affiche la liste de tous les employés avec des fonctionnalités de recherche et de filtrage.
    Nécessite une connexion.
    """
    model = Employe
    template_name = 'rh_app/employe_list.html' # Chemin vers votre template HTML
    context_object_name = 'employes' # Nom de la variable utilisée dans le template
    paginate_by = 15
    # Nombre d'employés par page

    def get_queryset(self):
        """
        Permet de personnaliser la requête pour obtenir les employés.
        Inclut la logique de recherche par nom/prénom/matricule et de filtrage par département.
        """
        queryset = super().get_queryset()

        # Récupérer le terme de recherche depuis la requête GET
        search_query = self.request.GET.get('search_query')
        if search_query:
            queryset = queryset.filter(
                Q(nom__icontains=search_query) |
                Q(prenom__icontains=search_query) |
                Q(matricule__icontains=search_query)
            )

        # Récupérer l'ID du département pour le filtre
        departement_id = self.request.GET.get('departement')
        if departement_id:
            try:
                # Filtrer par département en utilisant l'ID
                queryset = queryset.filter(departement_id=departement_id)
            except ValueError:
                # Gérer le cas où departement_id n'est pas un entier valide
                pass # Ou vous pouvez ajouter un message d'erreur

        # Ordonner les résultats
        return queryset.order_by('nom', 'prenom')

    def get_context_data(self, **kwargs):
        """
        Ajoute des données supplémentaires au contexte du template, y compris la liste des départements.
        """
        context = super().get_context_data(**kwargs)
        # Passer tous les départements pour la liste déroulante de filtrage
        context['departements'] = Departement.objects.all().order_by('nom') 
        return context


class EmployeDetailView(LoginRequiredMixin, DetailView):
    """
    Affiche les détails d'un employé spécifique.
    """
    model = Employe
    template_name = 'rh_app/employe_detail.html'
    context_object_name = 'employe'

class EmployeCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """
    Permet de créer un nouvel employé.
    Nécessite la permission 'add_employe'.
    """
    model = Employe
    form_class = EmployeForm # Utilise le formulaire EmployeForm
    template_name = 'rh_app/employe_form.html'
    success_url = reverse_lazy('employe_list') # Redirige après succès
    permission_required = 'rh_app.add_employe' # Permission requise

    def form_valid(self, form):
        messages.success(self.request, "L'employé a été ajouté avec succès.")
        return super().form_valid(form)

class EmployeUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """
    Permet de modifier un employé existant.
    Nécessite la permission 'change_employe'.
    """
    model = Employe
    form_class = EmployeForm
    template_name = 'rh_app/employe_form.html'
    success_url = reverse_lazy('employe_list')
    permission_required = 'rh_app.change_employe'

    def form_valid(self, form):
        messages.success(self.request, "Les informations de l'employé ont été mises à jour avec succès.")
        return super().form_valid(form)

class EmployeDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """
    Permet de supprimer un employé.
    Nécessite la permission 'delete_employe'.
    """
    model = Employe
    template_name = 'rh_app/employe_confirm_delete.html' # Template pour la confirmation de suppression
    success_url = reverse_lazy('employe_list')
    permission_required = 'rh_app.delete_employe'

    def form_valid(self, form):
        messages.success(self.request, "L'employé a été supprimé avec succès.")
        return super().form_valid(form)


# --- Vues de Gestion des Départements ---

class DepartementListView(LoginRequiredMixin, ListView):
    model = Departement
    template_name = 'rh_app/departement_list.html'
    context_object_name = 'departements'
    paginate_by = 3

class DepartementDetailView(LoginRequiredMixin, DetailView):
    model = Departement
    template_name = 'rh_app/departement_detail.html'
    context_object_name = 'departement'

class DepartementCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Departement
    form_class = DepartementForm
    template_name = 'rh_app/departement_form.html'
    success_url = reverse_lazy('departement_list')
    permission_required = 'rh_app.add_departement'

    def form_valid(self, form):
        messages.success(self.request, "Le département a été créé avec succès.")
        return super().form_valid(form)

class DepartementUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Departement
    form_class = DepartementForm
    template_name = 'rh_app/departement_form.html'
    success_url = reverse_lazy('departement_list')
    permission_required = 'rh_app.change_departement'

    def form_valid(self, form):
        messages.success(self.request, "Le département a été mis à jour avec succès.")
        return super().form_valid(form)

class DepartementDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Departement
    template_name = 'rh_app/departement_confirm_delete.html'
    success_url = reverse_lazy('departement_list')
    permission_required = 'rh_app.delete_departement'

    def form_valid(self, form):
        messages.success(self.request, "Le département a été supprimé avec succès.")
        return super().form_valid(form)


# --- Vues de Gestion des Pointages ---

class PointageListView(LoginRequiredMixin, ListView):
    model = Pointage
    template_name = 'rh_app/pointage_list.html'
    context_object_name = 'pointages'
    paginate_by = 15

    def get_queryset(self):
        """
        Affiche les pointages les plus récents en premier.
        """
        return Pointage.objects.all().order_by('-date_pointage', '-heure_entree')

class PointageDetailView(LoginRequiredMixin, DetailView):
    model = Pointage
    template_name = 'rh_app/pointage_detail.html'
    context_object_name = 'pointage'

class PointageCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """
    Permet la saisie manuelle d'un pointage.
    Dans un vrai système, le pointage par scan serait géré par une API ou un autre processus.
    """
    model = Pointage
    form_class = PointageForm
    template_name = 'rh_app/pointage_form.html'
    success_url = reverse_lazy('pointage_list')
    permission_required = 'rh_app.add_pointage'

    def form_valid(self, form):
        # Assurez-vous que le type de pointage est 'Manuel' si créé via ce formulaire
        form.instance.type_pointage = 'Manuel'
        messages.success(self.request, "Le pointage a été ajouté manuellement avec succès.")
        return super().form_valid(form)

class PointageUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Pointage
    form_class = PointageForm
    template_name = 'rh_app/pointage_form.html'
    success_url = reverse_lazy('pointage_list')
    permission_required = 'rh_app.change_pointage'

    def form_valid(self, form):
        messages.success(self.request, "Le pointage a été mis à jour avec succès.")
        return super().form_valid(form)

class PointageDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Pointage
    template_name = 'rh_app/pointage_confirm_delete.html'
    success_url = reverse_lazy('pointage_list')
    permission_required = 'rh_app.delete_pointage'

    def form_valid(self, form):
        messages.success(self.request, "Le pointage a été supprimé avec succès.")
        return super().form_valid(form)


# --- Vues de Gestion des Congés ---

class CongeListView(LoginRequiredMixin, ListView):
    model = Conge
    template_name = 'rh_app/conge_list.html'
    context_object_name = 'conges'
    paginate_by = 15

    def get_queryset(self):
        """
        Affiche les congés les plus récents en premier.
        """
        return Conge.objects.all().order_by('-date_demande')

class CongeDetailView(LoginRequiredMixin, DetailView):
    model = Conge
    template_name = 'rh_app/conge_detail.html'
    context_object_name = 'conge'

class CongeCreateView(LoginRequiredMixin, CreateView):
    """
    Permet à un employé ou un RH de demander un congé.
    La permission 'add_conge' est implicite pour les RH,
    mais un employé pourrait n'avoir besoin que d'être connecté.
    """
    model = Conge
    form_class = CongeForm
    template_name = 'rh_app/conge_form.html'
    success_url = reverse_lazy('conge_list')

    def form_valid(self, form):
        # L'utilisateur connecté est celui qui soumet la demande
        form.instance.demande_par = self.request.user
        messages.success(self.request, "Votre demande de congé a été soumise avec succès.")
        return super().form_valid(form)

class CongeUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """
    Permet de modifier un congé (par un RH ou un manager).
    """
    model = Conge
    form_class = CongeForm
    template_name = 'rh_app/conge_form.html'
    success_url = reverse_lazy('conge_list')
    permission_required = 'rh_app.change_conge' # Permission pour modifier

    def form_valid(self, form):
        # Si le statut est changé en 'Approuve' ou 'Refuse', enregistrer l'approbateur
        if 'statut' in form.changed_data and form.instance.statut in ['Approuve', 'Refuse']:
            form.instance.approuve_par = self.request.user
            form.instance.date_traitement = timezone.now()
        messages.success(self.request, "La demande de congé a été mise à jour avec succès.")
        return super().form_valid(form)

class CongeDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Conge
    template_name = 'rh_app/conge_confirm_delete.html'
    success_url = reverse_lazy('conge_list')
    permission_required = 'rh_app.delete_conge'

    def form_valid(self, form):
        messages.success(self.request, "La demande de congé a été supprimée avec succès.")
        return super().form_valid(form)


# --- Vues de Gestion des Permissions ---

class PermissionListView(LoginRequiredMixin, ListView):
    model = Permission
    template_name = 'rh_app/permission_list.html'
    context_object_name = 'permissions'
    paginate_by = 15

    def get_queryset(self):
        return Permission.objects.all().order_by('-date_demande')

class PermissionDetailView(LoginRequiredMixin, DetailView):
    model = Permission
    template_name = 'rh_app/permission_detail.html'
    context_object_name = 'permission'

class PermissionCreateView(LoginRequiredMixin, CreateView):
    model = Permission
    form_class = PermissionForm
    template_name = 'rh_app/permission_form.html'
    success_url = reverse_lazy('permission_list')

    def form_valid(self, form):
        # Pas de champ demande_par dans le modèle Permission, mais on peut l'ajouter si besoin
        messages.success(self.request, "Votre demande de permission a été soumise avec succès.")
        return super().form_valid(form)

class PermissionUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Permission
    form_class = PermissionForm
    template_name = 'rh_app/permission_form.html'
    success_url = reverse_lazy('permission_list')
    permission_required = 'rh_app.change_permission'

    def form_valid(self, form):
        if 'statut' in form.changed_data and form.instance.statut in ['Approuve', 'Refuse']:
            form.instance.approuve_par = self.request.user
            form.instance.date_traitement = timezone.now()
        messages.success(self.request, "La demande de permission a été mise à jour avec succès.")
        return super().form_valid(form)

class PermissionDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Permission
    template_name = 'rh_app/permission_confirm_delete.html'
    success_url = reverse_lazy('permission_list')
    permission_required = 'rh_app.delete_permission'

    def form_valid(self, form):
        messages.success(self.request, "La demande de permission a été supprimée avec succès.")
        return super().form_valid(form)


# --- Vues de Gestion des Récupérations ---

class RecuperationListView(LoginRequiredMixin, ListView):
    model = Recuperation
    template_name = 'rh_app/recuperation_list.html'
    context_object_name = 'recuperations'
    paginate_by = 15

    def get_queryset(self):
        return Recuperation.objects.all().order_by('-date_demande')

class RecuperationDetailView(LoginRequiredMixin, DetailView):
    model = Recuperation
    template_name = 'rh_app/recuperation_detail.html'
    context_object_name = 'recuperation'

class RecuperationCreateView(LoginRequiredMixin, CreateView):
    model = Recuperation
    form_class = RecuperationForm
    template_name = 'rh_app/recuperation_form.html'
    success_url = reverse_lazy('recuperation_list')

    def form_valid(self, form):
        form.instance.demande_par = self.request.user
        messages.success(self.request, "La demande de récupération a été soumise avec succès.")
        return super().form_valid(form)

class RecuperationUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = Recuperation
    form_class = RecuperationForm
    template_name = 'rh_app/recuperation_form.html'
    success_url = reverse_lazy('recuperation_list')
    permission_required = 'rh_app.change_recuperation'

    def form_valid(self, form):
        if 'statut' in form.changed_data and form.instance.statut in ['Approuve', 'Refuse', 'Converti']:
            form.instance.approuve_par = self.request.user
            form.instance.date_traitement = timezone.now()
        messages.success(self.request, "La demande de récupération a été mise à jour avec succès.")
        return super().form_valid(form)

class RecuperationDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = Recuperation
    template_name = 'rh_app/recuperation_confirm_delete.html'
    success_url = reverse_lazy('recuperation_list')
    permission_required = 'rh_app.delete_recuperation'

    def form_valid(self, form):
        messages.success(self.request, "La demande de récupération a été supprimée avec succès.")
        return super().form_valid(form)


# --- Vues de Gestion de l'État de Salaire ---

class EtatDeSalaireListView(LoginRequiredMixin, ListView):
    model = EtatDeSalaire
    template_name = 'rh_app/etatsalaire_list.html'
    context_object_name = 'etats_salaire'
    paginate_by = 15

    def get_queryset(self):
        """
        Affiche les états de salaire les plus récents en premier.
        """
        return EtatDeSalaire.objects.all().order_by('-periode_paie', 'employe__nom')

class EtatDeSalaireDetailView(LoginRequiredMixin, DetailView):
    model = EtatDeSalaire
    template_name = 'rh_app/etatsalaire_detail.html'
    context_object_name = 'etat_salaire'

# Note: La création et la modification d'EtatDeSalaire sont souvent plus complexes
# et peuvent nécessiter une logique métier spécifique (ex: calculs automatiques
# basés sur les pointages, congés, etc.). Pour un exemple générique, nous incluons
# les vues de base, mais une implémentation réelle pourrait nécessiter une vue
# CreateView/UpdateView personnalisée ou une fonction de génération de paie.
class EtatDeSalaireCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = EtatDeSalaire
    form_class = EtatDeSalaireForm
    template_name = 'rh_app/etatsalaire_form.html'
    success_url = reverse_lazy('etatsalaire_list')
    permission_required = 'rh_app.add_etatsdesalaire'

    def form_valid(self, form):
        form.instance.genere_par = self.request.user
        messages.success(self.request, "L'état de salaire a été créé avec succès.")
        return super().form_valid(form)

class EtatDeSalaireUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = EtatDeSalaire
    form_class = EtatDeSalaireForm
    template_name = 'rh_app/etatsalaire_form.html'
    success_url = reverse_lazy('etatsalaire_list')
    permission_required = 'rh_app.change_etatsdesalaire'

    def form_valid(self, form):
        messages.success(self.request, "L'état de salaire a été mis à jour avec succès.")
        return super().form_valid(form)

class EtatDeSalaireDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = EtatDeSalaire
    template_name = 'rh_app/etatsalaire_confirm_delete.html'
    success_url = reverse_lazy('etatsalaire_list')
    permission_required = 'rh_app.delete_etatsdesalaire'

    def form_valid(self, form):
        messages.success(self.request, "L'état de salaire a été supprimé avec succès.")
        return super().form_valid(form)


import json # N'oubliez pas d'importer json
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.utils import timezone
from django.db.models import Count
from .models import Employe, Conge, Pointage, Permission, EtatDeSalaire # Assurez-vous d'importer tous les modèles nécessaires

class DashboardView(LoginRequiredMixin, TemplateView):
    """
    Vue du tableau de bord RH.
    Affiche des statistiques clés et des graphiques.
    """
    template_name = 'rh_app/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Obtenir la date actuelle pour les pointages du jour
        today = timezone.localdate()

        # --- Métriques dynamiques pour les cartes de résumé ---
        context['total_employes'] = Employe.objects.count()
        context['conges_en_attente'] = Conge.objects.filter(statut='En attente').count()
        context['pointages_du_jour'] = Pointage.objects.filter(date_pointage=today).count()
        
        # Pour 'Salaires à Traiter', nous allons compter les états de salaire
        # qui n'ont pas encore été générés pour le mois en cours, ou une autre logique
        # Pour l'exemple, nous allons compter tous les salaires pour le mois en cours.
        now = timezone.now()
        context['salaires_a_traiter'] = EtatDeSalaire.objects.filter(
            periode_paie__year=now.year,
            periode_paie__month=now.month
        ).count()
        # Note: Si vous avez un statut 'en attente de traitement' sur EtatDeSalaire,
        # vous devriez l'utiliser ici.

        # --- Données pour les graphiques (statut des congés et permissions) ---
        # Agrégation des données de statut pour les congés
        conge_status_data = Conge.objects.values('statut').annotate(count=Count('id'))
        conge_labels = [item['statut'] for item in conge_status_data]
        conge_counts = [item['count'] for item in conge_status_data]

        # Agrégation des données de statut pour les permissions
        permission_status_data = Permission.objects.values('statut').annotate(count=Count('id'))
        permission_labels = [item['statut'] for item in permission_status_data]
        permission_counts = [item['count'] for item in permission_status_data]

        # Passer les données au template sous forme de chaînes JSON
        context['conge_chart_labels'] = json.dumps(conge_labels)
        context['conge_chart_data'] = json.dumps(conge_counts)
        context['permission_chart_labels'] = json.dumps(permission_labels)
        context['permission_chart_data'] = json.dumps(permission_counts)

        return context

# Importez les classes de ReportLab
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph, Spacer, SimpleDocTemplate, Table, TableStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER
from reportlab.lib.colors import black, blue, red, green, white # Importez white

# --- Nouvelle vue pour la génération de Fiche de Paie PDF ---
class GeneratePayslipPDFView(LoginRequiredMixin, DetailView):
    model = EtatDeSalaire
    template_name = None # Pas de template HTML, nous générons un PDF directement
    context_object_name = 'etat_salaire'

    def get(self, request, *args, **kwargs):
        self.object = self.get_object() # Récupère l'objet EtatDeSalaire
        etat_salaire = self.object

        # Crée un objet BytesIO pour contenir le PDF en mémoire
        buffer = BytesIO()

        # Crée le document PDF
        doc = SimpleDocTemplate(buffer, pagesize=A4,
                                 rightMargin=2*cm, leftMargin=2*cm,
                                 topMargin=2*cm, bottomMargin=2*cm)
        styles = getSampleStyleSheet()

        # Styles personnalisés (noms uniques pour éviter les KeyError)
        styles.add(ParagraphStyle(name='PayslipTitle', fontSize=24, leading=28, alignment=TA_CENTER, fontName='Helvetica-Bold'))
        styles.add(ParagraphStyle(name='PayslipSubtitle', fontSize=14, leading=16, alignment=TA_CENTER, spaceAfter=20, fontName='Helvetica-BoldOblique'))
        styles.add(ParagraphStyle(name='PayslipHeader', fontSize=12, leading=14, spaceAfter=6, fontName='Helvetica-Bold'))
        styles.add(ParagraphStyle(name='PayslipNormal', fontSize=10, leading=12, spaceAfter=3, fontName='Helvetica'))
        styles.add(ParagraphStyle(name='PayslipAmount', fontSize=10, leading=12, alignment=TA_RIGHT, fontName='Helvetica-Bold'))
        styles.add(ParagraphStyle(name='PayslipTotalAmount', fontSize=12, leading=14, alignment=TA_RIGHT, fontName='Helvetica-Bold', textColor=blue))
        styles.add(ParagraphStyle(name='PayslipSectionTitle', fontSize=16, leading=18, spaceBefore=12, spaceAfter=8, fontName='Helvetica-Bold', textColor=blue))
        styles.add(ParagraphStyle(name='PayslipFooter', fontSize=8, leading=10, alignment=TA_CENTER, spaceBefore=20, textColor=black))


        story = []

        # Titre
        story.append(Paragraph("Fiche de Paie", styles['PayslipTitle']))
        story.append(Paragraph(f"Période: {etat_salaire.periode_paie.strftime('%B %Y')}", styles['PayslipSubtitle']))
        story.append(Spacer(1, 0.5*cm))

        # Informations Employé
        story.append(Paragraph("Informations Employé:", styles['PayslipSectionTitle']))
        story.append(Paragraph(f"<b>Nom:</b> {etat_salaire.employe.nom} {etat_salaire.employe.prenom}", styles['PayslipNormal']))
        story.append(Paragraph(f"<b>Matricule:</b> {etat_salaire.employe.matricule}", styles['PayslipNormal']))
        story.append(Paragraph(f"<b>Poste:</b> {etat_salaire.employe.poste}", styles['PayslipNormal']))
        story.append(Paragraph(f"<b>Département:</b> {etat_salaire.employe.departement.nom if etat_salaire.employe.departement else 'N/A'}", styles['PayslipNormal']))
        story.append(Spacer(1, 0.5*cm))

        # Détails du Salaire
        story.append(Paragraph("Détails du Salaire:", styles['PayslipSectionTitle']))
        data = [
            ['Description', 'Montant (Ar)'],
            ['Salaire Brut', f"{etat_salaire.salaire_brut:,.2f}"],
            ['Primes', f"{etat_salaire.primes:,.2f}"],
            ['Heures Supplémentaires Payées', f"{etat_salaire.heures_supp_payees:,.2f}"],
            ['Avantages en Nature', f"{etat_salaire.avantages_nature:,.2f}"],
            ['Cotisations Sociales', f"-{etat_salaire.cotisations_sociales:,.2f}"],
            ['Impôts', f"-{etat_salaire.impots:,.2f}"],
            ['Déductions Diverses', f"-{etat_salaire.deductions_diverses:,.2f}"],
            ['', ''], # Ligne vide pour la séparation
            ['<b>SALAIRE NET À PAYER</b>', f"<b>{etat_salaire.salaire_net:,.2f}</b>"],
        ]

        table_style = TableStyle([
            ('BACKGROUND', (0,0), (-1,0), blue),
            ('TEXTCOLOR', (0,0), (-1,0), white),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('ALIGN', (1,1), (1,-1), 'RIGHT'), # Align les montants à droite
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,0), 12),
            ('BACKGROUND', (0,1), (-1,-2), '#f8f9fa'),
            ('GRID', (0,0), (-1,-1), 1, black),
            ('BOX', (0,0), (-1,-1), 1, black),
            ('FONTNAME', (0,-1), (-1,-1), 'Helvetica-Bold'), # Salaire net en gras
            ('TEXTCOLOR', (0,-1), (-1,-1), blue), # Salaire net en bleu
        ])

        table = Table(data, colWidths=[10*cm, 5*cm])
        table.setStyle(table_style)
        story.append(table)
        story.append(Spacer(1, 0.5*cm))

        # Informations complémentaires (si disponibles)
        if etat_salaire.nombre_jours_conge_sans_solde > 0 or \
           etat_salaire.nombre_heures_permissions > 0 or \
           etat_salaire.heures_absence_non_justifiee > 0:
            story.append(Paragraph("Informations Complémentaires RH:", styles['PayslipSectionTitle']))
            if etat_salaire.nombre_jours_conge_sans_solde > 0:
                story.append(Paragraph(f"<b>Jours de Congé Sans Solde:</b> {etat_salaire.nombre_jours_conge_sans_solde} jours", styles['PayslipNormal']))
            if etat_salaire.nombre_heures_permissions > 0:
                story.append(Paragraph(f"<b>Heures de Permissions:</b> {etat_salaire.nombre_heures_permissions} heures", styles['PayslipNormal']))
            if etat_salaire.heures_absence_non_justifiee > 0:
                story.append(Paragraph(f"<b>Heures d'Absence Non Justifiée:</b> {etat_salaire.heures_absence_non_justifiee} heures", styles['PayslipNormal']))
            story.append(Spacer(1, 0.5*cm))

        # Pied de page
        story.append(Paragraph(f"Généré le {etat_salaire.date_generation.strftime('%d/%m/%Y à %H:%M')} par {etat_salaire.genere_par.username if etat_salaire.genere_par else 'Système'}.", styles['PayslipFooter']))
        story.append(Paragraph("Ce document est une fiche de paie générée automatiquement par le système RH.", styles['PayslipFooter']))

        # Construire le PDF
        doc.build(story)

        # Réponse HTTP
        pdf = buffer.getvalue()
        buffer.close()
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="fiche_paie_{etat_salaire.employe.matricule}_{etat_salaire.periode_paie.strftime('%Y%m')}.pdf"'
        return response
    
def generate_barcode(request, pk):
    """
    Génère et renvoie le code-barres d'un employé en tant qu'image PNG.
    Le contenu du code-barres est le matricule de l'employé, formaté en EAN13.
    """
    # Récupérer l'objet Employe. Assurez-vous que 'Employe' est votre modèle Django.
    employe = get_object_or_404(Employe, pk=pk)
    
    if not employe.matricule:
        return HttpResponse("Le matricule est manquant pour cet employé.", status=404)

    # Récupérer le matricule
    code_value = str(employe.matricule)

    # Vérifier si le matricule commence par "CP" et ne garder que le numéro
    if code_value.startswith('CP'):
        code_value = code_value[2:] # Supprime les 2 premiers caractères

    # Nettoyer la valeur pour ne garder que les chiffres
    # Ceci est crucial car EAN13 ne supporte que les chiffres.
    numeric_code_value = ''.join(filter(str.isdigit, code_value))

    # EAN13 nécessite une chaîne de 12 chiffres (le 13ème est un chiffre de contrôle
    # calculé automatiquement par la bibliothèque barcode).
    # Si la valeur numérique est trop courte, on la complète avec des zéros en tête.
    if len(numeric_code_value) < 12:
        numeric_code_value = numeric_code_value.zfill(12)
    # Si la valeur numérique est trop longue, on prend les 12 derniers chiffres.
    elif len(numeric_code_value) > 12:
        numeric_code_value = numeric_code_value[-12:]

    # Vérifier si la valeur résultante est bien de 12 chiffres et est numérique.
    # Si ce n'est pas le cas, elle ne peut pas être un code EAN13 valide.
    if len(numeric_code_value) != 12 or not numeric_code_value.isdigit():
        return HttpResponse(
            f"Le matricule '{employe.matricule}' ne peut pas être converti en un code EAN13 valide (doit être numérique et faire 12 chiffres après traitement).", 
            status=400
        )

    # Utiliser EAN13
    code_class = barcode.get_barcode_class('ean13') 

    # Crée un objet BytesIO pour contenir l'image en mémoire
    buffer = BytesIO()

    # Génère le code-barres et l'écrit dans le tampon
    try:
        # Le module barcode calcule le chiffre de contrôle si 12 chiffres sont fournis.
        ean = code_class(numeric_code_value, writer=ImageWriter())
        ean.write(buffer)
    except barcode.errors.BarcodeError as e:
        # Gérer les erreurs spécifiques à la génération de code-barres
        return HttpResponse(f"Erreur de génération du code-barres EAN13 : {e}", status=500)
    except ValueError as e:
        # Gérer les erreurs de valeur si la chaîne numérique n'est pas appropriée
        return HttpResponse(
            f"Erreur de valeur lors de la génération du code-barres EAN13 : {e}. "
            f"Assurez-vous que le matricule est un nombre valide après traitement.", 
            status=400
        )

    # Crée une réponse HTTP avec l'image PNG
    response = HttpResponse(buffer.getvalue(), content_type='image/png')
    # Nom du fichier pour le téléchargement
    response['Content-Disposition'] = f'attachment; filename="barcode_EAN13_{employe.matricule}.png"'
    return response
    
    return response
from django.views.generic import ListView
from .models import Pointage
from datetime import datetime, time

class PointageListView(ListView):
    model = Pointage
    template_name = 'rh_app/pointage_list.html'
    context_object_name = 'pointages'
    paginate_by = 15

    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Récupérer les paramètres de la requête
        start_date_str = self.request.GET.get('start_date')
        start_time_str = self.request.GET.get('start_time')
        end_date_str = self.request.GET.get('end_date')
        end_time_str = self.request.GET.get('end_time')

        # Gérer la date de début
        if start_date_str:
            try:
                start_date_obj = datetime.strptime(start_date_str, '%Y-%m-%d').date()
                queryset = queryset.filter(date_pointage__gte=start_date_obj)

                # Si l'heure de début est aussi spécifiée, on filtre également par l'heure
                if start_time_str:
                    start_time_obj = datetime.strptime(start_time_str, '%H:%M').time()
                    queryset = queryset.filter(heure_entree__gte=start_time_obj)

            except (ValueError, TypeError):
                pass  # Ignorer si le format est invalide

        # Gérer la date de fin
        if end_date_str:
            try:
                end_date_obj = datetime.strptime(end_date_str, '%Y-%m-%d').date()
                queryset = queryset.filter(date_pointage__lte=end_date_obj)

                # Si l'heure de fin est aussi spécifiée, on filtre également par l'heure
                if end_time_str:
                    end_time_obj = datetime.strptime(end_time_str, '%H:%M').time()
                    queryset = queryset.filter(heure_sortie__lte=end_time_obj)

            except (ValueError, TypeError):
                pass

        return queryset.order_by('-date_pointage', '-heure_entree')
    
    
from django.shortcuts import render, get_object_or_404
from .models import Employe, Pointage

def pointage_print_view(request, pk):
    employe = get_object_or_404(Employe, pk=pk)
    pointages = Pointage.objects.filter(employe=employe).order_by('date_pointage')
    context = {
        'employe': employe,
        'pointages': pointages,
    }
    return render(request, 'rh_app/pointage_print.html', context)


