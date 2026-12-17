from django.urls import path

from . import views

urlpatterns = [
    path("", views.liste_livres, name="liste_livres"),
    path("livres/<int:pk>/", views.detail_livre, name="detail_livre"),
    path("livres/<int:pk>/emprunter/", views.emprunter, name="emprunter"),
    path("emprunts/", views.liste_emprunts, name="liste_emprunts"),
    path("emprunts/<int:pk>/rendre/", views.rendre, name="rendre"),
]
