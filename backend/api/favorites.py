"""Presentation of the owner-selected dishes on the homepage."""

from django.templatetags.static import static
from django.utils.translation import get_language


# The two menu sheets are fixed snapshots. Future owner uploads can change page
# layouts, so the crops in style.css must stay paired with these files.
MENU_PHOTOS = {
    "hoisin fondue": ("favorites/page_09.jpg", "hoisin"),
    "kachna fondue": ("favorites/page_09.jpg", "hoisin"),
    "duck fondue": ("favorites/page_09.jpg", "hoisin"),
    "red curry ramen": ("favorites/page_10.jpg", "red"),
    "červené ramen kari": ("favorites/page_10.jpg", "red"),
    "ramen na červeném kari": ("favorites/page_10.jpg", "red"),
    "yellow curry ramen": ("favorites/page_10.jpg", "yellow"),
    "žluté ramen kari": ("favorites/page_10.jpg", "yellow"),
    "ramen na žlutém kari": ("favorites/page_10.jpg", "yellow"),
    "pho soup": ("menu/page_04.jpg", "pho"),
    "pho bo": ("menu/page_04.jpg", "pho"),
}


def favorite(item):
    cs = get_language() == "cs"
    title = (item.name_alternative if cs else item.name) or item.name
    description = (item.description_alternative if cs else item.description) or item.description
    photo, crop = None, ""
    if item.photo and item.photo.storage.exists(item.photo.name):
        photo = item.photo.url
    else:
        for name in (item.name, item.name_alternative):
            match = MENU_PHOTOS.get(name.strip().casefold())
            if match:
                filename, crop = match
                photo = static(f"img/{filename}")
                break

    variants = list(item.variants.all())
    prices = [v.price for v in variants] or [item.price]
    return {
        "id": item.pk,
        "title": title,
        "description": description,
        "photo": photo,
        "crop": crop,
        "price": min(prices),
        "varies": min(prices) != max(prices),
        "variants": variants,
    }
