import csv
from io import StringIO
from pathlib import Path

from django.core.management import call_command, CommandError
from django.test import TestCase

from .management.commands.sync_boong_menu import RETIRED
from .models import MenuCategory, MenuItem, MenuItemVariant, Restaurant


class BoongMenuTests(TestCase):
    def sync(self, apply=True):
        call_command("sync_boong_menu", apply=apply, stdout=StringIO())

    def test_existing_menu(self):
        restaurant = Restaurant.objects.first() or Restaurant.objects.create(name="Boong")
        category = MenuCategory.objects.create(restaurant=restaurant, name="Soups")
        with Path(__file__).with_name("management").joinpath("commands/boong.csv").open() as file:
            names = {r["previous"] for r in csv.DictReader(file) if r["previous"]}
        for name in names | RETIRED:
            MenuItem.objects.create(category=category, name=name, price=1)
        pad = MenuItem.objects.get(name="Pad Thai")
        pad.is_featured = True
        pad.photo = "menu_items/pad.jpg"
        pad.save()
        MenuItemVariant.objects.create(menu_item=pad, name="old", price=1)
        self.sync(apply=False)
        self.assertEqual(MenuItem.objects.count(), 95)
        self.sync()
        self.sync()
        pad.refresh_from_db()
        self.assertTrue(pad.is_featured)
        self.assertEqual(pad.photo.name, "menu_items/pad.jpg")
        self.assertEqual(list(pad.variants.values_list("price", flat=True)), [209, 219, 235, 205, 275])
        self.assertEqual(MenuItem.objects.filter(is_active=True).count(), 140)
        self.assertFalse(MenuItem.objects.filter(name__in=RETIRED, is_active=True).exists())
        for lang, title in [("en", "Avocado salad"), ("cs", "Avokádový salát")]:
            self.client.cookies["django_language"] = lang
            response = self.client.get("/menu/")
            self.assertContains(response, "<h3>", count=140)
            self.assertContains(response, title)
            self.assertContains(response, "1839.00 Kč")
            self.assertNotContains(response, "Hranolky")

    def test_unknown_menu_is_preserved(self):
        restaurant = Restaurant.objects.first() or Restaurant.objects.create(name="Boong")
        category = MenuCategory.objects.create(restaurant=restaurant, name="Soup")
        MenuItem.objects.create(category=category, name="New dish", price=10)
        with self.assertRaises(CommandError):
            self.sync()
        self.assertEqual(MenuItem.objects.count(), 1)

    def test_house_selection_and_missing_photo_fallbacks(self):
        restaurant = Restaurant.objects.first() or Restaurant.objects.create(name="Boong")
        self.sync()
        dishes = MenuItem.objects.filter(category__restaurant=restaurant, is_featured=True)
        self.assertSetEqual(set(dishes.values_list("name", flat=True)), {
            "Pho soup", "Hoisin Fondue", "Red curry ramen",
        })
        MenuItem.objects.filter(name="Yellow curry ramen").update(
            is_featured=True, photo="menu_items/missing.jpg"
        )
        response = self.client.get("/", HTTP_ACCEPT_LANGUAGE="cs")
        self.assertContains(response, "Ramen na červeném kari")
        self.assertContains(response, "od 255 Kč")
        self.assertNotContains(response, "menu-1.jpg")
        self.assertNotContains(response, "missing.jpg")
        for crop in ("yellow", "red", "hoisin", "pho"):
            self.assertContains(response, f"favorite-photo--{crop}", count=2)
