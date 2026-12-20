from django.db.models import Prefetch
from django.shortcuts import render

from .favorites import favorite
from .models import MenuCategory, MenuItem
from .visual_menu import menu_pages
from .site_context import get_primary_restaurant

def home(request):
    restaurant = get_primary_restaurant()
    featured_items = (
        MenuItem.objects
        .filter(category__restaurant=restaurant, is_active=True, is_featured=True)
        .prefetch_related("variants")
        .order_by("sort_order", "id")[:6]
    )

    return render(request, "home.html", {
        "menu_items": [favorite(item) for item in featured_items]
    })


def reservations(request):
    # simple placeholder reservations page (expand later to handle forms)
    return render(request, "reservations.html")



def menu_page(request):
    restaurant = get_primary_restaurant()
    ordered_items = MenuItem.objects.filter(
        category__restaurant=restaurant, is_active=True
    ).prefetch_related("variants").order_by("sort_order", "id")
    categories = MenuCategory.objects.prefetch_related(
        Prefetch("items", queryset=ordered_items)
    ).filter(restaurant=restaurant)
    return render(request, "menu.html", {
        "categories": categories, "visual_pages": menu_pages(restaurant),
    })
