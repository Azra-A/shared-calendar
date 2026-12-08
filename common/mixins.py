from django.contrib.auth.mixins import UserPassesTestMixin


class OwnerRequiredMixin(UserPassesTestMixin):
    owner_field = 'owner'

    def test_func(self):
        obj = self.get_object()
        return getattr(obj, self.owner_field) == self.request.user


class OwnerOrModeratorRequiredMixin(UserPassesTestMixin):
    owner_field = 'owner'
    moderator_permission = None

    def test_func(self):
        obj = self.get_object()
        if getattr(obj, self.owner_field) == self.request.user:
            return True
        if self.moderator_permission and self.request.user.has_perm(self.moderator_permission):
            return True
        return False
