from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import InscriptionForm, MessageForm, ProduitForm
from .models import Message, Produit

User = get_user_model()


def liste_produits(request):
    produits = Produit.objects.select_related('proprietaire').all()
    return render(request, 'boutique/liste_produits.html', {
        'produits': produits,
        'nombre_produits': produits.count(),
    })


def detail_produit(request, pk):
    produit = get_object_or_404(Produit.objects.select_related('proprietaire'), pk=pk)
    return render(request, 'boutique/detail_produit.html', {
        'produit': produit,
        'peut_modifier': _peut_modifier(request.user, produit),
    })


def _peut_modifier(user, produit):
    if not user.is_authenticated:
        return False
    if user.is_staff:
        return True
    return produit.proprietaire_id is not None and produit.proprietaire_id == user.id


@login_required
def ajouter_produit(request):
    if request.method == 'POST':
        form = ProduitForm(request.POST, request.FILES)
        if form.is_valid():
            produit = form.save(commit=False)
            produit.proprietaire = request.user
            produit.save()
            messages.success(request, f'« {produit.nom} » a été ajouté à la collection.')
            return redirect('boutique:liste_produits')
    else:
        form = ProduitForm()
    return render(request, 'boutique/ajouter_produit.html', {'form': form})


@login_required
def modifier_produit(request, pk):
    produit = get_object_or_404(Produit, pk=pk)
    if not _peut_modifier(request.user, produit):
        messages.error(request, 'Seul le propriétaire de cette pièce peut la modifier.')
        return redirect('boutique:detail_produit', pk=produit.pk)
    if request.method == 'POST':
        form = ProduitForm(request.POST, request.FILES, instance=produit)
        if form.is_valid():
            form.save()
            messages.success(request, f'« {produit.nom} » a été mis à jour.')
            return redirect('boutique:detail_produit', pk=produit.pk)
    else:
        form = ProduitForm(instance=produit)
    return render(request, 'boutique/modifier_produit.html', {
        'form': form,
        'produit': produit,
    })


@login_required
@require_POST
def supprimer_produit(request, pk):
    produit = get_object_or_404(Produit, pk=pk)
    if not _peut_modifier(request.user, produit):
        messages.error(request, 'Seul le propriétaire de cette pièce peut la retirer.')
        return redirect('boutique:detail_produit', pk=produit.pk)
    nom = produit.nom
    image = produit.image
    produit.delete()
    if image:
        image.delete(save=False)
    messages.success(request, f'« {nom} » a été supprimé de la collection.')
    return redirect('boutique:liste_produits')


@login_required
def confirmer_suppression(request, pk):
    produit = get_object_or_404(Produit, pk=pk)
    if not _peut_modifier(request.user, produit):
        messages.error(request, 'Seul le propriétaire de cette pièce peut la retirer.')
        return redirect('boutique:detail_produit', pk=produit.pk)
    return render(request, 'boutique/supprimer_produit.html', {'produit': produit})


def inscription(request):
    if request.user.is_authenticated:
        return redirect('boutique:liste_produits')
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Bienvenue, {user.username}. Votre compte est prêt.')
            return redirect('boutique:liste_produits')
    else:
        form = InscriptionForm()
    return render(request, 'boutique/inscription.html', {'form': form})


def _conversations(user):
    fil = (
        Message.objects
        .filter(Q(expediteur=user) | Q(destinataire=user))
        .select_related('expediteur', 'destinataire', 'produit')
        .order_by('-date_envoi')
    )
    threads = {}
    for msg in fil:
        autre = msg.destinataire if msg.expediteur_id == user.id else msg.expediteur
        cle = (autre.id, msg.produit_id)
        thread = threads.get(cle)
        if thread is None:
            thread = threads[cle] = {
                'autre': autre,
                'produit': msg.produit,
                'dernier': msg,
                'non_lus': 0,
            }
        if msg.destinataire_id == user.id and not msg.lu:
            thread['non_lus'] += 1
    return sorted(threads.values(), key=lambda t: t['dernier'].date_envoi, reverse=True)


@login_required
def boite_reception(request):
    conversations = _conversations(request.user)
    return render(request, 'boutique/messages.html', {
        'conversations': conversations,
        'total_non_lus': sum(c['non_lus'] for c in conversations),
    })


@login_required
def conversation(request, user_pk, produit_pk=None):
    autre = get_object_or_404(User, pk=user_pk)
    if autre == request.user:
        messages.info(request, 'Vous ne pouvez pas ouvrir une conversation avec vous-même.')
        return redirect('boutique:boite_reception')
    produit = get_object_or_404(Produit, pk=produit_pk) if produit_pk else None

    filtre = (
        Q(expediteur=request.user, destinataire=autre)
        | Q(expediteur=autre, destinataire=request.user)
    )
    if produit is not None:
        filtre &= Q(produit=produit)
    else:
        filtre &= Q(produit__isnull=True)

    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            msg = form.save(commit=False)
            msg.expediteur = request.user
            msg.destinataire = autre
            msg.produit = produit
            msg.save()
            if produit is not None:
                return redirect('boutique:conversation_produit', user_pk=autre.pk, produit_pk=produit.pk)
            return redirect('boutique:conversation', user_pk=autre.pk)
    else:
        form = MessageForm()

    fil = (
        Message.objects.filter(filtre)
        .select_related('expediteur', 'destinataire', 'produit')
    )
    Message.objects.filter(filtre, destinataire=request.user, lu=False).update(lu=True)

    return render(request, 'boutique/conversation.html', {
        'autre': autre,
        'produit': produit,
        'fil': fil,
        'form': form,
    })
