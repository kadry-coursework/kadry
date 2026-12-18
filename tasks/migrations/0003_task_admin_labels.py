from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("tasks", "0002_task_count_alter_task_budget_max_and_more")]

    operations = [
        migrations.AlterModelOptions(
            name="task",
            options={
                "ordering": ["-created_at", "-pk"],
                "verbose_name": "Задание",
                "verbose_name_plural": "Задания",
            },
        ),
    ]
