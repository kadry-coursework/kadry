from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("tasks", "0010_task_photos"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="CreatorNotification",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("kind", models.CharField(choices=[("accepted", "Принятие в команду"),
                                                  ("completed", "Завершение задания")], max_length=12)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("read_at", models.DateTimeField(blank=True, null=True)),
                ("recipient", models.ForeignKey(on_delete=models.CASCADE, to=settings.AUTH_USER_MODEL)),
                ("task", models.ForeignKey(on_delete=models.CASCADE, to="tasks.task")),
            ],
            options={
                "constraints": [models.UniqueConstraint(fields=("recipient", "task", "kind"),
                                                        name="unique_creator_task_notice")],
            },
        ),
    ]
