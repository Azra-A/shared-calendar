from django.apps import AppConfig
from django.db.models.signals import post_migrate


def populate_group_permissions(sender, **kwargs):
    from django.contrib.auth.models import Group, Permission

    moderators, _ = Group.objects.get_or_create(name='Content Moderators')
    base_mod_perms = Permission.objects.filter(content_type__app_label__in=['calendars', 'events'])
    moderator_perms = (
        base_mod_perms.filter(codename__startswith='view_')
        | base_mod_perms.filter(codename__startswith='change_')
        | base_mod_perms.filter(codename__startswith='delete_')
    )
    moderators.permissions.set(moderator_perms)

    members, _ = Group.objects.get_or_create(name='Standard Members')
    base_member_perms = Permission.objects.filter(
        content_type__app_label__in=['calendars', 'events', 'invitations']
    )
    member_perms = (
        base_member_perms.filter(codename__startswith='view_')
        | base_member_perms.filter(codename__startswith='add_')
    )
    members.permissions.set(member_perms)


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'

    def ready(self):
        post_migrate.connect(populate_group_permissions)
