from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("catalog", "0005_normalize")]
    operations = [migrations.RemoveField(model_name="portfoliowork", name="material")]
