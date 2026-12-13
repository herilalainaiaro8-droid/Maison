from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Message, Produit

User = get_user_model()


def make_user(username='hery', password='Maison!2026', **kwargs):
    return User.objects.create_user(username=username, password=password, **kwargs)


def make_produit(owner=None, **kwargs):
    defaults = {
        'nom': 'Vase en terre cuite',
        'description': 'Vase tourné main.',
        'prix': '85000.00',
    }
    defaults.update(kwargs)
    return Produit.objects.create(proprietaire=owner, **defaults)


class ListeProduitsTest(TestCase):
    def test_collection_accessible_sans_compte(self):
        response = self.client.get(reverse('boutique:liste_produits'))
        self.assertEqual(response.status_code, 200)

    def test_collection_affiche_les_pieces(self):
        make_produit(nom='Corbeille tressée')
        response = self.client.get(reverse('boutique:liste_produits'))
        self.assertContains(response, 'Corbeille tressée')


class AuthTest(TestCase):
    def test_ajouter_exige_une_connexion(self):
        response = self.client.get(reverse('boutique:ajouter_produit'))
        self.assertRedirects(
            response,
            f"{reverse('boutique:connexion')}?next={reverse('boutique:ajouter_produit')}",
        )

    def test_inscription_cree_un_compte_et_connecte(self):
        response = self.client.post(reverse('boutique:inscription'), {
            'username': 'voahangy',
            'email': 'voahangy@example.mg',
            'password1': 'Katsaka!2026',
            'password2': 'Katsaka!2026',
        })
        self.assertRedirects(response, reverse('boutique:liste_produits'))
        self.assertTrue(User.objects.filter(username='voahangy').exists())
        response = self.client.get(reverse('boutique:liste_produits'))
        self.assertTrue(response.context['user'].is_authenticated)

    def test_connexion_valide(self):
        make_user()
        response = self.client.post(reverse('boutique:connexion'), {
            'username': 'hery',
            'password': 'Maison!2026',
        })
        self.assertRedirects(response, reverse('boutique:liste_produits'))

    def test_connexion_invalide(self):
        make_user()
        response = self.client.post(reverse('boutique:connexion'), {
            'username': 'hery',
            'password': 'mauvais-mot-de-passe',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Saisissez un nom')

    def test_deconnexion(self):
        make_user()
        self.client.login(username='hery', password='Maison!2026')
        response = self.client.post(reverse('boutique:deconnexion'))
        self.assertRedirects(response, reverse('boutique:liste_produits'))
        response = self.client.get(reverse('boutique:liste_produits'))
        self.assertFalse(response.context['user'].is_authenticated)


class PermissionsTest(TestCase):
    def setUp(self):
        self.proprietaire = make_user('hery')
        self.autre = make_user('toky')
        self.produit = make_produit(owner=self.proprietaire)

    def test_proprietaire_peut_modifier(self):
        self.client.login(username='hery', password='Maison!2026')
        response = self.client.get(reverse('boutique:modifier_produit', args=[self.produit.pk]))
        self.assertEqual(response.status_code, 200)

    def test_non_proprietaire_ne_peut_pas_modifier(self):
        self.client.login(username='toky', password='Maison!2026')
        response = self.client.get(reverse('boutique:modifier_produit', args=[self.produit.pk]))
        self.assertRedirects(response, reverse('boutique:detail_produit', args=[self.produit.pk]))

    def test_non_proprietaire_ne_peut_pas_supprimer(self):
        self.client.login(username='toky', password='Maison!2026')
        response = self.client.post(reverse('boutique:confirmer_suppression', args=[self.produit.pk]))
        self.assertRedirects(response, reverse('boutique:detail_produit', args=[self.produit.pk]))
        self.assertTrue(Produit.objects.filter(pk=self.produit.pk).exists())

    def test_staff_peut_modifier(self):
        make_user('admin', is_staff=True, is_superuser=True)
        self.client.login(username='admin', password='Maison!2026')
        response = self.client.get(reverse('boutique:modifier_produit', args=[self.produit.pk]))
        self.assertEqual(response.status_code, 200)

    def test_piece_sans_proprietaire_reservee_au_staff(self):
        orpheline = make_produit(owner=None, nom='Pièce ancienne')
        self.client.login(username='toky', password='Maison!2026')
        response = self.client.get(reverse('boutique:modifier_produit', args=[orpheline.pk]))
        self.assertRedirects(response, reverse('boutique:detail_produit', args=[orpheline.pk]))


class MessagerieTest(TestCase):
    def setUp(self):
        self.hery = make_user('hery')
        self.voahangy = make_user('voahangy')
        self.produit = make_produit(owner=self.hery)

    def test_messagerie_exige_une_connexion(self):
        response = self.client.get(reverse('boutique:boite_reception'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('boutique:connexion'), response.url)

    def test_envoi_message_lie_au_produit(self):
        self.client.login(username='voahangy', password='Maison!2026')
        response = self.client.post(
            reverse('boutique:conversation_produit', args=[self.hery.pk, self.produit.pk]),
            {'corps': 'Le vase est-il disponible ?'},
        )
        self.assertRedirects(
            response,
            reverse('boutique:conversation_produit', args=[self.hery.pk, self.produit.pk]),
        )
        msg = Message.objects.get()
        self.assertEqual(msg.expediteur, self.voahangy)
        self.assertEqual(msg.destinataire, self.hery)
        self.assertEqual(msg.produit, self.produit)
        self.assertFalse(msg.lu)

    def test_ouverture_conversation_marque_les_messages_lus(self):
        Message.objects.create(expediteur=self.hery, destinataire=self.voahangy, corps='Bonjour', produit=self.produit)
        self.client.login(username='voahangy', password='Maison!2026')
        self.client.get(reverse('boutique:conversation_produit', args=[self.hery.pk, self.produit.pk]))
        self.assertTrue(Message.objects.get().lu)

    def test_conversation_generale_separee_du_fil_produit(self):
        Message.objects.create(expediteur=self.hery, destinataire=self.voahangy, corps='message-general-unique')
        Message.objects.create(expediteur=self.hery, destinataire=self.voahangy, corps='message-produit-unique', produit=self.produit)
        self.client.login(username='voahangy', password='Maison!2026')
        response = self.client.get(reverse('boutique:conversation', args=[self.hery.pk]))
        self.assertContains(response, 'message-general-unique')
        self.assertNotContains(response, 'message-produit-unique')

    def test_conversation_avec_soi_meme_redirige(self):
        self.client.login(username='hery', password='Maison!2026')
        response = self.client.get(reverse('boutique:conversation', args=[self.hery.pk]))
        self.assertRedirects(response, reverse('boutique:boite_reception'))

    def test_boite_reception_liste_les_conversations(self):
        Message.objects.create(expediteur=self.voahangy, destinataire=self.hery, corps='Bonjour Hery', produit=self.produit)
        self.client.login(username='hery', password='Maison!2026')
        response = self.client.get(reverse('boutique:boite_reception'))
        self.assertContains(response, 'voahangy')
        self.assertEqual(response.context['total_non_lus'], 1)

    def test_badge_non_lus_dans_le_contexte(self):
        Message.objects.create(expediteur=self.voahangy, destinataire=self.hery, corps='Bonjour')
        self.client.login(username='hery', password='Maison!2026')
        response = self.client.get(reverse('boutique:liste_produits'))
        self.assertEqual(response.context['messages_non_lus_total'], 1)
