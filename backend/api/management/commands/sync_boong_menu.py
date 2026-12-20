"""One-time text menu update from boongrestaurant.cz/menu/#menu-pdf (20 pages)."""

import csv
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from api.models import MenuCategory, MenuItem, MenuItemVariant
from api.site_context import get_primary_restaurant


RETIRED = {"Domácí nudle s kachnou", "Tom Yum", "Pho Ga", "Maso se zeleninou", "Hranolky / French Fries"}


class Command(BaseCommand):
    help = "Preview the Boong menu replacement. Pass --apply to write it."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        restaurant = get_primary_restaurant()
        if not restaurant:
            raise CommandError("No primary restaurant.")

        with Path(__file__).with_name("boong.csv").open(encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file))

        active = list(MenuItem.objects.select_for_update().filter(
            category__restaurant=restaurant, is_active=True
        ))
        existing = {item.name.strip(): item for item in active}
        previous = {row["previous"] for row in rows if row["previous"]} | RETIRED
        current = {row["name"] for row in rows}
        if len(active) != len(existing) or len(current) != len(rows):
            raise CommandError("Duplicate dish names. Review the menu manually.")
        if existing.keys() == current:
            self.stdout.write("Updated item names already present. No changes.")
            return
        if existing and existing.keys() != previous:
            raise CommandError("Menu differs from the original Boong menu. Review before updating.")

        # Two of the original four favorites retire with this menu. Keep the
        # surviving dishes and feature ramen unless the owner changed the lineup.
        featured = {name for name, item in existing.items() if item.is_featured}
        use_house_selection = not active or featured == {
            "Pho Bo", "Domácí nudle s kachnou", "Tom Yum", "Kachna Fondue"
        }
        if use_house_selection:
            self.stdout.write("Feature Pho soup, Hoisin Fondue and Red curry ramen.")
        self.stdout.write(f"{restaurant}: {len(active)} active items → {len(rows)}")
        for row in rows:
            self.stdout.write(f"{row['previous'] or '+'} → {row['name']}  {row['price'] or row['options']}")
        if existing:
            self.stdout.write("Deactivate: " + ", ".join(sorted(RETIRED)))
        if not options["apply"]:
            self.stdout.write("Preview only.")
            return

        categories = {}
        for order, row in enumerate(rows, 1):
            category = row["category"]
            if category not in categories:
                categories[category], _ = MenuCategory.objects.get_or_create(
                    restaurant=restaurant, name=category,
                    defaults={"name_alternative": row["category_cs"]},
                )
            item = existing.get(row["previous"]) or MenuItem()
            if use_house_selection:
                item.is_featured = row["name"] in {"Pho soup", "Hoisin Fondue", "Red curry ramen"}
            item.category = categories[category]
            item.name = row["name"]
            item.name_alternative = row["name_cs"]
            item.description = row["description"]
            item.description_alternative = row["description_cs"]
            item.price = int(row["price"]) if row["price"] else None
            item.sort_order = order
            item.full_clean(exclude=["photo"])
            item.save()
            item.variants.all().delete()
            for index, option in enumerate(filter(None, row["options"].split("|"))):
                name, price = option.rsplit("=", 1)
                MenuItemVariant.objects.create(
                    menu_item=item, name=name, price=int(price), sort_order=index
                )

        if existing:
            MenuItem.objects.filter(pk__in=[existing[name].pk for name in RETIRED]).update(is_active=False)
