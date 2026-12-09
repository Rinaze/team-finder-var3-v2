from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("accounts", "0003_user_github_url")]

    operations = [
        migrations.AlterField(
            model_name="user",
            name="email",
            field=models.EmailField(max_length=254, unique=True, verbose_name="email"),
        ),
    ]
