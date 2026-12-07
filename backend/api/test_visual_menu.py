import tempfile
from io import BytesIO

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from .site_context import get_or_create_primary_restaurant


def test_image():
    output = BytesIO()
    Image.new("RGB", (4, 4), "white").save(output, "PNG")
    return SimpleUploadedFile("menu.png", output.getvalue(), content_type="image/png")


class VisualMenuTests(TestCase):
    def test_publish_selected_page_with_menu_permission(self):
        restaurant = get_or_create_primary_restaurant()
        user = User.objects.create_user("editor")
        user.groups.add(Group.objects.get_or_create(name="Boong team")[0])
        self.client.force_login(user)
        url = reverse("visual_menu_editor")
        self.assertEqual(self.client.post(url).status_code, 403)
        user.groups.add(Group.objects.get_or_create(name="Boong menu editors")[0])
        with tempfile.TemporaryDirectory() as media, self.settings(MEDIA_ROOT=media):
            self.assertContains(self.client.get(url), "Publish page")
            response = self.client.post(url, {"page": 2, "image": test_image()}, HTTP_ACCEPT="application/json")
            self.assertEqual(response.status_code, 200)
            self.assertIn(f"/visual-menu/{restaurant.pk}/page_02.jpg", response.json()["url"])
            public = self.client.get(reverse("menu"))
            self.assertContains(public, response.json()["url"])
            self.assertContains(public, "page_01")
            self.assertEqual(self.client.post(url, {"page": 99, "image": test_image()}, HTTP_ACCEPT="application/json").status_code, 400)
