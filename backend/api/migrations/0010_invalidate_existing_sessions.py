from django.db import migrations


def clear_existing_sessions(apps, schema_editor):
    Session = apps.get_model("sessions", "Session")
    Session.objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [
        ("api", "0009_validate_uploaded_images"),
        ("sessions", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(clear_existing_sessions, migrations.RunPython.noop),
    ]
