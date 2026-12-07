import os
import tempfile
from pathlib import Path

from django import forms
from django.conf import settings
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.templatetags.static import static
from django.views.decorators.http import require_http_methods
from PIL import Image, ImageOps

from .owner_access import permission_required
from .site_context import get_primary_restaurant, get_or_create_primary_restaurant
from .validators import validate_image_upload


PAGE_NUMBERS = range(1, 21)


def image_path(restaurant, number):
    return Path("visual-menu") / str(restaurant.pk) / f"page_{number:02d}.jpg"


def page_url(restaurant, number):
    if restaurant:
        relative = image_path(restaurant, number)
        try:
            version = (Path(settings.MEDIA_ROOT) / relative).stat().st_mtime_ns
        except FileNotFoundError:
            pass
        else:
            return f"{settings.MEDIA_URL}{relative.as_posix()}?v={version}"
    return static(f"img/menu/page_{number:02d}.jpg")


def menu_pages(restaurant):
    return [{"number": number, "url": page_url(restaurant, number)} for number in PAGE_NUMBERS]


class PageUpload(forms.Form):
    page = forms.TypedChoiceField(choices=[(n, f"Page {n}") for n in PAGE_NUMBERS], coerce=int)
    image = forms.ImageField(label="Menu image", validators=[validate_image_upload],
                             widget=forms.FileInput(attrs={"accept": "image/jpeg,image/png,image/webp"}))


def publish_image(upload, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as pending:
        try:
            with Image.open(upload) as source:
                source.thumbnail((3200, 3200))
                page = ImageOps.exif_transpose(source).convert("RGBA")
                background = Image.new("RGB", page.size, "white")
                background.paste(page, mask=page.getchannel("A"))
                background.save(pending, "JPEG", quality=92, optimize=True)
            pending.flush()
            os.fchmod(pending.fileno(), 0o644)
            os.replace(pending.name, destination)
        finally:
            Path(pending.name).unlink(missing_ok=True)


@permission_required("menu")
@require_http_methods(["GET", "POST"])
def editor(request):
    form = PageUpload()
    restaurant = get_primary_restaurant()
    if request.method == "POST":
        form = PageUpload(request.POST, request.FILES)
        wants_json = request.headers.get("Accept") == "application/json"
        if form.is_valid():
            number = form.cleaned_data["page"]
            restaurant = get_or_create_primary_restaurant()
            try:
                publish_image(form.cleaned_data["image"], Path(settings.MEDIA_ROOT) / image_path(restaurant, number))
            except OSError:
                form.add_error("image", "Could not publish this image. Check the file or try again.")
            else:
                if wants_json:
                    return JsonResponse({"page": number, "url": page_url(restaurant, number)})
                messages.success(request, f"Page {number} published.")
                return redirect("visual_menu_editor")
        if wants_json:
            return JsonResponse({"error": " ".join(str(e) for errors in form.errors.values() for e in errors)}, status=400)
    return render(request, "owner/visual_menu.html", {"form": form, "pages": menu_pages(restaurant)})
