from django.db import migrations


CATEGORIES = (
    ("photographer", "Фотограф"),
    ("model", "Модель"),
    ("stylist", "Стилист"),
    ("makeup_artist", "Визажист"),
    ("photo_studio", "Фотостудия"),
)


def seed_creator_categories(apps, schema_editor):
    category = apps.get_model("catalog", "CreatorCategory")
    categories = category.objects.using(schema_editor.connection.alias)
    for code, name in CATEGORIES:
        categories.get_or_create(code=code, defaults={"name": name})


class Migration(migrations.Migration):
    dependencies = [("catalog", "0001_initial")]

    operations = [
        migrations.RunPython(seed_creator_categories, migrations.RunPython.noop),
    ]
