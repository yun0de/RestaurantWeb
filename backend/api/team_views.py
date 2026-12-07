from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import TeamUserForm
from .owner_access import FOOTER, MENU, OWNER_GROUP_NAME, TEAM, TEMP_PASSWORD, permission_required


def team_users():
    return get_user_model().objects.filter(
        groups__name=TEAM, is_superuser=False, is_staff=False
    ).exclude(groups__name=OWNER_GROUP_NAME)


@permission_required("owner")
def user_list(request):
    return render(request, "owner/users.html", {"members": team_users().order_by("username")})


@permission_required("owner")
@require_http_methods(["GET", "POST"])
@transaction.atomic
def user_form(request, pk=None):
    user = get_object_or_404(team_users().select_for_update(), pk=pk) if pk else None
    groups = set(user.groups.values_list("name", flat=True)) if user else set()
    form = TeamUserForm(
        request.POST if request.method == "POST" else None, instance=user,
        initial={"edit_footer": FOOTER in groups, "edit_menu": MENU in groups},
    )
    if form.is_bound and form.is_valid():
        member = form.save(commit=False)
        if user is None:
            member.set_password(form.cleaned_data["initial_password"])
        member.save()
        if user is None:
            for name in (TEAM, TEMP_PASSWORD):
                member.groups.add(Group.objects.get_or_create(name=name)[0])
        for field, name in (("edit_footer", FOOTER), ("edit_menu", MENU)):
            if form.cleaned_data[field]:
                member.groups.add(Group.objects.get_or_create(name=name)[0])
            else:
                member.groups.remove(*Group.objects.filter(name=name))
        messages.success(request, "User saved.")
        return redirect("team_users")
    return render(request, "owner/team_form.html", {"form": form, "member": user})


@permission_required("owner")
@require_http_methods(["GET", "POST"])
def user_delete(request, pk):
    member = get_object_or_404(team_users(), pk=pk)
    if request.method == "POST":
        member.delete()
        messages.success(request, "User deleted.")
        return redirect("team_users")
    return render(request, "owner/team_delete.html", {"member": member})
