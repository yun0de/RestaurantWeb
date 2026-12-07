from functools import cached_property, wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect
from django.views.decorators.cache import never_cache


OWNER_GROUP_NAME = "Owner"
TEAM = "Boong team"
FOOTER = "Boong footer editors"
MENU = "Boong menu editors"
TEMP_PASSWORD = "Boong temporary password"


class PanelAccess:
    def __init__(self, user):
        self.user = user

    @cached_property
    def groups(self):
        if not self.user.is_authenticated or not self.user.is_active:
            return set()
        return set(self.user.groups.values_list("name", flat=True))

    @property
    def owner(self):
        return self.user.is_active and (self.user.is_superuser or OWNER_GROUP_NAME in self.groups)

    @property
    def member(self):
        return self.owner or TEAM in self.groups

    @property
    def footer(self):
        return self.owner or (self.member and FOOTER in self.groups)

    @property
    def menu(self):
        return self.owner or (self.member and MENU in self.groups)

    @property
    def temporary(self):
        return TEMP_PASSWORD in self.groups


def panel_context(request):
    if not hasattr(request, "_panel_access"):
        request._panel_access = PanelAccess(request.user)
    return {"panel": request._panel_access}


def owner_required(view_func):
    @login_required
    @never_cache
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        access = panel_context(request)["panel"]
        if not access.member:
            raise PermissionDenied
        if access.temporary:
            return redirect("owner_password")
        return view_func(request, *args, **kwargs)

    return wrapper


def permission_required(capability):
    def decorate(view):
        @owner_required
        @wraps(view)
        def guarded(request, *args, **kwargs):
            if not getattr(panel_context(request)["panel"], capability):
                raise PermissionDenied
            return view(request, *args, **kwargs)
        return guarded
    return decorate
