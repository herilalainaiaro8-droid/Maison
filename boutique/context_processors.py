from .models import Message


def messages_non_lus(request):
    user = getattr(request, 'user', None)
    if user is None or not user.is_authenticated:
        return {'messages_non_lus_total': 0}
    return {
        'messages_non_lus_total': Message.objects.filter(
            destinataire=user, lu=False
        ).count(),
    }
