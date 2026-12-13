from django.conf import settings
from django.db import models
from django.urls import reverse


class Produit(models.Model):
    nom = models.CharField(max_length=100)
    description = models.TextField()
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='produits/', blank=True, null=True)
    proprietaire = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='produits',
        verbose_name='proposée par',
    )
    date_ajout = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_ajout']
        verbose_name = 'produit'
        verbose_name_plural = 'produits'

    def __str__(self):
        return self.nom

    def get_absolute_url(self):
        return reverse('boutique:detail_produit', args=[self.pk])


class Message(models.Model):
    expediteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='messages_envoyes',
        verbose_name='expéditeur',
    )
    destinataire = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='messages_recus',
        verbose_name='destinataire',
    )
    produit = models.ForeignKey(
        Produit,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='messages',
        verbose_name='pièce concernée',
    )
    corps = models.TextField('message', max_length=2000)
    date_envoi = models.DateTimeField('envoyé le', auto_now_add=True)
    lu = models.BooleanField('lu', default=False)

    class Meta:
        ordering = ['date_envoi']
        verbose_name = 'message'
        verbose_name_plural = 'messages'

    def __str__(self):
        return f'{self.expediteur} → {self.destinataire} · {self.date_envoi:%d/%m/%Y %H:%M}'
