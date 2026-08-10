from django.db import migrations, models

import api.validators


class Migration(migrations.Migration):
    dependencies = [
        ("api", "0008_fill_existing_restaurant_defaults"),
    ]

    operations = [
        migrations.AlterField(
            model_name="menuitem",
            name="photo",
            field=models.ImageField(
                blank=True,
                null=True,
                upload_to="menu_items/",
                validators=[api.validators.validate_image_upload],
            ),
        ),
        migrations.AlterField(
            model_name="restaurant",
            name="cover_image",
            field=models.ImageField(
                blank=True,
                null=True,
                upload_to="restaurants/",
                validators=[api.validators.validate_image_upload],
            ),
        ),
    ]
