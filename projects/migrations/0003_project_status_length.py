from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("projects", "0002_project_github_url")]

    operations = [
        migrations.AlterField(
            model_name="project",
            name="status",
            field=models.CharField(
                choices=[("open", "Открыт набор"), ("closed", "Проект завершён")],
                default="open",
                max_length=6,
                verbose_name="Статус",
            ),
        ),
    ]
