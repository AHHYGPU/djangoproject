from django.conf import settings
from django.db import migrations, models


def migrate_author_names_to_users(apps, schema_editor):
    article_model = apps.get_model("article", "Article")
    auth_user_model = apps.get_model("auth", "User")

    for article in article_model.objects.all():
        raw_name = (article.author or "").strip()
        if not raw_name:
            raw_name = f"legacy-author-{article.pk}"
        username = raw_name[:150]
        user, _ = auth_user_model.objects.get_or_create(username=username)
        if not user.has_usable_password():
            user.set_unusable_password()
            user.save(update_fields=["password"])
        article.author_user_id = user.pk
        article.save(update_fields=["author_user"])


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("article", "0003_rename_author_id_article_author"),
    ]

    operations = [
        migrations.AddField(
            model_name="article",
            name="author_user",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=models.deletion.CASCADE,
                related_name="articles",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.RunPython(migrate_author_names_to_users, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name="article",
            name="author",
        ),
        migrations.RenameField(
            model_name="article",
            old_name="author_user",
            new_name="author",
        ),
        migrations.AlterField(
            model_name="article",
            name="author",
            field=models.ForeignKey(
                on_delete=models.deletion.CASCADE,
                related_name="articles",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
    ]
