from django.contrib.auth import views as auth_views
from django.urls import path

from . import views
from .forms import ConnexionForm

app_name = 'boutique'

urlpatterns = [
    path('', views.liste_produits, name='liste_produits'),
    path('produit/<int:pk>/', views.detail_produit, name='detail_produit'),
    path('ajouter/', views.ajouter_produit, name='ajouter_produit'),
    path('modifier/<int:pk>/', views.modifier_produit, name='modifier_produit'),
    path('supprimer/<int:pk>/', views.confirmer_suppression, name='supprimer_produit'),
    path('supprimer/<int:pk>/confirmer/', views.supprimer_produit, name='confirmer_suppression'),
    path('connexion/', auth_views.LoginView.as_view(
        template_name='boutique/connexion.html',
        authentication_form=ConnexionForm,
        redirect_authenticated_user=True,
    ), name='connexion'),
    path('inscription/', views.inscription, name='inscription'),
    path('deconnexion/', auth_views.LogoutView.as_view(), name='deconnexion'),
    path('messages/', views.boite_reception, name='boite_reception'),
    path('messages/avec/<int:user_pk>/', views.conversation, name='conversation'),
    path('messages/avec/<int:user_pk>/produit/<int:produit_pk>/', views.conversation, name='conversation_produit'),
]
