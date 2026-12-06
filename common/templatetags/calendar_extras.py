from django import template

register = template.Library()


@register.filter
def status_badge(status):
    mapping = {
        'pending': 'warning',
        'accepted': 'success',
        'declined': 'danger',
        'going': 'success',
        'maybe': 'info',
    }
    return mapping.get(str(status).lower(), 'secondary')


@register.simple_tag
def pending_invitations_count(user):
    if not user.is_authenticated:
        return 0
    return user.received_invitations.filter(status='pending').count()

