from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("article", "0004_article_author_user_fk"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="article",
            options={"ordering": ["-publish_time"]},
        ),
    ]
