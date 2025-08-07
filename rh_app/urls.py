from django.urls import path
from django.views.generic import TemplateView
from .views import (
    RHLoginView, RHLogoutView, DashboardView,
    EmployeListView, EmployeDetailView, EmployeCreateView, EmployeUpdateView, EmployeDeleteView,
    DepartementListView, DepartementDetailView, DepartementCreateView, DepartementUpdateView, DepartementDeleteView,
    PointageListView, PointageDetailView, PointageCreateView, PointageUpdateView, PointageDeleteView,
    CongeListView, CongeDetailView, CongeCreateView, CongeUpdateView, CongeDeleteView,
    PermissionListView, PermissionDetailView, PermissionCreateView, PermissionUpdateView, PermissionDeleteView,
    RecuperationListView, RecuperationDetailView, RecuperationCreateView, RecuperationUpdateView, RecuperationDeleteView,
    EtatDeSalaireListView, EtatDeSalaireDetailView, EtatDeSalaireCreateView, EtatDeSalaireUpdateView, EtatDeSalaireDeleteView,
    api_pointage_scan,
    generate_qrcode_png,
    GeneratePayslipPDFView,# Importez la nouvelle vue PDF
    generate_barcode,
    pointage_print_view
)

urlpatterns = [
    # URLs d'Authentification
    path('', RHLoginView.as_view(), name='rh_login'),
    path('logout/', RHLogoutView.as_view(), name='rh_logout'),

    # Tableau de Bord (page d'accueil de l'application RH)
    path('dashboard/', DashboardView.as_view(), name='rh_dashboard'),

    # URLs pour la Gestion des Employés
    path('employes/', EmployeListView.as_view(), name='employe_list'),
    path('employes/<int:pk>/', EmployeDetailView.as_view(), name='employe_detail'),
    path('employes/creer/', EmployeCreateView.as_view(), name='employe_create'),
    path('employes/<int:pk>/modifier/', EmployeUpdateView.as_view(), name='employe_update'),
    path('employes/<int:pk>/supprimer/', EmployeDeleteView.as_view(), name='employe_delete'),
    path('employes/<int:pk>/qrcode/', generate_qrcode_png, name='employe_qrcode_png'),
    path('employe/<int:pk>/generate_barcode/', generate_barcode, name='generate_barcode'),

    # URLs pour la Gestion des Départements
    path('departements/', DepartementListView.as_view(), name='departement_list'),
    path('departements/<int:pk>/', DepartementDetailView.as_view(), name='departement_detail'),
    path('departements/creer/', DepartementCreateView.as_view(), name='departement_create'),
    path('departements/<int:pk>/modifier/', DepartementUpdateView.as_view(), name='departement_update'),
    path('departements/<int:pk>/supprimer/', DepartementDeleteView.as_view(), name='departement_delete'),

    # URLs pour la Gestion des Pointages
    path('pointages/', PointageListView.as_view(), name='pointage_list'),
    path('pointages/<int:pk>/', PointageDetailView.as_view(), name='pointage_detail'),
    path('pointages/creer/', PointageCreateView.as_view(), name='pointage_create'),
    path('pointages/<int:pk>/modifier/', PointageUpdateView.as_view(), name='pointage_update'),
    path('pointages/<int:pk>/supprimer/', PointageDeleteView.as_view(), name='pointage_delete'),
    path('pointage/print/<int:pk>/', pointage_print_view, name='pointage_print'),

    # URLs pour la Gestion des Congés
    path('conges/', CongeListView.as_view(), name='conge_list'),
    path('conges/<int:pk>/', CongeDetailView.as_view(), name='conge_detail'),
    path('conges/creer/', CongeCreateView.as_view(), name='conge_create'),
    path('conges/<int:pk>/modifier/', CongeUpdateView.as_view(), name='conge_update'),
    path('conges/<int:pk>/supprimer/', CongeDeleteView.as_view(), name='conge_delete'),

    # URLs pour la Gestion des Permissions
    path('permissions/', PermissionListView.as_view(), name='permission_list'),
    path('permissions/<int:pk>/', PermissionDetailView.as_view(), name='permission_detail'),
    path('permissions/creer/', PermissionCreateView.as_view(), name='permission_create'),
    path('permissions/<int:pk>/modifier/', PermissionUpdateView.as_view(), name='permission_update'),
    path('permissions/<int:pk>/supprimer/', PermissionDeleteView.as_view(), name='permission_delete'),

    # URLs pour la Gestion des Récupérations
    path('recuperations/', RecuperationListView.as_view(), name='recuperation_list'),
    path('recuperations/<int:pk>/', RecuperationDetailView.as_view(), name='recuperation_detail'),
    path('recuperations/creer/', RecuperationCreateView.as_view(), name='recuperation_create'),
    path('recuperations/<int:pk>/modifier/', RecuperationUpdateView.as_view(), name='recuperation_update'),
    path('recuperations/<int:pk>/supprimer/', RecuperationDeleteView.as_view(), name='recuperation_delete'),

    # URLs pour la Gestion de l'État de Salaire
    path('salaires/', EtatDeSalaireListView.as_view(), name='etatsalaire_list'),
    path('salaires/<int:pk>/', EtatDeSalaireDetailView.as_view(), name='etatsalaire_detail'),
    path('salaires/creer/', EtatDeSalaireCreateView.as_view(), name='etatsalaire_create'),
    path('salaires/<int:pk>/modifier/', EtatDeSalaireUpdateView.as_view(), name='etatsalaire_update'),
    path('salaires/<int:pk>/supprimer/', EtatDeSalaireDeleteView.as_view(), name='etatsalaire_delete'),
    path('salaires/<int:pk>/pdf/', GeneratePayslipPDFView.as_view(), name='generate_payslip_pdf'), # Nouvelle URL pour le PDF

    # URLs pour le Kiosque de Pointage et son API
    path('api/pointage_scan/', api_pointage_scan, name='api_pointage_scan'),
    path('kiosk/', TemplateView.as_view(template_name='rh_app/kiosk_scan.html'), name='kiosk_scan'),
]
