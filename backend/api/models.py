from django.db import models

from .validators import validate_image_upload

class Restaurant(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    address = models.CharField(max_length=300, blank=True)
    opening_hours_text_en = models.TextField(blank=True)
    opening_hours_text_cs = models.TextField(blank=True)
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=40, blank=True)
    cover_image = models.ImageField(
        upload_to='restaurants/', validators=[validate_image_upload], null=True, blank=True
    )

    def __str__(self):
        return self.name

class MenuCategory(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=100)
    name_alternative = models.CharField(max_length=100, blank=True)
    def __str__(self): return self.name

class MenuItem(models.Model):
    category = models.ForeignKey(MenuCategory, on_delete=models.CASCADE, related_name='items')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    name_alternative = models.CharField(max_length=200, blank=True)
    description_alternative = models.TextField(blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    price = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)
    photo = models.ImageField(
        upload_to='menu_items/', validators=[validate_image_upload], null=True, blank=True
    )
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ("sort_order", "id")

    def __str__(self): return self.name

    def formatted_price(self):
        if self.price is None:
            return ""
        return f"{self.price} Kč"

    def price_summary(self):
        variants = list(self.variants.all())
        if variants:
            sorted_prices = sorted(variant.price for variant in variants)
            lowest = sorted_prices[0]
            highest = sorted_prices[-1]
            if lowest == highest:
                return f"{lowest} Kč"
            return f"From {lowest} Kč"

        return self.formatted_price()


class MenuItemVariant(models.Model):
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE, related_name="variants")
    name = models.CharField(max_length=120)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ("sort_order", "id")

    def __str__(self):
        return f"{self.menu_item.name} - {self.name}"

    def formatted_price(self):
        return f"{self.price} Kč"

class Reservation(models.Model):
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=30, blank=True)
    party_size = models.PositiveIntegerField()
    datetime = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    def __str__(self): return f"{self.name} @ {self.datetime}"
