from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("tasks", "0009_reviews")]
    operations = [
        migrations.RemoveField(model_name="task", name="reference"),
        migrations.CreateModel(
            name="TaskPhoto",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("image", models.ImageField(upload_to="tasks/")),
                ("task", models.ForeignKey(on_delete=models.CASCADE, related_name="photos", to="tasks.task")),
            ],
            options={"ordering": ["pk"]},
        ),
    ]
