from django.conf import settings
from django.db import models


class Article(models.Model):
    question = models.TextField()
    answer = models.TextField()
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="articles",
    )
    up = models.IntegerField(default=0)
    down = models.IntegerField(default=0)
    publish_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-publish_time"]
