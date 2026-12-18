import django.db.models.deletion
from django.db import migrations, models


def notify_about_existing_applications(apps, schema_editor):
    application = apps.get_model("tasks", "TaskApplication")
    notification = apps.get_model("tasks", "ApplicationNotification")
    database = schema_editor.connection.alias
    application_ids = application.objects.using(database).order_by("pk").values_list("pk", flat=True)
    notification.objects.using(database).bulk_create(
        (notification(application_id=pk) for pk in application_ids.iterator()),
        batch_size=1000,
    )


class Migration(migrations.Migration):
    dependencies = [
        ("tasks", "0005_taskapplication"),
    ]

    operations = [
        migrations.CreateModel(
            name="ApplicationNotification",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("read_at", models.DateTimeField(blank=True, null=True, verbose_name="Прочитано")),
                ("application", models.OneToOneField(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name="notification",
                    to="tasks.taskapplication",
                )),
            ],
            options={
                "verbose_name": "Уведомление об отклике",
                "verbose_name_plural": "Уведомления об откликах",
                "ordering": ["-application__created_at", "-pk"],
            },
        ),
        migrations.RunPython(notify_about_existing_applications, migrations.RunPython.noop),
    ]
