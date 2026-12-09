from django.db import migrations, models


def convert_github_values(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    for user in User.objects.exclude(github_url="").iterator():
        value = user.github_url.strip()
        if value and not value.startswith(("http://", "https://")):
            value = f"https://github.com/{value.lstrip('@').strip('/')}"
            user.github_url = value
            user.save(update_fields=["github_url"])


class Migration(migrations.Migration):
    dependencies = [("accounts", "0002_user_favorites")]

    operations = [
        migrations.RenameField(model_name="user", old_name="github_username", new_name="github_url"),
        migrations.RunPython(convert_github_values, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="user", name="github_url",
            field=models.URLField(blank=True, max_length=200, verbose_name="Ссылка на GitHub"),
        ),
    ]
